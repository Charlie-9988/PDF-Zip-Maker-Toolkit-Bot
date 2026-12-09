<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:8b5cf6,100:ec4899&height=120&section=header&text=Troubleshooting&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Troubleshooting header" />

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# 🔧 Troubleshooting Guide — PDF & Zip Maker Toolkit Bot

Adapted from the original ZIP BOT `TROUBLESHOOTING.md`, extended with issues specific to the
merged `pdftools/`, `archive/`, and `archive/unzip/` packages.

## Quick diagnosis checklist

- ✅ `.env` has `API_ID`, `API_HASH`, `BOT_TOKEN`, `MONGODB_URI` filled in
- ✅ `pip install -r requirements.txt` completed with no errors
- ✅ `python -m compileall pdfzip_toolkit_bot` reports no syntax errors
- ✅ MongoDB Atlas IP allowlist includes your server (or `0.0.0.0/0` for testing)

## Common issues

### 1. Bot starts but never responds

- Make sure no other process is already polling with the same `BOT_TOKEN`.
- Delete any stale `.session`/`.session-journal` file and restart.
- Confirm `BOT_TOKEN` in `.env` matches the bot username you're actually messaging.

### 2. Import errors

**`ModuleNotFoundError: No module named 'pyrogram'`**
```bash
pip install -r requirements.txt --upgrade
```

**Conflicting Pyrogram forks installed together**
```bash
pip uninstall pyrogram pyrofork -y
pip install kurigram TgCrypto
```
Only **kurigram** should be installed (rule C10 of the merge spec) — never alongside `pyrofork`.

### 3. `/unzip` says a required tool is missing

Some archive families need an optional system binary:

| Family | Needs |
|---|---|
| RAR / RAR5 | `unrar` or `p7zip` binary |
| ISO / generic fallback | `libarchive13` + `patool`/`libarchive-c` |

The Docker image already installs all of these — see [DOCKER.md](DOCKER.md). On a manual install,
add the missing system package and restart.

**Docker / Railway build fails with `Package 'unrar' has no installation candidate`?**
`unrar` lives in Debian's *non-free* repository, which the `python:3.11-bookworm` base image does not
enable. The `Dockerfile` in this repo already adds `contrib non-free` to the apt sources before
installing it — if you edited or replaced the Dockerfile, keep that first `RUN` step. (On a Debian VPS
enable `non-free` in `/etc/apt/sources.list.d/debian.sources`; on Ubuntu enable `multiverse`.)

### 4. PDF operations fail (compress/OCR/convert)

- **Compress fails** → Ghostscript isn't installed or isn't on `PATH`.
- **OCR fails** → `tesseract-ocr` + `tesseract-ocr-eng` aren't installed.
- **PDF→Word/Excel/PPT fails** → check `pdf2docx`/`pdfplumber`/`python-pptx` installed, and
  LibreOffice headless is available as a fallback.

### 5. MongoDB connection fails

1. Check `MONGODB_URI` in `.env`.
2. Verify network access / IP allowlist in MongoDB Atlas.
3. The bot will still start without MongoDB, but stats, thumbnails, bans and `/unzip` saved
   passwords won't persist.

### 6. Plugin / handler loading issues

Check the package layout is intact:
```
pdfzip_toolkit_bot/
├── __main__.py
├── core/ ledger/ sentinel/ archive/ pdftools/ downloader/ admin/ user/ bridge/ pulse/
```
Every package above needs its own `__init__.py` (except the namespace-package root itself).

### 7. Verify the bot is actually connected

Startup logs should show something like:
```
✅ Unified keep-alive server started (routes: /, /health, /ping)
✅ User commands registered
```
If you see repeated `FloodWait` warnings, the bot is handling Telegram's rate limit correctly —
just wait, it will retry automatically.

### 8. Flask health check

While the bot is running:
```
curl http://localhost:8080/health
curl http://localhost:8080/ping
```

### 9. Enable debug logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```
Add near the top of `pdfzip_toolkit_bot/__main__.py` to see every incoming update.

### 10. Complete reset

```bash
rm -f *.session*
pip uninstall -y pyrogram pyrofork kurigram
pip install -r requirements.txt
cd pdfzip_toolkit_bot && python __main__.py
```

## Still stuck?

1. Double-check your bot token with [@BotFather](https://t.me/BotFather) → `/mybots`.
2. Check your Python version: `python --version` (need 3.11+).
3. Open an issue: `https://github.com/YOUR_GITHUB_USER/YOUR_REPO/issues`.

<div align="center">

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>
