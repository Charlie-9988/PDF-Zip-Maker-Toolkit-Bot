# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Unified config / credentials / media-assets singleton     │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT core/nexus.py (RoxyNexus) +               │
# │            ZIP BOT config.py (RoxyBotConfig) +                │
# │            ZIP BOT modules/roxybot_images.py (RoxyBotImages)  │
# │  Rule refs: C8 (config), C19 (media assets)                   │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# │  GitHub    : https://github.com/RoxyBasicNeedBot             │
# │  Telegram  : https://t.me/roxybasicneedbot1                  │
# └─────────────────────────────────────────────────────────────┘

import os
from typing import List


def _env_int(*names, default=0):
    """Return the first env var (by name, in priority order) that is set, as int."""
    for name in names:
        val = os.environ.get(name)
        if val and str(val).strip().lstrip("-").isdigit():
            return int(val)
    return default


def _env_str(*names, default=""):
    for name in names:
        val = os.environ.get(name)
        if val not in (None, ""):
            return val
    return default


def _env_bool(*names, default=False):
    for name in names:
        val = os.environ.get(name)
        if val is not None:
            return str(val).strip().lower() == "true"
    return default


def _env_int_list(*names):
    """Parse a space/comma separated list of ints from the first populated env var."""
    for name in names:
        raw = os.environ.get(name, "")
        if raw.strip():
            raw = raw.replace(",", " ")
            return list({int(x.strip()) for x in raw.split() if x.strip().lstrip("-").isdigit()})
    return []


class BotCredentials:
    """Unified Telegram API credentials. BOT_TOKEN / API_TOKEN are accepted as aliases (rule C8)."""

    def __init__(self):
        self.API_ID = _env_int("API_ID")
        self.API_HASH = _env_str("API_HASH")
        # BOT_TOKEN (new unified name) takes priority, API_TOKEN (PDF BOT legacy name) is the fallback
        self.API_TOKEN = _env_str("BOT_TOKEN", "API_TOKEN")


class AccessControl:
    """Admin / ban access control. ADMINS and ADMIN_IDS (ZIP BOT legacy) are merged into one list."""

    def __init__(self):
        admins = set(_env_int_list("ADMINS", "ADMIN_IDS"))
        owner = _env_str("OWNER_ID").strip()
        if owner.isdigit():
            admins.add(int(owner))
        self.ADMINS: List[int] = list(admins)

        self.ADMIN_ONLY: bool = _env_bool("ADMIN_ONLY", default=False)
        self.BANNED_USERS: List[int] = _env_int_list("BANNED_USERS")
        self.ADMIN_GROUPS: List[int] = _env_int_list("ADMIN_GROUPS")
        self.ADMIN_GROUP_ONLY: bool = _env_bool("ADMIN_GROUP_ONLY", default=False)
        self.BANNED_GROUP: List[int] = _env_int_list("BANNED_GROUP")
        self.ONLY_GROUP_ADMIN: bool = _env_bool("ONLY_GROUP_ADMIN", default=False)


class MediaAssets:
    """
    Unified media-assets class (rule C19). Combines PDF BOT's dynamic welcome-image
    scraper with ZIP BOT's env-var override pattern (ROXYBOT_* vars kept as fallbacks
    so old deployments of either bot keep working).
    """

    def __init__(self):
        self.PDF_THUMBNAIL: str = None
        self.THUMBNAIL_URL: str = _env_str("THUMBNAIL_URL", default="https://i.ibb.co/Q7HwWbLB/file-29499.jpg")
        self.BANNED_PIC: str = _env_str("ROXYBOT_BAN_STICKER", default="https://i.ibb.co/7th09cw3/file-29663.jpg")
        self.BIG_FILE: str = _env_str("BIG_FILE_PIC", default="https://i.ibb.co/6797w47D/file-29662.jpg")

        # ZIP BOT legacy image/sticker overrides, now unified under one class
        self.FORCESUB_PIC: str = _env_str("ROXYBOT_FORCESUB_IMAGE", default="https://i.ibb.co/XZthtr6f/file-29501.jpg")
        self.HELP_PIC: str = _env_str("ROXYBOT_HELP_IMAGE", default="https://i.ibb.co/ymVJ5THL/file-29678.jpg")
        self.STATS_PIC: str = _env_str("ROXYBOT_STATS_IMAGE", default="https://i.ibb.co/gZFnGrgB/file-29497.jpg")
        self.ARCHIVE_SUCCESS_STICKER: str = _env_str(
            "ROXYBOT_ZIP_SUCCESS_STICKER",
            default="CAACAgUAAxkBAAIFQWlHphxx_69VhcrwectJ18HShKzvAAL-EQACNA5QVFM_sWJ-N0KlHgQ",
        )
        self.BAN_STICKER: str = _env_str(
            "ROXYBOT_BAN_STICKER",
            default="CAACAgUAAxkBAAIFS2lH9u6q8c7Pwi4LRcmabgABUIqZDAAC3xEAAt7LUVQPJjIY8-rwtx4E",
        )

        # Welcome photo: ROXYBOT_WELCOME_IMAGE env override wins; otherwise the
        # repo-local asset (assets/welcome.jpg - our own artwork, no third-party
        # watermark); only then the original remote fallback URL.
        override = os.environ.get("ROXYBOT_WELCOME_IMAGE", "").strip()
        self.WELCOME_PIC = override or self._default_welcome_pic()

    @staticmethod
    def _default_welcome_pic() -> str:
        local = os.path.join(
            os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            ),
            "assets",
            "welcome.jpg",
        )
        return local if os.path.isfile(local) else "https://i.ibb.co/Fk0k6qnz/file-29661.jpg"


class BotSettings:
    """
    Unified runtime settings (rule C8). Every env var from both bots is documented once;
    legacy names (UPDATE_CHANNEL*, FORCE_SUB_CHANNELS, DATABASE_NAME, HOST, PORT, ...) are
    accepted as fallbacks so neither old deployment breaks.
    """

    def __init__(self):
        self.COFFEE: bool = _env_bool("COFFEE", default=True)
        self.SEND_RESTART: bool = _env_bool("SEND_RESTART", default=True)
        self.PROTECT_CONTENT: bool = _env_bool("PROTECT_CONTENT", default=False)

        # Force-subscribe: unify ZIP BOT's FORCE_SUB_CHANNELS (csv, up to 3) with PDF BOT's
        # UPDATE_CHANNEL / UPDATE_CHANNEL_2 (rule C5). FORCE_SUB_CHANNELS wins if present.
        self.FORCE_SUB_ENABLED: bool = _env_bool("FORCE_SUB_ENABLED", default=False)
        csv_channels = _env_int_list("FORCE_SUB_CHANNELS")[:3]
        legacy_channels = [c for c in (_env_int("UPDATE_CHANNEL"), _env_int("UPDATE_CHANNEL_2")) if c]
        self.UPDATE_CHANNEL = legacy_channels[0] if len(legacy_channels) > 0 else (csv_channels[0] if csv_channels else False)
        self.UPDATE_CHANNEL_2 = legacy_channels[1] if len(legacy_channels) > 1 else (csv_channels[1] if len(csv_channels) > 1 else False)
        self.FORCE_SUB_CHANNELS: list = csv_channels or [c for c in legacy_channels]
        if not self.FORCE_SUB_ENABLED and self.FORCE_SUB_CHANNELS:
            # ZIP BOT only honoured channels when FORCE_SUB_ENABLED=true; PDF BOT always honoured
            # UPDATE_CHANNEL*. Keep the more permissive PDF BOT behaviour but allow explicit disable.
            self.FORCE_SUB_ENABLED = True

        self.CONVERT_API: str = _env_str("CONVERT_API", default="False")
        self.MAX_FILE_SIZE: int = _env_int("MAX_FILE_SIZE", default=2000) or 2000
        self.DEFAULT_NAME: str = _env_str("DEFAULT_NAME", default="False")
        self.DEFAULT_CAPT: str = _env_str("DEFAULT_CAPTION", default="False")
        self.DEFAULT_LANG: str = _env_str("DEFAULT_LANG", default="eng").lower()
        self.MULTI_LANG_SUP: bool = _env_bool("MULTI_LANG_SUP", default=True)

        # ── Owner identity ────────────────────────────────────────────────
        # OWNER_USERNAME (@name, name, or a full https://t.me/... link) is
        # the single source of truth for everything user-facing that used
        # to hardcode the upstream author: support/report links, the
        # "Powered by" watermark, i18n error links, log-channel tags and
        # the web landing page. Neutral fallbacks apply until it is set.
        raw_owner = _env_str("OWNER_USERNAME").strip()
        if raw_owner.startswith(("http://", "https://")):
            _handle = raw_owner.rstrip("/").split("/")[-1].lstrip("@")
            self.OWNER_USERNAME = f"@{_handle}" if _handle else ""
            self.OWNER_CONTACT = raw_owner if _handle else ""
        elif raw_owner:
            _handle = raw_owner.lstrip("@")
            self.OWNER_USERNAME = f"@{_handle}"
            self.OWNER_CONTACT = f"https://t.me/{_handle}"
        else:
            self.OWNER_USERNAME = ""
            self.OWNER_CONTACT = ""

        owner_str = _env_str("OWNER_ID").strip()
        self.OWNER_ID: int = int(owner_str) if owner_str.isdigit() else 0

        # Identity fallback chain (the repository URL is NEVER shown by
        # default): OWNER_USERNAME's https://t.me/... link > empty.
        # Explicit SOURCE_CODE / REPORT_LINK / FEEDBACK_LINK / OWNED_CHANNEL
        # env vars always win. OWNER_ID is deliberately never rendered as a
        # link (tg://user?id=... deep links open nothing useful in buttons or
        # message text) - it powers the Contact-Admin message relay in
        # user/start.py instead. Works identically on Railway, Render or any
        # host - only env vars are read.
        _identity = self.OWNER_CONTACT
        self.SOURCE_CODE: str = _env_str("SOURCE_CODE", default=_identity)
        _default_contact = _identity
        self.REPORT: str = _env_str("REPORT_LINK", default=_default_contact)
        self.FEEDBACK: str = _env_str("FEEDBACK_LINK", default=_default_contact)
        self.OWNED_CHANNEL: str = _env_str("OWNED_CHANNEL", default=_default_contact)

        self.REFER_BETA: bool = _env_bool("REFER_BETA", default=False)
        self.STOP_BOT: bool = _env_bool("STOP_BOT", default=False)
        self.INLINE_SEARCH: bool = _env_bool("INLINE_SEARCH", default=True)

        # ZIP BOT legacy fields (database name, flask host, bridge, render self-ping)
        self.DATABASE_NAME: str = _env_str("DATABASE_NAME", default="pdfziptoolkitbot")
        self.HOST: str = _env_str("HOST", default="0.0.0.0")
        self.PORT: int = _env_int("PORT", default=8080) or 8080
        self.BRIDGE_TOKEN: str = _env_str("BRIDGE_TOKEN")
        self.RENDER_URL: str = _env_str("RENDER_URL")
        self.LOG_CHANNEL: int = _env_int("LOG_CHANNEL")
        self.LOG_FILE: str = _env_str("LOG_FILE", default="log.txt")

        # /unzip Phase-2 placeholders (rule N8) — not wired up until the /unzip feature is built
        self.MAX_EXTRACT_SIZE: int = _env_int("MAX_EXTRACT_SIZE", default=2147483648)  # 2GB placeholder default
        self.MAX_EXTRACT_FILES: int = _env_int("MAX_EXTRACT_FILES", default=5000)
        self.MAX_NEST_DEPTH: int = _env_int("MAX_NEST_DEPTH", default=5)
        self.UNZIP_PARALLEL_UPLOADS: int = _env_int("UNZIP_PARALLEL_UPLOADS", default=3)


class RoxyNexus:
    """Singleton aggregator, kept from PDF BOT's design (rule C8)."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.creds = BotCredentials()
            cls._instance.access = AccessControl()
            cls._instance.media = MediaAssets()
            cls._instance.runtime = BotSettings()
        return cls._instance


nexus = RoxyNexus()
bot = nexus.creds
dm = nexus.access
group = nexus.access
images = nexus.media
settings = nexus.runtime
