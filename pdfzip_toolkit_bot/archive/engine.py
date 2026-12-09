# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Shared archive engine: ZIP / TAR.GZ / 7z  (rule C12)        │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of ZIP BOT's modules/roxybot_zipmaker.py +              │
# │  modules/roxybot_tarmaker.py + modules/roxybot_7zmaker.py      │
# │  into ONE engine, reused by:                                  │
# │    - archive/create_flow.py   (the /create command flow)      │
# │    - pdftools/reactor/ops/pdf_archive.py (PDF -> zip/tar)      │
# │    - archive/unzip/* (Phase 2 /unzip extractor: extraction,    │
# │      "send as new archive" repack, and read_encrypted_zip())  │
# ├─────────────────────────────────────────────────────────────┤
# │  Phase 2 addition (rule C12 fix): create_archive_from_dir()    │
# │  lets callers that already have a plain directory of files    │
# │  (pdf_archive.py's zipTarPDF, previously calling               │
# │  shutil.make_archive() directly) build their ZIP/TAR through   │
# │  this SAME shared engine instead of a second ad-hoc copy of    │
# │  the archiving code.                                           │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

import os
import time
import zipfile
import tarfile
from datetime import datetime
from enum import Enum

from tracer import logger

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


class EncryptionType(Enum):
    NONE = "none"
    ZIPCRYPTO = "zipcrypto"
    AES_128 = "aes128"
    AES_256 = "aes256"


ENCRYPTION_DISPLAY_NAMES = {
    EncryptionType.NONE: "No Encryption",
    EncryptionType.ZIPCRYPTO: "ZipCrypto (Standard)",
    EncryptionType.AES_128: "AES-128",
    EncryptionType.AES_256: "AES-256 (Most Secure)",
}

DOWNLOAD_PATH = "downloads"
ARCHIVE_PATH = "archives"


class ArchiveEngine:
    """ONE archive engine for the whole project (rule C12)."""

    def __init__(self):
        os.makedirs(DOWNLOAD_PATH, exist_ok=True)
        os.makedirs(ARCHIVE_PATH, exist_ok=True)

    # ---------------- helpers ----------------
    @staticmethod
    def is_zip_encryption_available() -> bool:
        return PYZIPPER_AVAILABLE

    @staticmethod
    def is_7z_available() -> bool:
        return PY7ZR_AVAILABLE

    @staticmethod
    def get_available_encryptions() -> list:
        encryptions = [EncryptionType.NONE]
        if PYZIPPER_AVAILABLE:
            encryptions.extend([EncryptionType.ZIPCRYPTO, EncryptionType.AES_128, EncryptionType.AES_256])
        return encryptions

    @staticmethod
    def format_size(size_bytes: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    @staticmethod
    def get_archive_size(path: str) -> int:
        try:
            return os.path.getsize(path)
        except Exception:
            return 0

    @staticmethod
    def cleanup_files(file_paths: list):
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                logger.warning(f"Could not delete file {file_path}: {e}")

    @staticmethod
    def cleanup_archive(archive_path: str):
        try:
            if os.path.exists(archive_path):
                os.remove(archive_path)
        except Exception as e:
            logger.warning(f"Could not delete archive {archive_path}: {e}")

    # ---------------- ZIP (ported from roxybot_zipmaker.py) ----------------
    async def create_zip(self, file_paths: list, zip_name: str = None, password: str = None,
                          encryption_type: "EncryptionType" = EncryptionType.AES_256) -> str:
        if not zip_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_name = f"PdfZipToolkitBot_Archive_{timestamp}.zip"
        if not zip_name.endswith('.zip'):
            zip_name += '.zip'
        zip_file_path = os.path.join(ARCHIVE_PATH, zip_name)

        if password and PYZIPPER_AVAILABLE and encryption_type != EncryptionType.NONE:
            if encryption_type == EncryptionType.AES_256:
                with pyzipper.AESZipFile(zip_file_path, 'w', compression=pyzipper.ZIP_DEFLATED,
                                          encryption=pyzipper.WZ_AES, compresslevel=9) as zipf:
                    zipf.setpassword(password.encode('utf-8'))
                    zipf.setencryption(pyzipper.WZ_AES, nbits=256)
                    for fp in file_paths:
                        if os.path.exists(fp):
                            zipf.write(fp, os.path.basename(fp))
            elif encryption_type == EncryptionType.AES_128:
                with pyzipper.AESZipFile(zip_file_path, 'w', compression=pyzipper.ZIP_DEFLATED,
                                          encryption=pyzipper.WZ_AES, compresslevel=9) as zipf:
                    zipf.setpassword(password.encode('utf-8'))
                    zipf.setencryption(pyzipper.WZ_AES, nbits=128)
                    for fp in file_paths:
                        if os.path.exists(fp):
                            zipf.write(fp, os.path.basename(fp))
            elif encryption_type == EncryptionType.ZIPCRYPTO:
                with zipfile.ZipFile(zip_file_path, 'w', compression=zipfile.ZIP_DEFLATED) as zipf:
                    zipf.setpassword(password.encode('utf-8'))
                    for fp in file_paths:
                        if os.path.exists(fp):
                            zipf.write(fp, os.path.basename(fp))
        else:
            with zipfile.ZipFile(zip_file_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for fp in file_paths:
                    if os.path.exists(fp):
                        zipf.write(fp, os.path.basename(fp))
        return zip_file_path

    async def read_encrypted_zip(self, zip_path: str, password: str = None) -> list:
        """Extract an (optionally encrypted) ZIP. Superseded for the full /unzip
        feature by archive/unzip/engine.py's UnzipEngine (rule N9 - only one
        extraction implementation), but kept here unchanged since other Phase 1
        code may still call it directly."""
        extracted_files = []
        extract_dir = os.path.join(DOWNLOAD_PATH, f"extracted_{int(time.time())}")
        os.makedirs(extract_dir, exist_ok=True)
        if PYZIPPER_AVAILABLE:
            with pyzipper.AESZipFile(zip_path, 'r') as zipf:
                if password:
                    zipf.setpassword(password.encode('utf-8'))
                zipf.extractall(extract_dir)
                extracted_files = [os.path.join(extract_dir, n) for n in zipf.namelist()]
        else:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                if password:
                    zipf.setpassword(password.encode('utf-8'))
                zipf.extractall(extract_dir)
                extracted_files = [os.path.join(extract_dir, n) for n in zipf.namelist()]
        return extracted_files

    # ---------------- TAR / TAR.GZ (ported from roxybot_tarmaker.py) ----------------
    async def create_tar(self, files: list, archive_name: str, compress: bool = True) -> str:
        extension, mode = (".tar.gz", "w:gz") if compress else (".tar", "w")
        archive_path = os.path.join(ARCHIVE_PATH, f"{archive_name}{extension}")
        logger.info(f"Creating TAR archive: {archive_path} ({len(files)} files)")
        with tarfile.open(archive_path, mode) as tar:
            for fp in files:
                if os.path.exists(fp):
                    arcname = os.path.basename(fp)
                    parts = arcname.split("_", 2)
                    if len(parts) >= 3:
                        arcname = parts[2]
                    tar.add(fp, arcname=arcname)
        return archive_path

    # ---------------- 7z (ported from roxybot_7zmaker.py) ----------------
    async def create_7z(self, files: list, archive_name: str, password: str = None) -> str:
        if not PY7ZR_AVAILABLE:
            raise ImportError("py7zr is not installed. Run: pip install py7zr")
        archive_path = os.path.join(ARCHIVE_PATH, f"{archive_name}.7z")
        logger.info(f"Creating 7z archive: {archive_path} ({len(files)} files, encrypted={'yes' if password else 'no'})")
        with py7zr.SevenZipFile(archive_path, 'w', password=password) as archive:
            for fp in files:
                if os.path.exists(fp):
                    arcname = os.path.basename(fp)
                    parts = arcname.split("_", 2)
                    if len(parts) >= 3:
                        arcname = parts[2]
                    archive.write(fp, arcname)
        return archive_path

    # ---------------- unified dispatcher used by callers ----------------
    async def create_archive(self, fmt: str, files: list, name: str, password: str = None,
                              encryption: "EncryptionType" = EncryptionType.AES_256) -> str:
        """fmt: 'zip' | 'tar' | '7z'"""
        if fmt == "zip":
            return await self.create_zip(files, name, password, encryption if password else EncryptionType.NONE)
        elif fmt == "tar":
            return await self.create_tar(files, name, compress=True)
        elif fmt == "7z":
            return await self.create_7z(files, name, password)
        raise ValueError(f"Unsupported archive format: {fmt}")

    # ---------------- Phase 2 addition (rule C12 fix) ----------------
    async def create_archive_from_dir(self, source_dir: str, output_base_path: str, fmt: str = "zip") -> str:
        """Build a ZIP or TAR archive from an entire directory tree (preserving
        the relative folder structure), through this SAME shared engine, for
        callers that already have a plain staging directory on disk rather than
        a flat file list - e.g. pdftools/reactor/ops/pdf_archive.py's
        PDF-to-images "send as ZIP/TAR" option (rule C12), which previously
        called shutil.make_archive() directly instead of the shared engine.

        fmt: 'zip' | 'tar'  (7z is intentionally not offered here because the
        PDF->images->archive flow never asked for 7z/password in either source
        bot; use create_archive()/create_7z() directly if that is ever needed.)
        Returns the final archive path (with the correct extension appended).
        """
        if fmt == "zip":
            out_path = output_base_path if output_base_path.endswith(".zip") else output_base_path + ".zip"
            with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zipf:
                for root, _, files in os.walk(source_dir):
                    for fname in files:
                        full = os.path.join(root, fname)
                        arcname = os.path.relpath(full, source_dir)
                        zipf.write(full, arcname)
            return out_path
        elif fmt == "tar":
            out_path = output_base_path if output_base_path.endswith(".tar") else output_base_path + ".tar"
            with tarfile.open(out_path, "w") as tar:
                for root, _, files in os.walk(source_dir):
                    for fname in files:
                        full = os.path.join(root, fname)
                        arcname = os.path.relpath(full, source_dir)
                        tar.add(full, arcname=arcname)
            return out_path
        raise ValueError(f"Unsupported directory archive format: {fmt}")


engine = ArchiveEngine()
