# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - password handling (rule N3)                        │
# ├─────────────────────────────────────────────────────────────┤
# │  - "Try common passwords" built-in list.                      │
# │  - Per-user encrypted saved-password vault, stored in the     │
# │    unified database (ledger/safebox.py), user-deletable at    │
# │    any time.                                                  │
# │  - Passwords are encrypted at rest with a key derived from    │
# │    the bot's own token (never written to disk on its own),    │
# │    and are NEVER logged - every call site in this module and  │
# │    in handlers.py passes raw passwords straight through       │
# │    without any logger.info/debug/print of their value.        │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import base64
import hashlib

from core.nexus import bot as bot_creds
from core.corestate import dataBASE
from tracer import logger

try:
    from cryptography.fernet import Fernet
    _CRYPTO_AVAILABLE = True
except ImportError:
    _CRYPTO_AVAILABLE = False
    logger.warning(
        "\u26A0\uFE0F 'cryptography' package not installed - /unzip saved passwords will use a "
        "reversible base64 obfuscation fallback instead of real Fernet encryption. "
        "Run: pip install cryptography"
    )

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

# Small, well-known "try common passwords" list (rule N3).
COMMON_PASSWORDS = [
    "123456", "password", "12345678", "qwerty", "abc123", "111111",
    "123123", "admin", "letmein", "welcome", "1234", "12345",
    "archive", "zip", "test", "0000", "unlock", "changeme", "",
]


def _derive_key() -> bytes:
    """Derive a stable Fernet key from the bot's own credentials. This stays
    in process memory only - it is never written to disk or logged by itself;
    only the resulting ciphertext is ever persisted (in the user's DB doc)."""
    seed = f"{bot_creds.API_TOKEN or 'pdfzip-toolkit-default-seed'}::unzip-pwd-vault::v1"
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_password(plain: str) -> str:
    if not _CRYPTO_AVAILABLE:
        return "b64:" + base64.urlsafe_b64encode(plain.encode("utf-8")).decode("ascii")
    f = Fernet(_derive_key())
    return "fnt:" + f.encrypt(plain.encode("utf-8")).decode("ascii")


def decrypt_password(token: str) -> str:
    try:
        if token.startswith("b64:"):
            return base64.urlsafe_b64decode(token[4:].encode("ascii")).decode("utf-8")
        if token.startswith("fnt:") and _CRYPTO_AVAILABLE:
            f = Fernet(_derive_key())
            return f.decrypt(token[4:].encode("ascii")).decode("utf-8")
    except Exception as e:
        logger.debug(f"Could not decrypt a saved /unzip password entry: {e}")
    return ""


async def save_password(user_id: int, plain_password: str) -> bool:
    """Persist one password to the user's encrypted vault (rule N3). Never logs the value."""
    if not dataBASE.MONGODB_URI or not plain_password:
        return False
    existing_tokens = await db.get_saved_passwords(user_id)
    existing_plain = {decrypt_password(t) for t in existing_tokens}
    if plain_password in existing_plain:
        return True
    if len(existing_tokens) >= 20:
        # keep the vault bounded - drop the oldest entry
        await db.delete_saved_password(user_id, 0)
    await db.add_saved_password(user_id, encrypt_password(plain_password))
    return True


async def list_passwords(user_id: int) -> list:
    """Decrypted passwords, for in-memory password-trial use ONLY. Never log or
    display these back to the user verbatim (except the user's own masked list)."""
    if not dataBASE.MONGODB_URI:
        return []
    tokens = await db.get_saved_passwords(user_id)
    return [p for p in (decrypt_password(t) for t in tokens) if p or p == ""]


async def delete_password(user_id: int, index: int) -> bool:
    if not dataBASE.MONGODB_URI:
        return False
    return await db.delete_saved_password(user_id, index)


async def clear_passwords(user_id: int) -> None:
    if dataBASE.MONGODB_URI:
        await db.clear_saved_passwords(user_id)
