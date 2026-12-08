# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   ONE URL / cloud-link downloader (rule C13)                  │
# ├─────────────────────────────────────────────────────────────┤
# │  Phase 2 fix (rule C13): Phase 1 shipped TWO independent       │
# │  "react to any http(s):// URL in text" handlers - this file    │
# │  (ZIP BOT's cloud-host downloader) and downloader/webnab.py   │
# │  (PDF BOT's Telegram-link / Google-Drive-to-PDF ingest), both  │
# │  registered as their own filters.text message handler. Phase  │
# │  2 merges them into ONE dispatcher, here:                      │
# │    1. classify the URL once (Telegram message link, Google    │
# │       Drive, or a generic/cloud-host direct file link)         │
# │    2. call the matching download function                     │
# │    3. route the result: PDFs -> offer "Open in PDF Tools",    │
# │       archives -> offer "Unzip / Extract" (rule N1), anything  │
# │       else -> offer "Add to Archive Queue" (rule C13) - the    │
# │       user chooses, exactly as rule C13 specifies.             │
# │  webnab.py's Telegram-message-link / Google-Drive/pdfkit        │
# │  pipeline is now called as a plain function from here instead  │
# │  of being a second registered message handler.                 │
# │  This file ALSO fixes several Phase 1 bugs: the previous        │
# │  version referenced non-existent names (`roxybot_zipmaker`,     │
# │  `RoxyBotConfig`, `roxybot_get_file_buttons`,                   │
# │  `roxybot_update_pinned_message`, `roxybot_db.roxybot_is_banned`)│
# │  that would have raised NameError/AttributeError at runtime -   │
# │  every call site below uses the real, existing shared modules.  │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import re
import time
import aiohttp
import aiofiles
from urllib.parse import urlparse, unquote
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.enums import ChatAction

from core.nexus import dm
from core.corestate import dataBASE
from archive.engine import engine
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db as safebox

from archive.receiver import user_files, update_pinned_message, create_progress_bar
from archive.unzip.detect import looks_like_archive_name

DOWNLOAD_PATH = "downloads"
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

TELEGRAM_LINK_PREFIXES = ("https://telegram.dog/", "https://t.me/", "https://telegram.me/")

CLOUD_HOST_PATTERN = re.compile(
    r"https?://(?:www\.)?"
    r"(?:"
    r"(?P<pixeldrain>pixeldrain\.com/u/[a-zA-Z0-9]+)|"
    r"(?P<gofile>gofile\.io/d/[a-zA-Z0-9]+)|"
    r"(?P<mediafire>mediafire\.com/file/[a-zA-Z0-9]+(?:/[^/\s]+)?)|"
    r"(?P<github>github\.com/[^/]+/[^/]+/releases/download/[^\s]+)|"
    r"(?P<dropbox>dropbox\.com/(?:s|scl)/[^\s]+)|"
    r"(?P<onedrive>1drv\.ms/[^\s]+)|"
    r"(?P<mega>mega\.nz/(?:file|folder)/[^\s]+)|"
    r"(?P<gdrive>drive\.google\.com/(?:file/d/[a-zA-Z0-9_-]+|uc\?[^\s]+))|"
    r"(?P<direct>[^\s]+\.(?:zip|rar|7z|tar|gz|mp4|mkv|avi|mp3|wav|pdf|doc|docx|xls|xlsx|jpg|jpeg|png|gif|apk|exe))(?:\?[^\s]*)?"
    r")",
    re.IGNORECASE,
)
SIMPLE_URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)

NO_SCRAPER_HOSTS = ("pixeldrain.com", "gofile.io", "mediafire.com")  # best-effort only, see MERGE_REPORT


def is_valid_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def get_filename_from_url(url: str, content_disposition: str = None) -> str:
    if content_disposition:
        match = re.search(r"filename[*]?=[\"']?([^\"';\s]+)", content_disposition)
        if match:
            return unquote(match.group(1))
    parsed = urlparse(url)
    if parsed.path:
        filename = os.path.basename(unquote(parsed.path))
        if filename and "." in filename:
            return filename
    return f"download_{int(time.time())}"


def resolve_google_drive(url: str) -> str:
    if "drive.google.com" not in url or "export=download" in url:
        return url
    if "/file/d/" in url:
        file_id = url.split("/file/d/")[1].split("/")[0]
        return f"https://drive.google.com/uc?export=download&id={file_id}"
    return url


def classify_url(url: str) -> str:
    """Return 'telegram' | 'cloud_direct' | 'generic'."""
    if url.startswith(TELEGRAM_LINK_PREFIXES):
        return "telegram"
    return "cloud_direct" if CLOUD_HOST_PATTERN.search(url) else "generic"


async def download_direct_url(url: str, dest_dir: str, status_msg: Message):
    """Download a (direct or resolvable) file URL with progress updates.
    Returns (success, file_path, error)."""
    try:
        os.makedirs(dest_dir, exist_ok=True)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
        }
        timeout = aiohttp.ClientTimeout(total=3600)  # 1 hour, per the ZIP BOT spec (rule A5)

        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(url, allow_redirects=True) as response:
                if response.status != 200:
                    return False, None, f"HTTP Error: {response.status}"

                content_type = (response.headers.get("content-type") or "").lower()
                if "text/html" in content_type and not url.lower().endswith((".html", ".htm")):
                    host = urlparse(url).netloc
                    if any(h in host for h in NO_SCRAPER_HOSTS):
                        return False, None, (
                            f"{host} returned an HTML landing page, not a direct file. "
                            "This host needs page-scraping that is not implemented yet - "
                            "please paste the DIRECT download link instead."
                        )

                total_size = int(response.headers.get("content-length", 0))
                content_disposition = response.headers.get("content-disposition", "")
                filename = get_filename_from_url(url, content_disposition)
                file_path = os.path.join(dest_dir, filename)

                downloaded = 0
                last_update = 0.0
                async with aiofiles.open(file_path, "wb") as f:
                    async for chunk in response.content.iter_chunked(1024 * 1024):
                        await f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            pct = (downloaded / total_size) * 100
                            if pct - last_update >= 5:
                                last_update = pct
                                try:
                                    await status_msg.edit_text(
                                        f"\U0001F517 <b>Downloading from URL...</b>\n\n"
                                        f"<blockquote>\U0001F4C4 {filename[:40]}</blockquote>\n\n"
                                        f"{create_progress_bar(downloaded, total_size)}\n\n"
                                        f"\U0001F4CA {engine.format_size(downloaded)} / {engine.format_size(total_size)}"
                                    )
                                except Exception:
                                    pass
                return True, file_path, None
    except aiohttp.ClientError as e:
        return False, None, f"Connection error: {e}"
    except Exception as e:
        return False, None, f"Download error: {e}"


def route_keyboard(file_path: str, token: str) -> InlineKeyboardMarkup:
    """rule C13: let the user choose where a downloaded file goes."""
    rows = []
    name = os.path.basename(file_path)
    if name.lower().endswith(".pdf"):
        rows.append([InlineKeyboardButton("\U0001F4C4 Open in PDF Tools", callback_data=f"dlroute_pdf_{token}")])
    if looks_like_archive_name(name):
        rows.append([InlineKeyboardButton("\U0001F5DC Unzip / Extract", callback_data=f"dlroute_unzip_{token}")])
    rows.append([InlineKeyboardButton("\U0001F4E6 Add to Archive Queue", callback_data=f"dlroute_queue_{token}")])
    return InlineKeyboardMarkup(rows)


_ROUTE_CACHE = {}  # token -> local file path (short-lived, cleared once a route is chosen)


@RoxyBot.on_message(filters.text & filters.private & filters.incoming & filters.regex(r"https?://"), group=1)
async def unified_url_handler(client: RoxyBot, message: Message):
    """THE ONE URL dispatcher for the whole project (rule C13)."""
    if message.text.startswith("/"):
        return
    user_id = message.from_user.id

    if dataBASE.MONGODB_URI and await safebox.is_banned(user_id):
        return  # the global ban gate (sentinel/pipeline.py) already handles the user-facing message

    url_match = SIMPLE_URL_PATTERN.search(message.text)
    if not url_match:
        return
    url = url_match.group(0).strip()
    if not is_valid_url(url):
        return

    kind = classify_url(url)

    if kind == "telegram":
        # Telegram message links / Google-Drive-to-PDF ingest - PDF BOT's
        # webnab.py logic, called as a plain function (no second handler).
        from downloader.webnab import handle_telegram_or_pdf_link
        await handle_telegram_or_pdf_link(client, message, url)
        return

    # cloud_direct or generic - ZIP BOT's direct/cloud-host downloader.
    status_msg = await message.reply_text(
        f"\U0001F517 <b>Downloading from URL...</b>\n\n<blockquote>{url[:60]}</blockquote>",
        quote=True,
    )
    try:
        await client.send_chat_action(message.chat.id, ChatAction.UPLOAD_DOCUMENT)
    except Exception:
        pass

    resolved_url = resolve_google_drive(url)
    if "mega.nz" in url:
        await status_msg.edit_text(
            "\u26A0\uFE0F <b>MEGA links are not fully supported yet.</b>\n\n"
            "<blockquote>MEGA requires client-side decryption that is not bundled in this build "
            "(no MEGA SDK dependency is installed). Please download the file yourself and send it "
            "to me directly, or paste a plain direct-download link instead.</blockquote>"
        )
        return

    dest_dir = f"{DOWNLOAD_PATH}/{user_id}_{int(time.time())}_url"
    success, file_path, error = await download_direct_url(resolved_url, dest_dir, status_msg)
    if not success:
        await status_msg.edit_text(f"\u274C <b>Download failed!</b>\n\n<blockquote>{error}</blockquote>")
        return

    file_size = os.path.getsize(file_path)
    token = f"{user_id}_{int(time.time())}"
    _ROUTE_CACHE[token] = file_path
    if len(_ROUTE_CACHE) > 200:
        for k in list(_ROUTE_CACHE.keys())[:50]:
            _ROUTE_CACHE.pop(k, None)

    await status_msg.edit_text(
        f"\u2705 <b>Download complete!</b>\n\n"
        f"<blockquote>\U0001F4C4 <code>{os.path.basename(file_path)}</code>\n"
        f"\U0001F4CA {engine.format_size(file_size)}</blockquote>\n\n"
        f"What should I do with this file?",
        reply_markup=route_keyboard(file_path, token),
    )


@RoxyBot.on_callback_query(filters.regex(r"^dlroute_"))
async def download_route_callback(client: RoxyBot, callback_query):
    data = callback_query.data
    try:
        action, token = data[len("dlroute_"):].split("_", 1)
    except ValueError:
        return await callback_query.answer()
    file_path = _ROUTE_CACHE.get(token)
    if not file_path or not os.path.exists(file_path):
        await callback_query.answer("\u274C Link expired - please send the URL again.", show_alert=True)
        return

    user_id = callback_query.from_user.id
    if action == "pdf":
        await callback_query.answer("\U0001F4C4 Sending to PDF Tools...")
        await callback_query.message.reply_document(file_path, caption=(
            "\U0001F4C4 <b>Here is your PDF</b> - use any PDF command/button on it, "
            "or the PDF tools keyboard will appear automatically."
        ))
    elif action == "unzip":
        await callback_query.answer("\U0001F5DC Starting /unzip...")
        from archive.unzip.handlers import start_unzip_from_local_file
        await start_unzip_from_local_file(client, callback_query.message, file_path, os.path.basename(file_path))
    elif action == "queue":
        user_files.setdefault(user_id, []).append(file_path)
        await callback_query.answer("\U0001F4E6 Added to archive queue!")
        await callback_query.message.reply_text(
            f"\u2705 <b>Added to queue!</b>\n\n<blockquote>\U0001F4C4 <code>{os.path.basename(file_path)}</code></blockquote>\n\n"
            f"\U0001F449 Use /create to make an archive."
        )
        await update_pinned_message(client, callback_query.message.chat.id, user_id)
    _ROUTE_CACHE.pop(token, None)
