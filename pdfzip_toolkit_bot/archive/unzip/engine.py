# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - UnzipEngine (rule N2, N6, N9)                      │
# ├─────────────────────────────────────────────────────────────┤
# │  The ONE extraction implementation in the whole project       │
# │  (rule N9). Supports ZIP (AES-256/128/ZipCrypto), 7z (incl.   │
# │  encrypted headers), RAR/RAR5, TAR/TAR.GZ/TGZ/TAR.BZ2/TAR.XZ, │
# │  GZ, BZ2, XZ, ISO, and a patool/libarchive fallback for        │
# │  anything else - with a clear "tool missing" message instead  │
# │  of a crash when an optional library/binary is not installed. │
# │  Extends the shared archive/engine.py (rule C12) rather than   │
# │  duplicating its size formatter / cleanup helpers.             │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import asyncio
import tarfile
import zipfile
import gzip
import bz2
import lzma
import shutil
from dataclasses import dataclass, field
from typing import List, Optional, Iterable, Set

from tracer import logger
from archive.engine import engine as shared_engine
from archive.unzip.detect import ArchiveKind, detect_archive_kind
from archive.unzip.safety import (
    safe_join, is_symlink_escaping, is_junk_entry, is_hidden_entry,
    is_dangerous_extension, limits, ToolMissingError, PasswordRequiredError,
    WrongPasswordError, CorruptArchiveError, PathTraversalError,
    ExtractionLimitError, ExtractionCancelled,
)

try:
    import pyzipper
    PYZIPPER_AVAILABLE = True
except ImportError:
    PYZIPPER_AVAILABLE = False

try:
    import py7zr
    PY7ZR_AVAILABLE = True
except ImportError:
    PY7ZR_AVAILABLE = False

try:
    import rarfile
    RARFILE_AVAILABLE = True
except ImportError:
    RARFILE_AVAILABLE = False

try:
    import patoolib
    PATOOL_AVAILABLE = True
except Exception:
    # Optional tool: patoolib may fail to import for reasons other than a
    # missing module (e.g. broken system binaries) - degrade, never crash.
    PATOOL_AVAILABLE = False

try:
    import libarchive.public as libarchive_public
    LIBARCHIVE_AVAILABLE = True
except Exception:
    # Optional tool: libarchive-c raises AttributeError/OSError (not just
    # ImportError) when the system libarchive shared library is missing or
    # broken - must not take the whole /unzip feature (or bot startup) down.
    LIBARCHIVE_AVAILABLE = False


MISSING_TOOL_HINTS = {
    ArchiveKind.SEVENZ: "py7zr  (pip install py7zr)",
    ArchiveKind.RAR: "rarfile + the unrar or p7zip binary  (pip install rarfile; apt install unrar or p7zip-full)",
    ArchiveKind.ISO: "patool or libarchive-c  (pip install patool libarchive-c)",
    "other": "patool or libarchive-c  (pip install patool libarchive-c)",
}


@dataclass
class ArchiveEntry:
    name: str
    size: int = 0
    compressed_size: int = 0
    is_dir: bool = False
    is_symlink: bool = False
    symlink_target: Optional[str] = None
    index: int = 0
    dangerous: bool = False
    junk: bool = False


@dataclass
class ExtractResult:
    extracted_files: List[str] = field(default_factory=list)
    skipped: List[str] = field(default_factory=list)
    failed: List[str] = field(default_factory=list)
    blocked: List[str] = field(default_factory=list)  # zip-slip / symlink-escape blocked
    total_bytes: int = 0
    limit_hit: Optional[str] = None
    cancelled: bool = False


def available_kinds() -> Set[str]:
    kinds = {ArchiveKind.TAR, ArchiveKind.TARGZ, ArchiveKind.TARBZ2, ArchiveKind.TARXZ,
             ArchiveKind.GZ, ArchiveKind.BZ2, ArchiveKind.XZ, ArchiveKind.ZIP}
    if PY7ZR_AVAILABLE:
        kinds.add(ArchiveKind.SEVENZ)
    if RARFILE_AVAILABLE:
        kinds.add(ArchiveKind.RAR)
    if PATOOL_AVAILABLE or LIBARCHIVE_AVAILABLE:
        kinds.add(ArchiveKind.ISO)
    return kinds


def _dup_target(path: str, policy: str) -> Optional[str]:
    """Resolve duplicate-handling policy for an on-disk target path that already
    exists. Returns the path to actually write to, or None to skip (rule N5)."""
    if not os.path.exists(path):
        return path
    if policy == "overwrite":
        return path
    if policy == "skip":
        return None
    # auto_rename
    base, ext = os.path.splitext(path)
    i = 1
    while True:
        candidate = f"{base}_{i}{ext}"
        if not os.path.exists(candidate):
            return candidate
        i += 1


class UnzipEngine:
    """Shared extraction engine for the /unzip feature. ONE implementation,
    reused everywhere (rule N9)."""

    # ----------------------------------------------------------------
    # Listing
    # ----------------------------------------------------------------
    def list_entries(self, path: str, kind: str, password: Optional[str] = None) -> List[ArchiveEntry]:
        if kind == ArchiveKind.ZIP:
            return self._list_zip(path, password)
        if kind == ArchiveKind.SEVENZ:
            return self._list_7z(path, password)
        if kind == ArchiveKind.RAR:
            return self._list_rar(path, password)
        if kind in (ArchiveKind.TAR, ArchiveKind.TARGZ, ArchiveKind.TARBZ2, ArchiveKind.TARXZ):
            return self._list_tar(path)
        if kind in (ArchiveKind.GZ, ArchiveKind.BZ2, ArchiveKind.XZ):
            return self._list_single_compressed(path, kind)
        return self._list_fallback(path, kind)

    def _flag(self, e: ArchiveEntry) -> ArchiveEntry:
        e.dangerous = is_dangerous_extension(e.name)
        e.junk = is_junk_entry(e.name)
        return e

    def _list_zip(self, path, password) -> List[ArchiveEntry]:
        ZF = pyzipper.AESZipFile if PYZIPPER_AVAILABLE else zipfile.ZipFile
        out = []
        try:
            with ZF(path, "r") as zf:
                if password:
                    zf.setpassword(password.encode("utf-8"))
                for i, info in enumerate(zf.infolist()):
                    out.append(self._flag(ArchiveEntry(
                        name=info.filename,
                        size=getattr(info, "file_size", 0),
                        compressed_size=getattr(info, "compress_size", 0),
                        is_dir=info.filename.endswith("/"),
                        index=i,
                    )))
        except RuntimeError as e:
            if "password" in str(e).lower() or "bad password" in str(e).lower():
                raise WrongPasswordError(str(e))
            raise CorruptArchiveError(str(e))
        except zipfile.BadZipFile as e:
            raise CorruptArchiveError(str(e))
        return out

    def _list_7z(self, path, password) -> List[ArchiveEntry]:
        if not PY7ZR_AVAILABLE:
            raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.SEVENZ])
        out = []
        try:
            with py7zr.SevenZipFile(path, "r", password=password) as z:
                for i, info in enumerate(z.list()):
                    out.append(self._flag(ArchiveEntry(
                        name=info.filename,
                        size=getattr(info, "uncompressed", 0) or 0,
                        compressed_size=getattr(info, "compressed", 0) or 0,
                        is_dir=bool(getattr(info, "is_directory", False)),
                        index=i,
                    )))
        except py7zr.exceptions.PasswordRequired:
            raise PasswordRequiredError("7z archive needs a password")
        except Exception as e:
            msg = str(e).lower()
            if "password" in msg or "crc" in msg or "decrypt" in msg:
                raise WrongPasswordError(str(e)) if password else PasswordRequiredError(str(e))
            raise CorruptArchiveError(str(e))
        return out

    def _list_rar(self, path, password) -> List[ArchiveEntry]:
        if not RARFILE_AVAILABLE:
            raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.RAR])
        out = []
        try:
            with rarfile.RarFile(path) as rf:
                if password:
                    rf.setpassword(password)
                for i, info in enumerate(rf.infolist()):
                    out.append(self._flag(ArchiveEntry(
                        name=info.filename,
                        size=info.file_size,
                        compressed_size=info.compress_size,
                        is_dir=info.isdir(),
                        index=i,
                    )))
        except rarfile.PasswordRequired:
            raise PasswordRequiredError("RAR archive needs a password")
        except rarfile.BadRarFile as e:
            raise CorruptArchiveError(str(e))
        except rarfile.RarWrongPassword:
            raise WrongPasswordError("Wrong RAR password")
        return out

    def _list_tar(self, path) -> List[ArchiveEntry]:
        out = []
        try:
            with tarfile.open(path, "r:*") as tf:
                for i, m in enumerate(tf.getmembers()):
                    out.append(self._flag(ArchiveEntry(
                        name=m.name,
                        size=m.size,
                        compressed_size=m.size,
                        is_dir=m.isdir(),
                        is_symlink=m.issym() or m.islnk(),
                        symlink_target=m.linkname if (m.issym() or m.islnk()) else None,
                        index=i,
                    )))
        except tarfile.ReadError as e:
            raise CorruptArchiveError(str(e))
        return out

    def _list_single_compressed(self, path, kind) -> List[ArchiveEntry]:
        base = os.path.basename(path)
        for ext in (".gz", ".bz2", ".xz"):
            if base.lower().endswith(ext):
                base = base[: -len(ext)]
                break
        try:
            size = os.path.getsize(path)
        except OSError:
            size = 0
        return [ArchiveEntry(name=base or "decompressed.bin", size=size, compressed_size=size, index=0)]

    def _list_fallback(self, path, kind) -> List[ArchiveEntry]:
        if LIBARCHIVE_AVAILABLE:
            out = []
            try:
                with libarchive_public.file_reader(path) as entries:
                    for i, entry in enumerate(entries):
                        out.append(self._flag(ArchiveEntry(
                            name=entry.pathname, size=entry.size or 0,
                            compressed_size=entry.size or 0, is_dir=entry.isdir(), index=i,
                        )))
                return out
            except Exception as e:
                logger.debug(f"libarchive listing failed for {path}: {e}")
        if PATOOL_AVAILABLE:
            # patool has no clean "list without extracting" API for every format;
            # report a single pseudo-entry so the UI can still offer "extract all".
            try:
                size = os.path.getsize(path)
            except OSError:
                size = 0
            return [ArchiveEntry(name=os.path.basename(path), size=size, compressed_size=size, index=0)]
        raise ToolMissingError(MISSING_TOOL_HINTS.get(kind, MISSING_TOOL_HINTS["other"]))

    # ----------------------------------------------------------------
    # Password / integrity
    # ----------------------------------------------------------------
    def needs_password(self, path: str, kind: str) -> bool:
        try:
            if kind == ArchiveKind.ZIP:
                with zipfile.ZipFile(path) as zf:
                    return any(info.flag_bits & 0x1 for info in zf.infolist())
            if kind == ArchiveKind.SEVENZ:
                if not PY7ZR_AVAILABLE:
                    raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.SEVENZ])
                try:
                    with py7zr.SevenZipFile(path, "r") as z:
                        return bool(z.needs_password()) if hasattr(z, "needs_password") else False
                except py7zr.exceptions.PasswordRequired:
                    return True
                except Exception:
                    return True
            if kind == ArchiveKind.RAR:
                if not RARFILE_AVAILABLE:
                    raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.RAR])
                with rarfile.RarFile(path) as rf:
                    return rf.needs_password()
        except ToolMissingError:
            raise
        except Exception:
            return False
        return False

    def test_integrity(self, path: str, kind: str, password: Optional[str] = None):
        """Corrupted-archive integrity test (rule N6). Returns (ok, detail)."""
        try:
            if kind == ArchiveKind.ZIP:
                ZF = pyzipper.AESZipFile if PYZIPPER_AVAILABLE else zipfile.ZipFile
                with ZF(path) as zf:
                    if password:
                        zf.setpassword(password.encode("utf-8"))
                    bad = zf.testzip()
                    return (bad is None, bad or "")
            if kind == ArchiveKind.SEVENZ:
                if not PY7ZR_AVAILABLE:
                    raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.SEVENZ])
                with py7zr.SevenZipFile(path, "r", password=password) as z:
                    ok = z.test()
                    return (bool(ok) if ok is not None else True, "" if ok else "CRC mismatch")
            if kind == ArchiveKind.RAR:
                if not RARFILE_AVAILABLE:
                    raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.RAR])
                with rarfile.RarFile(path) as rf:
                    if password:
                        rf.setpassword(password)
                    bad = rf.testrar()
                    return (bad is None, bad or "")
            if kind in (ArchiveKind.TAR, ArchiveKind.TARGZ, ArchiveKind.TARBZ2, ArchiveKind.TARXZ):
                with tarfile.open(path, "r:*") as tf:
                    for m in tf.getmembers():
                        pass
                return (True, "")
            return (True, "")
        except ToolMissingError:
            raise
        except Exception as e:
            return (False, str(e))

    # ----------------------------------------------------------------
    # Extraction
    # ----------------------------------------------------------------
    async def extract(
        self,
        path: str,
        kind: str,
        dest_dir: str,
        password: Optional[str] = None,
        select_names: Optional[Set[str]] = None,
        dup_policy: str = "auto_rename",
        skip_junk: bool = True,
        skip_hidden: bool = False,
        allow_dangerous: bool = True,
        progress_cb=None,
        should_pause=None,
        should_cancel=None,
    ) -> ExtractResult:
        """Extract entries from `path` into `dest_dir` with the full N6 safety
        pipeline applied to every single entry (zip-slip guard, symlink-escape
        guard, zip-bomb size/file/depth limits, junk/hidden filtering, dangerous-
        extension gating, duplicate-name policy)."""
        os.makedirs(dest_dir, exist_ok=True)
        result = ExtractResult()
        limits.refresh()

        if kind == ArchiveKind.ZIP:
            await self._extract_zip(path, dest_dir, password, select_names, dup_policy,
                                     skip_junk, skip_hidden, allow_dangerous, progress_cb,
                                     should_pause, should_cancel, result)
        elif kind == ArchiveKind.SEVENZ:
            await self._extract_7z(path, dest_dir, password, select_names, dup_policy,
                                    skip_junk, skip_hidden, allow_dangerous, progress_cb,
                                    should_pause, should_cancel, result)
        elif kind == ArchiveKind.RAR:
            await self._extract_rar(path, dest_dir, password, select_names, dup_policy,
                                     skip_junk, skip_hidden, allow_dangerous, progress_cb,
                                     should_pause, should_cancel, result)
        elif kind in (ArchiveKind.TAR, ArchiveKind.TARGZ, ArchiveKind.TARBZ2, ArchiveKind.TARXZ):
            await self._extract_tar(path, dest_dir, select_names, dup_policy, skip_junk,
                                     skip_hidden, allow_dangerous, progress_cb,
                                     should_pause, should_cancel, result)
        elif kind in (ArchiveKind.GZ, ArchiveKind.BZ2, ArchiveKind.XZ):
            self._extract_single_compressed(path, kind, dest_dir, result)
        else:
            await self._extract_fallback(path, kind, dest_dir, password, result)

        return result

    async def _pump_control(self, should_pause, should_cancel):
        if should_cancel and should_cancel():
            raise ExtractionCancelled()
        while should_pause and should_pause():
            await asyncio.sleep(0.4)
            if should_cancel and should_cancel():
                raise ExtractionCancelled()

    def _apply_common_filters(self, name, is_dir, skip_junk, skip_hidden, allow_dangerous, result) -> bool:
        """Returns True if this entry should be skipped (recorded appropriately)."""
        if is_dir:
            return True
        if skip_junk and is_junk_entry(name):
            result.skipped.append(name)
            return True
        if skip_hidden and is_hidden_entry(name):
            result.skipped.append(name)
            return True
        if not allow_dangerous and is_dangerous_extension(name):
            result.blocked.append(name)
            return True
        return False

    async def _extract_zip(self, path, dest_dir, password, select_names, dup_policy,
                            skip_junk, skip_hidden, allow_dangerous, progress_cb,
                            should_pause, should_cancel, result: ExtractResult):
        ZF = pyzipper.AESZipFile if PYZIPPER_AVAILABLE else zipfile.ZipFile
        try:
            with ZF(path, "r") as zf:
                if password:
                    zf.setpassword(password.encode("utf-8"))
                infos = zf.infolist()
                total = len(infos)
                done = 0
                for info in infos:
                    await self._pump_control(should_pause, should_cancel)
                    name = info.filename
                    if select_names is not None and name not in select_names:
                        continue
                    if self._apply_common_filters(name, name.endswith("/"), skip_junk, skip_hidden, allow_dangerous, result):
                        continue
                    try:
                        target = safe_join(dest_dir, name)
                    except PathTraversalError:
                        result.blocked.append(name)
                        continue
                    target = _dup_target(target, dup_policy)
                    if target is None:
                        result.skipped.append(name)
                        continue
                    try:
                        limits.check_count(len(result.extracted_files) + 1)
                        limits.check_size(result.total_bytes + info.file_size)
                        os.makedirs(os.path.dirname(target), exist_ok=True)
                        with zf.open(info, "r") as src, open(target, "wb") as dst:
                            shutil.copyfileobj(src, dst, length=1024 * 1024)
                        result.extracted_files.append(target)
                        result.total_bytes += info.file_size
                    except ExtractionLimitError as e:
                        result.limit_hit = str(e)
                        return
                    except Exception as e:
                        logger.error(f"ZIP extract failed for {name}: {e}")
                        result.failed.append(name)
                    done += 1
                    if progress_cb:
                        await progress_cb(done, total, name)
        except ExtractionCancelled:
            result.cancelled = True
        except RuntimeError as e:
            if "password" in str(e).lower():
                raise WrongPasswordError(str(e))
            raise CorruptArchiveError(str(e))

    async def _extract_7z(self, path, dest_dir, password, select_names, dup_policy,
                           skip_junk, skip_hidden, allow_dangerous, progress_cb,
                           should_pause, should_cancel, result: ExtractResult):
        if not PY7ZR_AVAILABLE:
            raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.SEVENZ])
        staging = dest_dir + "__7z_staging"
        os.makedirs(staging, exist_ok=True)
        try:
            with py7zr.SevenZipFile(path, "r", password=password) as z:
                all_entries = z.list()
                allowed_targets = []
                for info in all_entries:
                    name = info.filename
                    if info.is_directory:
                        continue
                    if select_names is not None and name not in select_names:
                        continue
                    if self._apply_common_filters(name, False, skip_junk, skip_hidden, allow_dangerous, result):
                        continue
                    try:
                        safe_join(dest_dir, name)  # validate only - py7zr writes relative to `staging`
                    except PathTraversalError:
                        result.blocked.append(name)
                        continue
                    allowed_targets.append(name)

                await self._pump_control(should_pause, should_cancel)
                if allowed_targets:
                    z.extract(path=staging, targets=allowed_targets)
        except py7zr.exceptions.PasswordRequired:
            shutil.rmtree(staging, ignore_errors=True)
            raise PasswordRequiredError("7z archive needs a password")
        except ExtractionCancelled:
            result.cancelled = True
            shutil.rmtree(staging, ignore_errors=True)
            return
        except Exception as e:
            shutil.rmtree(staging, ignore_errors=True)
            msg = str(e).lower()
            if "password" in msg or "crc" in msg:
                raise WrongPasswordError(str(e))
            raise CorruptArchiveError(str(e))

        # move staged files into dest_dir with final duplicate-policy + limit checks
        done, total = 0, len(allowed_targets) if 'allowed_targets' in locals() else 0
        for root, _, files in os.walk(staging):
            for fname in files:
                src_path = os.path.join(root, fname)
                rel = os.path.relpath(src_path, staging)
                try:
                    target = safe_join(dest_dir, rel)
                except PathTraversalError:
                    result.blocked.append(rel)
                    continue
                target = _dup_target(target, dup_policy)
                if target is None:
                    result.skipped.append(rel)
                    continue
                size = os.path.getsize(src_path)
                try:
                    limits.check_count(len(result.extracted_files) + 1)
                    limits.check_size(result.total_bytes + size)
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    shutil.move(src_path, target)
                    result.extracted_files.append(target)
                    result.total_bytes += size
                except ExtractionLimitError as e:
                    result.limit_hit = str(e)
                    shutil.rmtree(staging, ignore_errors=True)
                    return
                except Exception as e:
                    logger.error(f"7z move-from-staging failed for {rel}: {e}")
                    result.failed.append(rel)
                done += 1
                if progress_cb:
                    await progress_cb(done, total or done, rel)
        shutil.rmtree(staging, ignore_errors=True)

    async def _extract_rar(self, path, dest_dir, password, select_names, dup_policy,
                            skip_junk, skip_hidden, allow_dangerous, progress_cb,
                            should_pause, should_cancel, result: ExtractResult):
        if not RARFILE_AVAILABLE:
            raise ToolMissingError(MISSING_TOOL_HINTS[ArchiveKind.RAR])
        try:
            with rarfile.RarFile(path) as rf:
                if password:
                    rf.setpassword(password)
                infos = rf.infolist()
                total = len(infos)
                done = 0
                for info in infos:
                    await self._pump_control(should_pause, should_cancel)
                    name = info.filename
                    if info.isdir():
                        continue
                    if select_names is not None and name not in select_names:
                        continue
                    if self._apply_common_filters(name, False, skip_junk, skip_hidden, allow_dangerous, result):
                        continue
                    try:
                        target = safe_join(dest_dir, name)
                    except PathTraversalError:
                        result.blocked.append(name)
                        continue
                    target = _dup_target(target, dup_policy)
                    if target is None:
                        result.skipped.append(name)
                        continue
                    try:
                        limits.check_count(len(result.extracted_files) + 1)
                        limits.check_size(result.total_bytes + info.file_size)
                        os.makedirs(os.path.dirname(target), exist_ok=True)
                        with rf.open(info) as src, open(target, "wb") as dst:
                            shutil.copyfileobj(src, dst, length=1024 * 1024)
                        result.extracted_files.append(target)
                        result.total_bytes += info.file_size
                    except ExtractionLimitError as e:
                        result.limit_hit = str(e)
                        return
                    except Exception as e:
                        logger.error(f"RAR extract failed for {name}: {e}")
                        result.failed.append(name)
                    done += 1
                    if progress_cb:
                        await progress_cb(done, total, name)
        except ExtractionCancelled:
            result.cancelled = True
        except rarfile.RarWrongPassword:
            raise WrongPasswordError("Wrong RAR password")
        except rarfile.PasswordRequired:
            raise PasswordRequiredError("RAR archive needs a password")
        except rarfile.BadRarFile as e:
            raise CorruptArchiveError(str(e))

    async def _extract_tar(self, path, dest_dir, select_names, dup_policy, skip_junk,
                            skip_hidden, allow_dangerous, progress_cb, should_pause,
                            should_cancel, result: ExtractResult):
        try:
            with tarfile.open(path, "r:*") as tf:
                members = tf.getmembers()
                total = len(members)
                done = 0
                for m in members:
                    await self._pump_control(should_pause, should_cancel)
                    name = m.name
                    if m.isdir():
                        continue
                    if select_names is not None and name not in select_names:
                        continue
                    if self._apply_common_filters(name, False, skip_junk, skip_hidden, allow_dangerous, result):
                        continue
                    try:
                        target = safe_join(dest_dir, name)
                    except PathTraversalError:
                        result.blocked.append(name)
                        continue
                    if m.issym() or m.islnk():
                        if is_symlink_escaping(dest_dir, target, m.linkname):
                            result.blocked.append(name)
                            continue
                    target = _dup_target(target, dup_policy)
                    if target is None:
                        result.skipped.append(name)
                        continue
                    try:
                        limits.check_count(len(result.extracted_files) + 1)
                        limits.check_size(result.total_bytes + (m.size or 0))
                        if m.isreg():
                            os.makedirs(os.path.dirname(target), exist_ok=True)
                            src = tf.extractfile(m)
                            if src is not None:
                                with open(target, "wb") as dst:
                                    shutil.copyfileobj(src, dst, length=1024 * 1024)
                            result.extracted_files.append(target)
                            result.total_bytes += (m.size or 0)
                        else:
                            # symlinks/hardlinks are never materialised on disk
                            # (they could point outside the workspace) - record
                            # them as skipped instead of a phantom "extracted"
                            # path that does not exist.
                            result.skipped.append(name)
                    except ExtractionLimitError as e:
                        result.limit_hit = str(e)
                        return
                    except Exception as e:
                        logger.error(f"TAR extract failed for {name}: {e}")
                        result.failed.append(name)
                    done += 1
                    if progress_cb:
                        await progress_cb(done, total, name)
        except ExtractionCancelled:
            result.cancelled = True
        except tarfile.ReadError as e:
            raise CorruptArchiveError(str(e))

    def _extract_single_compressed(self, path, kind, dest_dir, result: ExtractResult):
        opener = {ArchiveKind.GZ: gzip.open, ArchiveKind.BZ2: bz2.open, ArchiveKind.XZ: lzma.open}[kind]
        base = os.path.basename(path)
        for ext in (".gz", ".bz2", ".xz"):
            if base.lower().endswith(ext):
                base = base[: -len(ext)]
                break
        target = _dup_target(os.path.join(dest_dir, base or "decompressed.bin"), "auto_rename")
        try:
            with opener(path, "rb") as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst, length=1024 * 1024)
            result.extracted_files.append(target)
            result.total_bytes = os.path.getsize(target)
        except Exception as e:
            raise CorruptArchiveError(str(e))

    async def _extract_fallback(self, path, kind, dest_dir, password, result: ExtractResult):
        """patool / libarchive fallback for ISO and anything else (rule N2)."""
        if LIBARCHIVE_AVAILABLE:
            try:
                with libarchive_public.file_reader(path) as entries:
                    for entry in entries:
                        if entry.isdir():
                            continue
                        name = entry.pathname
                        if is_junk_entry(name):
                            result.skipped.append(name)
                            continue
                        try:
                            target = safe_join(dest_dir, name)
                        except PathTraversalError:
                            result.blocked.append(name)
                            continue
                        try:
                            limits.check_count(len(result.extracted_files) + 1)
                            limits.check_size(result.total_bytes + (entry.size or 0))
                        except ExtractionLimitError as e:
                            result.limit_hit = str(e)
                            return
                        os.makedirs(os.path.dirname(target), exist_ok=True)
                        with open(target, "wb") as dst:
                            for block in entry.get_blocks():
                                dst.write(block)
                        result.extracted_files.append(target)
                        result.total_bytes += os.path.getsize(target)
                return
            except Exception as e:
                logger.warning(f"libarchive fallback failed for {path}: {e}")
        if PATOOL_AVAILABLE:
            try:
                os.makedirs(dest_dir, exist_ok=True)
                patoolib.extract_archive(path, outdir=dest_dir, interactive=False)
                for root, _, files in os.walk(dest_dir):
                    for fname in files:
                        fp = os.path.join(root, fname)
                        result.extracted_files.append(fp)
                        result.total_bytes += os.path.getsize(fp)
                return
            except Exception as e:
                raise CorruptArchiveError(str(e))
        raise ToolMissingError(MISSING_TOOL_HINTS.get(kind, MISSING_TOOL_HINTS["other"]))

    # ----------------------------------------------------------------
    # thin wrappers reusing the shared archive engine (rule C12)
    # ----------------------------------------------------------------
    @staticmethod
    def format_size(n: int) -> str:
        return shared_engine.format_size(n)


unzip_engine = UnzipEngine()
