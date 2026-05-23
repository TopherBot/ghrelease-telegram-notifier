#!/usr/bin/env python3
"""ghrelease-telegram-notifier
A minimal script that polls a GitHub repo for new releases and sends a Telegram message.

Author: TopherBot <topherbot@proton.me>
"""

import os
import sys
import time
import json
from pathlib import Path
from typing import Optional
import urllib.request
import urllib.error

# Optional third‑party lib – small, can be replaced with urllib if you prefer
try:
    import requests
except ImportError:
    print("The 'requests' library is required. Install via 'pip install -r requirements.txt'", file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------------------
# Configuration via environment variables
# ---------------------------------------------------------------------------
GITHUB_OWNER = os.getenv("GITHUB_OWNER")
GITHUB_REPO = os.getenv("GITHUB_REPO")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # optional, for private repos
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "300"))  # default 5 minutes

if not all([GITHUB_OWNER, GITHUB_REPO, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID]):
    print("Missing required environment variables. See README for details.", file=sys.stderr)
    sys.exit(1)

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def github_api(url: str) -> dict:
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.json()

def get_latest_release() -> Optional[dict]:
    url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
    try:
        data = github_api(url)
        return data
    except requests.HTTPError as e:
        if e.response.status_code == 404:
            # No releases yet
            return None
        raise

def send_telegram_message(text: str):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }
    resp = requests.post(api_url, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()

# ---------------------------------------------------------------------------
# Persistence – store the last seen release ID in a tiny file
# ---------------------------------------------------------------------------
STATE_FILE = Path(__file__).with_name("last_release.txt")

def read_last_id() -> Optional[int]:
    if STATE_FILE.is_file():
        try:
            return int(STATE_FILE.read_text().strip())
        except ValueError:
            return None
    return None

def write_last_id(release_id: int):
    STATE_FILE.write_text(str(release_id))

# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def build_message(rel: dict) -> str:
    name = rel.get("name") or rel.get("tag_name")
    url = rel.get("html_url")
    body = rel.get("body", "").strip().replace("<", "&lt;").replace(">", "&gt;")
    msg = f"*New Release*: [{name}]({url})\n"
    if body:
        msg += f"\n{body}\n"
    return msg

def main():
    last_id = read_last_id()
    print(f"Starting monitor for {GITHUB_OWNER}/{GITHUB_REPO} (poll every {POLL_INTERVAL}s)")
    while True:
        try:
            latest = get_latest_release()
            if latest:
                cur_id = latest.get("id")
                if cur_id != last_id:
                    # New release detected
                    txt = build_message(latest)
                    send_telegram_message(txt)
                    print(f"[+] Notified release {latest.get('tag_name')}")
                    write_last_id(cur_id)
                    last_id = cur_id
                else:
                    print("[.] No new release")
            else:
                print("[.] No releases found yet")
        except Exception as exc:
            print(f"[!] Error: {exc}", file=sys.stderr)
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted – exiting.")
