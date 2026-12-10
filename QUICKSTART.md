<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff6ea9,50:ff9462,100:ffa94f&height=120&section=header&text=Quick%20Start%20Guide&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Quick%20Start%20Guide header" />

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# ⚡ Quick Start Guide — PDF & Zip Maker Toolkit Bot

Adapted from the original ZIP BOT `QUICKSTART.md`, updated for the merged bot (new commands,
`/unzip`, 17 languages, and the merged `.env.example`).

## 🚀 5-Minute Setup

### Step 1: Get your credentials

1. **API_ID and API_HASH** — go to [my.telegram.org](https://my.telegram.org), log in, open
   "API Development Tools", create an app.
2. **BOT_TOKEN** — message [@BotFather](https://t.me/BotFather), send `/newbot`, follow the
   prompts, copy the token.
3. **MONGODB_URI** — go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas), create a free
   cluster, click Connect → Connect your application, copy the connection string and replace
   `<password>`.

### Step 2: Configure

```bash
cp .env.example .env
```

Edit `.env`:

```env
API_ID=12345678
API_HASH=your_api_hash_here
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
DATABASE_NAME=pdfziptoolkitbot
PORT=8080
OWNER_ID=your_telegram_user_id
```

### Step 3: Install and run

```bash
pip install -r requirements.txt
cd pdfzip_toolkit_bot
python __main__.py
```

(Or, equivalently, `PYTHONPATH="$PWD:$PWD/pdfzip_toolkit_bot" python -m pdfzip_toolkit_bot` from the
project root — this is exactly what the Docker image does.)

## 📱 Testing your bot

1. Open Telegram and search for your bot.
2. Send `/start`.
3. Send a few photos or a document, then `/create` to build a ZIP/TAR/7z archive.
4. Send that same archive back to the bot and try `/unzip` — answer the Photo/Document question.
5. Send any PDF — the action keyboard appears automatically, no command needed.

## 🎯 Command quick-reference

| Command | What it does |
|---|---|
| `/start` | Welcome message and bot info |
| `/help` | Full help guide |
| `/create` | Create a ZIP/TAR/7z archive from your queued files |
| `/unzip` | Extract any archive (send or reply to it) |
| `/files` | View your file queue |
| `/share` | Create an expiring share link for a file |
| `/txt2pdf` | Convert text to a styled PDF |
| `/lang` | Change interface language (17 supported) |
| `/stats` | See bot and personal usage stats |
| `/cancel` | Clear everything and start over (alias `/refresh` `/clear` `/reset`) |

See the full command tables (including admin commands) in [README.md](README.md#commands).

## 💡 Tips

- Send multiple files before `/create` — they queue up automatically.
- `/unzip` asks Photo Format vs Document Format right after you send the archive; tick
  "Remember my choice" to skip the question next time.
- Progress bars show live download/extraction/upload speed and ETA.
- Files and workspaces are cleaned up automatically after every job (success, error, or cancel).

## 🔧 Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for the full diagnostic guide. Quick checks:

- **Bot not responding?** Verify `BOT_TOKEN`, and that no other process is polling with the same token.
- **Database errors?** Check `MONGODB_URI` and your MongoDB Atlas IP allowlist.
- **`/unzip` says a tool is missing?** Install `p7zip-full`/`unrar`/`libarchive13` (already in the
  Docker image) — see [DOCKER.md](DOCKER.md).

---

**Need help?** Open an issue at `https://github.com/YOUR_GITHUB_USER/YOUR_REPO/issues` or join
`https://t.me/YOUR_SUPPORT_USERNAME`.

<div align="center">

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>
