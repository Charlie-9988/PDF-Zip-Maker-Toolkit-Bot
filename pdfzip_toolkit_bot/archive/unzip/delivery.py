# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - delivery: photo/document dispatch, albums,         │
# │   thumbnails, parallel uploads, FloodWait retry (rule N5/N7) │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import re
import asyncio
from pyrogram import errors
from pyrogram.types import InputMediaPhoto

from tracer import logger
from core.corestate import dataBASE
from archive.unzip.tree import classify_extension
from archive.unzip.safety import limits

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

try:
    import ffmpeg
    FFMPEG_AVAILABLE = True
except ImportError:
    FFMPEG_AVAILABLE = False


async def get_user_thumb(user_id: int):
    try:
        if dataBASE.MONGODB_URI:
            return await db.get_thumbnail(user_id)
    except Exception:
        pass
    return None


def apply_rename(name: str, session) -> str:
    """Rename options: keep / prefix / suffix (rule N5)."""
    if session.rename_mode == "prefix" and session.rename_value:
        return f"{session.rename_value}{name}"
    if session.rename_mode == "suffix" and session.rename_value:
        base, ext = os.path.splitext(name)
        return f"{base}{session.rename_value}{ext}"
    return name


def sort_paths(paths, mode: str = "name"):
    if mode == "size":
        return sorted(paths, key=lambda p: os.path.getsize(p) if os.path.exists(p) else 0, reverse=True)
    if mode == "natural":
        def key(p):
            b = os.path.basename(p)
            return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", b)]
        return sorted(paths, key=key)
    return sorted(paths, key=lambda p: os.path.basename(p).lower())


async def generate_video_thumb(path: str):
    """Auto video thumbnail generation, best-effort via ffmpeg (rule N5)."""
    if not FFMPEG_AVAILABLE:
        return None
    thumb_path = path + ".thumb.jpg"
    try:
        (
            ffmpeg.input(path, ss=1)
            .output(thumb_path, vframes=1)
            .overwrite_output()
            .run(quiet=True, capture_stdout=True, capture_stderr=True)
        )
        return thumb_path if os.path.exists(thumb_path) else None
    except Exception as e:
        logger.debug(f"ffmpeg auto-thumbnail generation failed for {path}: {e}")
        return None


async def probe_duration(path: str):
    """Auto video/audio duration, best-effort via ffmpeg (rule N5)."""
    if not FFMPEG_AVAILABLE:
        return None
    try:
        meta = ffmpeg.probe(path)
        return int(float(meta["format"]["duration"]))
    except Exception:
        return None


async def _send_one(client, chat_id, path, fmt, thumb, caption=None, rename_to=None, retries=2):
    """Send one extracted file. Mixed-content rule (N5): anything that is not
    photo/video/audio/voice/animation-safe always goes out as a document, even
    in Photo Format."""
    name = rename_to or os.path.basename(path)
    ext = os.path.splitext(name)[1].lower()
    kind = classify_extension(name)

    try:
        if fmt != "photo":
            return await client.send_document(chat_id, path, file_name=name, thumb=thumb, caption=caption)

        if ext == ".gif":
            return await client.send_animation(chat_id, path, caption=caption)
        if kind == "images":
            return await client.send_photo(chat_id, path, caption=caption)
        if kind == "videos":
            auto_thumb = thumb or await generate_video_thumb(path)
            duration = await probe_duration(path)
            return await client.send_video(chat_id, path, file_name=name, thumb=auto_thumb,
                                            duration=duration or 0, caption=caption)
        if kind == "audio":
            # Archived .ogg/.oga files have no reliable "voice note" flag once
            # re-packed, so they are sent as audio (documented in MERGE_REPORT).
            duration = await probe_duration(path)
            return await client.send_audio(chat_id, path, file_name=name, thumb=thumb,
                                            duration=duration or 0, caption=caption)
        # mixed-content rule: pdf/docx/apk/txt/etc. always as a document
        return await client.send_document(chat_id, path, file_name=name, thumb=thumb, caption=caption)
    except errors.FloodWait as e:
        if retries <= 0:
            raise
        logger.warning(f"FloodWait {e.value}s while sending {name}, retrying...")
        await asyncio.sleep(e.value + 1)
        return await _send_one(client, chat_id, path, fmt, thumb, caption, rename_to, retries - 1)


async def send_album(client, chat_id, photo_paths, caption: str = None):
    """Album mode: 10 photos per Telegram media-group album (rule N5)."""
    sent = []
    for i in range(0, len(photo_paths), 10):
        chunk = photo_paths[i:i + 10]
        media = [InputMediaPhoto(p, caption=(caption if idx == 0 else None)) for idx, p in enumerate(chunk)]
        for attempt in range(2):
            try:
                msgs = await client.send_media_group(chat_id, media)
                sent.extend(msgs)
                break
            except errors.FloodWait as e:
                await asyncio.sleep(e.value + 1)
        await asyncio.sleep(1)  # be gentle between album batches
    return sent


def _extract_sent_file_ref(msg):
    """Pull (file_id, file_name, file_size) out of whatever media type a sent
    Message carries - used by handlers.py's "Create deep link" result action."""
    if msg is None:
        return None, None, 0
    if getattr(msg, "document", None):
        return msg.document.file_id, msg.document.file_name or "file", msg.document.file_size
    if getattr(msg, "video", None):
        return msg.video.file_id, msg.video.file_name or "video.mp4", msg.video.file_size
    if getattr(msg, "audio", None):
        return msg.audio.file_id, msg.audio.file_name or "audio.mp3", msg.audio.file_size
    if getattr(msg, "photo", None):
        return msg.photo.file_id, "photo.jpg", msg.photo.file_size
    if getattr(msg, "animation", None):
        return msg.animation.file_id, msg.animation.file_name or "animation.gif", msg.animation.file_size
    return None, None, 0


async def deliver_files(client, session, file_paths, progress_cb=None):
    """Parallel delivery with a configurable concurrency limit
    (UNZIP_PARALLEL_UPLOADS, rule N7/N8) and FloodWait retry."""
    limits.refresh()
    sem = asyncio.Semaphore(limits.parallel_uploads)
    thumb = await get_user_thumb(session.user_id)
    stats = {"photos": 0, "documents": 0, "videos": 0, "audio": 0, "failed": 0, "skipped": 0, "sent": 0}
    session.last_sent_refs = getattr(session, "last_sent_refs", [])

    to_send = [p for p in file_paths if os.path.basename(p) not in session.sent_names]

    if session.output_format == "photo" and session.album_mode:
        photos = [p for p in to_send if classify_extension(os.path.basename(p)) == "images"
                  and not os.path.basename(p).lower().endswith(".gif")]
        others = [p for p in to_send if p not in photos]
        if photos:
            ordered = sort_paths(photos, session.sort_mode)
            album_msgs = await send_album(client, session.chat_id, ordered)
            stats["photos"] += len(ordered)
            stats["sent"] += len(ordered)
            for p in ordered:
                session.sent_names.add(os.path.basename(p))
            for m in album_msgs:
                session.last_sent_refs.append(_extract_sent_file_ref(m))
        to_send = others

    total = len(file_paths)

    async def worker(path):
        async with sem:
            if session.cancelled:
                return
            while session.paused:
                await asyncio.sleep(0.4)
                if session.cancelled:
                    return
            name = os.path.basename(path)
            rename_to = apply_rename(name, session)
            try:
                msg = await _send_one(client, session.chat_id, path, session.output_format or "document", thumb,
                                       rename_to=rename_to)
                session.sent_names.add(name)
                session.last_sent_refs.append(_extract_sent_file_ref(msg))
                fmt = session.output_format or "document"
                kind = classify_extension(name)
                if fmt == "document":
                    stats["documents"] += 1
                elif kind == "images":
                    stats["photos"] += 1
                elif kind == "videos":
                    stats["videos"] += 1
                elif kind == "audio":
                    stats["audio"] += 1
                else:
                    stats["documents"] += 1
                stats["sent"] += 1
            except Exception as e:
                logger.error(f"Failed to deliver {name}: {e}")
                stats["failed"] += 1
            if progress_cb:
                await progress_cb(stats["sent"] + stats["failed"], total, name)

    await asyncio.gather(*(worker(p) for p in to_send))
    return stats
