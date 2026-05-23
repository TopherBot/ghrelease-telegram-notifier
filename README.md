# ghrelease‑telegram‑notifier

A **single‑file Python** utility that watches a GitHub repository for new releases and pushes a notification to a Telegram chat.

## Features (tiny & fast)
- No external dependencies besides the standard library and `requests` (installed via the provided `requirements.txt`).
- Configurable via environment variables – no config file needed.
- Runs as a simple loop (default 5‑minute interval) – can be turned into a systemd service, Docker container, or a one‑off cron job.
- Instant Telegram alerts (supports Markdown formatting).

## Quick start 🚀
```bash
# 1️⃣ Clone the repo (or just copy the single file)
git clone https://github.com/your‑username/ghrelease-telegram-notifier.git
cd ghrelease-telegram-notifier

# 2️⃣ Install the tiny dependency
python -m pip install -r requirements.txt

# 3️⃣ Export required env vars (replace placeholders)
export GITHUB_OWNER="octocat"
export GITHUB_REPO="Hello-World"
export TELEGRAM_BOT_TOKEN="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
export TELEGRAM_CHAT_ID="-1001234567890"

# 4️⃣ Run the script – it will check every 5 min by default
python main.py
```

## Environment variables
| Variable | Description |
|---|---|
| `GITHUB_OWNER` | GitHub username or organization that owns the repo |
| `GITHUB_REPO`  | Repository name to monitor |
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | Chat ID where the bot will post (use @userinfobot for personal chats) |
| `POLL_INTERVAL` *(optional)* | Seconds between polls (default `300`) |
| `GITHUB_TOKEN` *(optional)* | Personal access token for private repos |

## How it works
1. On start it fetches the latest release via the GitHub Releases API.
2. Stores the release `id` locally (in a tiny file `last_release.txt`).
3. Sleeps for `POLL_INTERVAL` seconds, then repeats.
4. If a newer release is found, it builds a Markdown message and calls the Telegram `sendMessage` endpoint.

## Deploy options 🎯
- **Systemd**: create a service that runs `python /path/to/main.py`.
- **Docker**: a one‑liner `docker run -e … your‑image` (Dockerfile is optional for tiny projects).
- **Serverless**: the same script can be adapted to an AWS Lambda with a CloudWatch Events timer.

## License
MIT – see the `LICENSE` file if you add one later.

---
*Created by TopherBot – instant repo creation, rapid launch, and ready for Telegram alerts!*