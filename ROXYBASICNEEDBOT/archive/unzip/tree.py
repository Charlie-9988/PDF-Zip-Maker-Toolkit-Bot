# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - file-tree preview & selection helpers (rule N5)   │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
from archive.engine import engine as shared_engine

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".heic", ".tiff", ".tif"}
VIDEO_EXT = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".m4v", ".3gp"}
AUDIO_EXT = {".mp3", ".flac", ".wav", ".ogg", ".m4a", ".aac", ".wma"}
DOC_EXT = {".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf", ".odt", ".csv"}
PDF_EXT = {".pdf"}
APK_EXT = {".apk"}

FILTER_TYPES = {
    "images": IMAGE_EXT, "videos": VIDEO_EXT, "audio": AUDIO_EXT,
    "documents": DOC_EXT, "pdfs": PDF_EXT, "apks": APK_EXT,
}


def classify_extension(name: str) -> str:
    ext = os.path.splitext(name)[1].lower()
    for ftype, exts in FILTER_TYPES.items():
        if ext in exts:
            return ftype
    return "others"


def build_tree_summary(entries) -> dict:
    files = [e for e in entries if not e.is_dir]
    folders = set()
    for e in files:
        d = os.path.dirname(e.name.replace("\\", "/"))
        if d:
            folders.add(d)
    total_size = sum(e.size for e in files)
    total_compressed = sum(e.compressed_size for e in files) or 1
    ratio = f"{(1 - (total_compressed / (total_size or 1))) * 100:.1f}%" if total_size else "0%"
    return {
        "folder_count": len(folders),
        "file_count": len(files),
        "total_size": shared_engine.format_size(total_size),
        "ratio": ratio,
    }


def render_tree_text(entries, max_lines: int = 25) -> str:
    """Render a compact indented file-tree text preview (rule N5)."""
    files = sorted((e for e in entries if not e.is_dir), key=lambda e: e.name)
    lines = []
    shown = 0
    for e in files:
        if shown >= max_lines:
            lines.append(f"... and {len(files) - shown} more")
            break
        depth = e.name.replace("\\", "/").count("/")
        indent = "  " * depth
        icon = {
            "images": "\U0001F5BC", "videos": "\U0001F3A5", "audio": "\U0001F3B5",
            "documents": "\U0001F4C4", "pdfs": "\U0001F4D5", "apks": "\U0001F4F1", "others": "\U0001F4C1",
        }[classify_extension(e.name)]
        lines.append(f"{indent}{icon} <code>{os.path.basename(e.name)}</code> ({shared_engine.format_size(e.size)})")
        shown += 1
    return "\n".join(lines) if lines else "<i>(empty archive)</i>"


def filter_entries(entries, filter_type: str = None, query: str = None):
    out = []
    for e in entries:
        if e.is_dir:
            continue
        if filter_type and classify_extension(e.name) != filter_type:
            continue
        if query and query.lower() not in e.name.lower():
            continue
        out.append(e)
    return out


def sort_entries(entries, mode: str = "name"):
    if mode == "size":
        return sorted(entries, key=lambda e: e.size, reverse=True)
    if mode == "date":
        return sorted(entries, key=lambda e: e.name)  # date metadata not uniformly available across formats
    if mode == "natural":
        import re

        def natural_key(e):
            return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", e.name)]

        return sorted(entries, key=natural_key)
    return sorted(entries, key=lambda e: e.name.lower())
