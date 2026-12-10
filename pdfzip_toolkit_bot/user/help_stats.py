# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /help /stats /cancel - unified (rule C1)                    │
# ├─────────────────────────────────────────────────────────────┤
# │  /help: ZIP BOT's content (PDF BOT had no dedicated /help      │
# │  handler, only a command-vault entry) + a short PDF-features   │
# │  summary + /unzip (Phase 2).                                   │
# │  /stats: combined version (users, archives created, extractions│
# │  files/bytes extracted, PDFs processed, uptime, disk/RAM/CPU)  │
# │  - Phase 2 adds the /unzip global counters (rule N8).          │
# │  /cancel (+aliases /refresh /clear /reset): clears the archive │
# │  state (archive.create_flow), the PDF state (scriptorium.PDF / │
# │  HD dicts) AND the /unzip session (rule N8) in one handler.     │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from datetime import datetime
import time
import psutil
import fitz
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message

from core.nexus import images, dm, settings
from core.corestate import dataBASE
from archive.engine import engine
from archive.create_flow import clear_archive_state
from admin.dashboard import BOT_START_TIME, format_uptime
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db


@RoxyBot.on_message(filters.command("help") & filters.private, group=0)
async def help_command(client: RoxyBot, message: Message):
    """Unified /help (rule C1)."""
    text = (
        "❓ <b>How to use PDF & Zip Maker Toolkit Bot</b>\n\n"
        "<blockquote><b>📦 Archives</b>\n"
        "Send me files, then /create to make a ZIP / TAR.GZ / 7z. Manage the queue with /files, "
        "folders with /folder, thumbnails with /addthumb /viewthumb /delthumb, "
        "and shareable links with /share /mylinks.</blockquote>\n\n"
        "<blockquote><b>🗜 Unzip / Extract</b>\n"
        "Send me (or reply to) any archive with /unzip - ZIP, 7z, RAR/RAR5, TAR family, GZ/BZ2/XZ, ISO and "
        "more. I'll ask Photo Format or Document Format, show a file-tree preview, let you select/filter "
        "files, and safely extract with zip-bomb and zip-slip protection. Manage saved passwords with "
        "/unzippwds.</blockquote>\n\n"
        "<blockquote><b>📄 PDF Tools</b>\n"
        "Just send me a PDF and an inline menu with 44+ operations (merge, split, compress, "
        "watermark, OCR, convert to Word/Excel/PPT, and more) appears automatically.</blockquote>\n\n"
        "<blockquote><b>🌐 Other</b>\n"
        "/lang to change language, /txt2pdf for text-to-PDF, /hd for high-quality images-to-PDF, "
        "/donate to support us, /cancel to stop any operation.</blockquote>\n\n"
        "<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )
    try:
        if images.HELP_PIC:
            await message.reply_photo(photo=images.HELP_PIC, caption=text)
            return
    except Exception:
        pass
    await message.reply_text(text)


@RoxyBot.on_message(filters.command("stats") & filters.private, group=0)
async def stats_command(client: RoxyBot, message: Message):
    """Unified public /stats (rule C1/C4/N8): combined bot statistics."""
    total_users = await db.total_users_count() if dataBASE.MONGODB_URI else 0
    total_chats = await db.total_chat_count() if dataBASE.MONGODB_URI else 0
    unzip_stats = await db.get_global_extraction_stats() if dataBASE.MONGODB_URI else {
        "extractions": 0, "files_extracted": 0, "bytes_extracted": 0,
    }
    try:
        cpu_percent = psutil.cpu_percent(interval=0.3)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        mem_str = f"{engine.format_size(memory.used)} / {engine.format_size(memory.total)} ({memory.percent}%)"
        disk_str = f"{engine.format_size(disk.used)} / {engine.format_size(disk.total)} ({disk.percent}%)"
    except Exception:
        cpu_percent, mem_str, disk_str = 0, "N/A", "N/A"

    uptime_str = format_uptime((datetime.now() - BOT_START_TIME).total_seconds())
    text = (
        f"📊 <b>PDF & Zip Maker Toolkit Bot - Statistics</b>\n\n"
        f"<blockquote>👥 Users: <b>{total_users}</b>\n👥 Groups: <b>{total_chats}</b>\n"
        f"⏱ Uptime: <b>{uptime_str}</b></blockquote>\n\n"
        f"<blockquote>🗜 Extractions: <b>{unzip_stats['extractions']}</b>\n"
        f"📄 Files extracted: <b>{unzip_stats['files_extracted']}</b>\n"
        f"💾 Bytes extracted: <b>{engine.format_size(unzip_stats['bytes_extracted'])}</b></blockquote>\n\n"
        f"<blockquote>🔧 CPU: <b>{cpu_percent}%</b>\n🧠 RAM: {mem_str}\n💾 Disk: {disk_str}</blockquote>\n\n"
        f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )
    try:
        if images.STATS_PIC:
            await message.reply_photo(photo=images.STATS_PIC, caption=text)
            return
    except Exception:
        pass
    await message.reply_text(text)


@RoxyBot.on_message(filters.command(["cancel", "refresh", "clear", "reset"]) & filters.private, group=0)
async def cancel_command(client: RoxyBot, message: Message):
    """Unified /cancel (+aliases /refresh /clear /reset) - clears the archive
    state, the PDF state, AND the /unzip session (rule D / rule N8)."""
    user_id = message.from_user.id
    cleared_archive = clear_archive_state(user_id)

    cleared_pdf = False
    try:
        from scriptorium import PDF
        if PDF.get(user_id):
            PDF[user_id] = []
            cleared_pdf = True
    except Exception as e:
        logger.debug(f"No PDF queue to clear: {e}")

    try:
        from pdftools.photobox import HD
        if HD.get(message.chat.id):
            HD[message.chat.id] = []
            cleared_pdf = True
    except Exception as e:
        logger.debug(f"No HD queue to clear: {e}")

    cleared_unzip = False
    try:
        from archive.unzip.handlers import cancel_unzip_session
        cleared_unzip = await cancel_unzip_session(user_id)
    except Exception as e:
        logger.debug(f"No /unzip session to clear: {e}")

    if cleared_archive or cleared_pdf or cleared_unzip:
        parts = []
        if cleared_archive:
            parts.append(f"🗑 Cleared {cleared_archive} archive file(s)")
        if cleared_pdf:
            parts.append("🗑 Cleared PDF/image queue")
        if cleared_unzip:
            parts.append("🗑 Cancelled /unzip session and cleaned up its workspace")
        await message.reply_text("✅ <b>Operation cancelled!</b>\n\n<blockquote>" + "\n".join(parts) + "</blockquote>")
    else:
        await message.reply_text("ℹ️ No active operation to cancel.")


# ── /id - who am I / where is this chat ─────────────────────────────────────

@RoxyBot.on_message(filters.command("id"), group=0)
async def id_command(client: RoxyBot, message: Message):
    """Show the requester's user ID and the current chat ID (private or group)."""
    user = message.from_user
    if not user:
        return
    lines = [
        f"🆔 <b>Your ID:</b> <code>{user.id}</code>",
        f"💬 <b>Chat ID:</b> <code>{message.chat.id}</code>",
    ]
    if user.username:
        lines.append(f"👤 <b>Username:</b> @{user.username}")
    if message.chat.title:
        lines.append(f"🏷 <b>Chat title:</b> {message.chat.title}")
    if user.id in dm.ADMINS:
        lines.append("🛡 <b>You are an admin of this bot.</b>")
    await message.reply("\n".join(lines))


# ── /ping - latency, uptime & version ───────────────────────────────────────

@RoxyBot.on_message(filters.command("ping") & filters.private, group=0)
async def ping_command(client: RoxyBot, message: Message):
    """Quick health check: Telegram round-trip latency, uptime and version."""
    started = time.monotonic()
    me = await client.get_me()
    latency_ms = (time.monotonic() - started) * 1000
    from pulse.webkeeper import BOT_VERSION
    uptime = format_uptime((datetime.now() - BOT_START_TIME).total_seconds())
    await message.reply(
        f"🏓 <b>Pong!</b> <code>{latency_ms:.0f} ms</code>\n"
        f"⏱ Uptime: <b>{uptime}</b>\n"
        f"🤖 @{me.username} · v{BOT_VERSION}"
    )


# ── /pdfinfo - PDF metadata at a glance ─────────────────────────────────────

def _human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


@RoxyBot.on_message(filters.command("pdfinfo") & filters.private, group=0)
async def pdfinfo_command(client: RoxyBot, message: Message):
    """Reply to a PDF with /pdfinfo: pages, size, encryption, metadata, layout."""
    src = message.reply_to_message
    doc = src.document if src else None
    name = (doc.file_name or "") if doc else ""
    if not doc or not name.lower().endswith(".pdf"):
        return await message.reply(
            "ℹ️ <b>Usage:</b> reply to a PDF file with /pdfinfo\n\n"
            "Shows pages, size, encryption, producer, title and page dimensions."
        )
    if doc.file_size and doc.file_size > settings.MAX_FILE_SIZE * 1024 * 1024:
        return await message.reply(
            f"⚠️ That file is larger than the {settings.MAX_FILE_SIZE} MB limit."
        )
    status = await message.reply("⏳ Reading PDF…")
    try:
        data = await client.download_media(doc, in_memory=True)
        with fitz.open(stream=data.getvalue(), filetype="pdf") as pdf:
            try:
                pages = pdf.page_count
            except Exception:
                pages = 0
            meta = pdf.metadata or {}
            encrypted = bool(pdf.is_encrypted)
            locked = bool(getattr(pdf, "needs_pass", False))
            lines = [
                f"ℹ️ <b>{name}</b>",
                f"📏 Size: <code>{_human_size(doc.file_size or 0)}</code>",
                f"📄 Pages: <b>{pages or '?'}</b>",
            ]
            if encrypted:
                lines.append(
                    "🔒 Encrypted: <b>yes</b> "
                    + ("(password required)" if locked else "(opened with empty password)")
                )
            else:
                lines.append("🔓 Encrypted: <b>no</b>")
            if meta.get("format"):
                lines.append(f"🧾 PDF version: <code>{meta['format']}</code>")
            for label, key in (
                ("Title", "title"),
                ("Author", "author"),
                ("Producer", "producer"),
                ("Creator", "creator"),
            ):
                if meta.get(key):
                    lines.append(f"{label}: <code>{str(meta[key])[:80]}</code>")
            if pages and not locked:
                rect = pdf[0].rect
                lines.append(
                    f"📐 Page 1: <code>{rect.width:.0f}×{rect.height:.0f} pt</code> "
                    f"({rect.width * 25.4 / 72:.0f}×{rect.height * 25.4 / 72:.0f} mm)"
                )
            await status.edit("\n".join(lines))
    except Exception as e:
        logger.error(f"/pdfinfo failed: {e}", exc_info=True)
        try:
            await status.edit(f"❌ Couldn't read that PDF: <code>{str(e)[:120]}</code>")
        except Exception:
            pass
