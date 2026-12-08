# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - archive type detection (rule N2) + multi-part       │
# │   archive detection (rule N1)                                 │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import re


class ArchiveKind:
    ZIP = "zip"
    SEVENZ = "7z"
    RAR = "rar"
    TAR = "tar"
    TARGZ = "tar.gz"
    TARBZ2 = "tar.bz2"
    TARXZ = "tar.xz"
    GZ = "gz"
    BZ2 = "bz2"
    XZ = "xz"
    ISO = "iso"
    UNKNOWN = "unknown"


DISPLAY_NAMES = {
    ArchiveKind.ZIP: "ZIP",
    ArchiveKind.SEVENZ: "7z",
    ArchiveKind.RAR: "RAR",
    ArchiveKind.TAR: "TAR",
    ArchiveKind.TARGZ: "TAR.GZ",
    ArchiveKind.TARBZ2: "TAR.BZ2",
    ArchiveKind.TARXZ: "TAR.XZ",
    ArchiveKind.GZ: "GZ",
    ArchiveKind.BZ2: "BZ2",
    ArchiveKind.XZ: "XZ",
    ArchiveKind.ISO: "ISO",
    ArchiveKind.UNKNOWN: "Unknown",
}

# Longest-suffix-first extension map (so ".tar.gz" is matched before ".gz").
EXT_KIND_MAP = {
    ".tar.gz": ArchiveKind.TARGZ,
    ".tar.bz2": ArchiveKind.TARBZ2,
    ".tar.xz": ArchiveKind.TARXZ,
    ".tgz": ArchiveKind.TARGZ,
    ".tbz2": ArchiveKind.TARBZ2,
    ".tbz": ArchiveKind.TARBZ2,
    ".txz": ArchiveKind.TARXZ,
    ".zip": ArchiveKind.ZIP,
    ".cbz": ArchiveKind.ZIP,
    ".7z": ArchiveKind.SEVENZ,
    ".rar": ArchiveKind.RAR,
    ".tar": ArchiveKind.TAR,
    ".gz": ArchiveKind.GZ,
    ".bz2": ArchiveKind.BZ2,
    ".xz": ArchiveKind.XZ,
    ".iso": ArchiveKind.ISO,
}
_EXT_SORTED = sorted(EXT_KIND_MAP, key=len, reverse=True)

# Multi-part archive filename patterns (rule N1): .zip.001, .part1.rar, .7z.001, .r00/.r01 ...
MULTIPART_PATTERNS = [
    re.compile(r"^(?P<base>.+\.(?:zip|7z))\.(?P<idx>\d{3})$", re.IGNORECASE),
    re.compile(r"^(?P<base>.+)\.part(?P<idx>\d+)\.rar$", re.IGNORECASE),
    re.compile(r"^(?P<base>.+)\.r(?P<idx>\d{2,3})$", re.IGNORECASE),
    re.compile(r"^(?P<base>.+\.zip)\.z(?P<idx>\d{2,3})$", re.IGNORECASE),
]


def detect_multipart(filename: str):
    """Return (base_key, part_index, pattern_kind) if `filename` matches a known
    multi-part archive naming convention, else None (rule N1)."""
    name = os.path.basename(filename)
    for pattern in MULTIPART_PATTERNS:
        m = pattern.match(name)
        if m:
            base = m.group("base").lower()
            idx = int(m.group("idx"))
            if ".part" in pattern.pattern:
                pkind = "rar_part"
            elif r"\.r(?P<idx>" in pattern.pattern:
                pkind = "rar_rNN"
            elif ".z(?P<idx>" in pattern.pattern:
                pkind = "zip_zNN"
            else:
                pkind = "numeric_split"
            return base, idx, pkind
    return None


def looks_like_archive_name(filename: str) -> bool:
    name = filename.lower()
    if detect_multipart(filename):
        return True
    for ext in _EXT_SORTED:
        if name.endswith(ext):
            return True
    return False


def detect_by_extension(filename: str) -> str:
    name = filename.lower()
    for ext in _EXT_SORTED:
        if name.endswith(ext):
            return EXT_KIND_MAP[ext]
    return ArchiveKind.UNKNOWN


def detect_by_magic(path: str) -> str:
    """Detect the archive type from its file signature / magic bytes (rule N2) -
    NOT just the extension."""
    try:
        with open(path, "rb") as f:
            header = f.read(16)
    except Exception:
        return ArchiveKind.UNKNOWN

    if header.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
        return ArchiveKind.ZIP
    if header.startswith(b"7z\xbc\xaf\x27\x1c"):
        return ArchiveKind.SEVENZ
    if header.startswith((b"Rar!\x1a\x07\x00", b"Rar!\x1a\x07\x01\x00")):
        return ArchiveKind.RAR
    if header.startswith(b"\x1f\x8b"):
        return ArchiveKind.GZ  # refined to TARGZ by detect_archive_kind() via extension
    if header.startswith(b"BZh"):
        return ArchiveKind.BZ2
    if header.startswith(b"\xfd7zXZ\x00"):
        return ArchiveKind.XZ

    # POSIX tar: "ustar" magic string living at byte offset 257
    try:
        with open(path, "rb") as f:
            f.seek(257)
            tar_magic = f.read(5)
        if tar_magic == b"ustar":
            return ArchiveKind.TAR
    except Exception:
        pass

    # ISO9660: "CD001" magic string at one of a few fixed offsets
    try:
        with open(path, "rb") as f:
            for off in (0x8001, 0x8801, 0x9001):
                f.seek(off)
                if f.read(5) == b"CD001":
                    return ArchiveKind.ISO
    except Exception:
        pass

    return ArchiveKind.UNKNOWN


def detect_archive_kind(path: str, filename: str = None) -> str:
    """Magic bytes first, extension used only to disambiguate / refine (e.g. a
    gzip-magic file that is actually a .tar.gz) and as the final fallback when
    the magic bytes are inconclusive (rule N2)."""
    filename = filename or os.path.basename(path)
    by_magic = detect_by_magic(path)
    by_ext = detect_by_extension(filename)

    if by_magic == ArchiveKind.GZ and by_ext == ArchiveKind.TARGZ:
        return ArchiveKind.TARGZ
    if by_magic == ArchiveKind.BZ2 and by_ext == ArchiveKind.TARBZ2:
        return ArchiveKind.TARBZ2
    if by_magic == ArchiveKind.XZ and by_ext == ArchiveKind.TARXZ:
        return ArchiveKind.TARXZ
    if by_magic != ArchiveKind.UNKNOWN:
        return by_magic
    return by_ext


def display_name(kind: str) -> str:
    return DISPLAY_NAMES.get(kind, "Unknown")
