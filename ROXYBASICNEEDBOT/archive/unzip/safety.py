# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - safety & limits (rule N6)                          │
# ├─────────────────────────────────────────────────────────────┤
# │  zip-slip / path traversal protection, symlink-escape         │
# │  blocking, zip-bomb limits (wired to the MAX_EXTRACT_SIZE /    │
# │  MAX_EXTRACT_FILES / MAX_NEST_DEPTH env vars already reserved │
# │  in core/nexus.py's BotSettings from Phase 1), dangerous-      │
# │  extension detection, junk-file filtering.                     │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
from core.nexus import settings

DANGEROUS_EXTENSIONS = {
    ".exe", ".bat", ".cmd", ".scr", ".apk", ".msi", ".com", ".vbs", ".vbe",
    ".ps1", ".sh", ".jar", ".js", ".jse", ".wsf", ".wsh", ".lnk", ".dll",
}

JUNK_BASENAMES = {"thumbs.db", ".ds_store", "desktop.ini", "icon\r"}
JUNK_DIR_TOKENS = ("__macosx",)


class UnzipError(Exception):
    """Base class for /unzip-specific errors."""


class ToolMissingError(UnzipError):
    """Raised when the archive type needs a library/binary that is not installed (rule N2)."""


class PasswordRequiredError(UnzipError):
    pass


class WrongPasswordError(UnzipError):
    pass


class CorruptArchiveError(UnzipError):
    pass


class PathTraversalError(UnzipError):
    """zip-slip / path traversal attempt detected (rule N6)."""


class ExtractionLimitError(UnzipError):
    """A configured safety limit (size/files/depth) would be exceeded (rule N6)."""


class ExtractionCancelled(UnzipError):
    """Raised internally to unwind the extraction loop on user /cancel (rule N6/N7)."""


def is_junk_entry(name: str) -> bool:
    """Thumbs.db / .DS_Store / __MACOSX junk-file filtering (rule N5)."""
    norm = name.replace("\\", "/").lower()
    parts = [p for p in norm.split("/") if p]
    if not parts:
        return False
    if parts[-1] in JUNK_BASENAMES:
        return True
    for part in parts[:-1]:
        if part in JUNK_DIR_TOKENS:
            return True
    return False


def is_hidden_entry(name: str) -> bool:
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    return base.startswith(".") and base not in ("", ".", "..")


def is_dangerous_extension(name: str) -> bool:
    _, ext = os.path.splitext(name)
    return ext.lower() in DANGEROUS_EXTENSIONS


def safe_join(base_dir: str, entry_name: str) -> str:
    """Compute the on-disk path for `entry_name` extracted under `base_dir`,
    raising PathTraversalError if the resolved path would escape `base_dir`
    (zip-slip protection, rule N6)."""
    norm = entry_name.replace("\\", "/").lstrip("/")
    if norm.startswith("../") or "/../" in norm or norm == "..":
        raise PathTraversalError(f"Blocked path-traversal entry: {entry_name!r}")
    base_real = os.path.realpath(base_dir)
    target = os.path.realpath(os.path.join(base_dir, norm))
    try:
        common = os.path.commonpath([base_real, target])
    except ValueError:
        # happens on Windows when comparing paths across different drives
        raise PathTraversalError(f"Blocked path-traversal entry: {entry_name!r}")
    if common != base_real:
        raise PathTraversalError(f"Blocked path-traversal entry: {entry_name!r}")
    return target


def is_symlink_escaping(base_dir: str, link_path: str, link_target: str) -> bool:
    """Block symlinks whose target resolves outside `base_dir` (rule N6)."""
    try:
        base_real = os.path.realpath(base_dir)
        if os.path.isabs(link_target):
            resolved = os.path.realpath(link_target)
        else:
            resolved = os.path.realpath(os.path.join(os.path.dirname(link_path), link_target))
        return os.path.commonpath([base_real, resolved]) != base_real
    except Exception:
        return True  # fail closed - treat anything unresolvable as escaping


class ExtractionLimits:
    """Reads MAX_EXTRACT_SIZE / MAX_EXTRACT_FILES / MAX_NEST_DEPTH from the
    unified config (core/nexus.py BotSettings, already reserved in Phase 1 -
    this is where they get wired in, rule N6/N8)."""

    def __init__(self):
        self.refresh()

    def refresh(self):
        self.max_size = int(getattr(settings, "MAX_EXTRACT_SIZE", 2 * 1024 ** 3) or 2 * 1024 ** 3)
        self.max_files = int(getattr(settings, "MAX_EXTRACT_FILES", 5000) or 5000)
        self.max_depth = int(getattr(settings, "MAX_NEST_DEPTH", 5) or 5)
        self.parallel_uploads = max(1, int(getattr(settings, "UNZIP_PARALLEL_UPLOADS", 3) or 3))

    def check_size(self, cumulative_bytes: int) -> None:
        if cumulative_bytes > self.max_size:
            raise ExtractionLimitError(
                f"MAX_EXTRACT_SIZE ({self.max_size} bytes) would be exceeded - possible zip-bomb."
            )

    def check_count(self, cumulative_files: int) -> None:
        if cumulative_files > self.max_files:
            raise ExtractionLimitError(
                f"MAX_EXTRACT_FILES ({self.max_files}) would be exceeded - possible zip-bomb."
            )

    def check_depth(self, depth: int) -> None:
        if depth > self.max_depth:
            raise ExtractionLimitError(f"MAX_NEST_DEPTH ({self.max_depth}) would be exceeded.")


limits = ExtractionLimits()
