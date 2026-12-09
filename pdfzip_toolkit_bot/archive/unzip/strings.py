# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - i18n registration (rule N7)                        │
# ├─────────────────────────────────────────────────────────────┤
# │  Design note: rather than hand-editing each of the 17 large,  │
# │  auto-generated core/langs/<code>.py dict literals (high risk │
# │  of corrupting a 500+ line file by hand), this module          │
# │  registers ONE new top-level "UNZIP" key straight into the    │
# │  SAME core.i18n.LANGUAGES dict that every language file        │
# │  already populates - for English, which is complete. Because  │
# │  core.i18n.get_text() already falls back to the "eng" table   │
# │  whenever a key is missing from another language's table,     │
# │  every other language automatically gets these strings in     │
# │  English until a native translation is added under             │
# │  LANGUAGES[<code>]["UNZIP"][<key>] - the key structure already │
# │  supports that for all 17 languages without any further code  │
# │  change (rule N7: "the i18n key structure must support all    │
# │  of them").                                                    │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from core.i18n import LANGUAGES

UNZIP_STRINGS = {
    # ---- entry points (N1) ----
    "ASK_ARCHIVE": (
        "\U0001F5C3 <b>Send me an archive to extract</b>\n\n"
        "<blockquote>Supported: ZIP, 7z, RAR/RAR5, TAR, TAR.GZ, TAR.BZ2, TAR.XZ, "
        "GZ, BZ2, XZ, ISO and more.\nYou can also forward/reply to an archive with "
        "/unzip, paste a direct download link, or send several archives in a "
        "row - they will be queued.</blockquote>\n\nUse /cancel to stop."
    ),
    "NOT_AN_ARCHIVE": "\u274C <b>That does not look like a supported archive.</b>\n\n<blockquote>Detected type: {}</blockquote>",
    "QUEUED": "\U0001F4E5 <b>Archive queued!</b> You already have an extraction running - <code>{}</code> will start automatically once it finishes.\n\n<blockquote>Queue position: {}</blockquote>",
    "UNZIP_BUTTON": "\U0001F5DC Unzip / Extract",
    "MULTIPART_DETECTED": (
        "\U0001F9E9 <b>Multi-part archive part detected!</b>\n\n"
        "<blockquote>\U0001F4C1 <code>{}</code>\n\U0001F522 Part #{}\n"
        "\U0001F4E6 Parts received so far: {}</blockquote>\n\n"
        "Send the remaining parts, then tap <b>Join &amp; Extract</b> below once all parts have arrived."
    ),
    "JOIN_BUTTON": "\u2795 Join & Extract",
    "JOINING": "\U0001F517 <b>Joining {} part(s)...</b>",
    "JOIN_FAILED": "\u274C <b>Could not join the parts:</b> {}",

    # ---- password handling (N3) ----
    "ASK_PASSWORD": (
        "\U0001F512 <b>This archive is password protected.</b>\n\n"
        "<blockquote>Attempt {}/{}</blockquote>\n\nSend the password as a text message, "
        "or choose an option below. Use /cancel to stop."
    ),
    "WRONG_PASSWORD": "\u274C <b>Wrong password!</b> ({}/{} attempts used)",
    "PASSWORD_MAX_ATTEMPTS": "\U0001F6AB <b>Too many wrong attempts.</b> Extraction cancelled for safety.",
    "TRY_COMMON": "\U0001F3B2 Try common passwords",
    "USE_SAVED": "\U0001F5C4 Use my saved passwords",
    "SAVE_THIS_PASSWORD": "\U0001F4BE Save this password",
    "NO_SAVED_PASSWORDS": "\u2139\uFE0F You have no saved passwords yet.",
    "COMMON_TRY_RESULT": "\U0001F3B2 <b>Tried {} common passwords...</b>",
    "PASSWORD_ACCEPTED": "\u2705 <b>Password accepted!</b>",
    "PASSWORD_SAVED": "\U0001F4BE <b>Password saved</b> to your encrypted vault (/unzip settings \u2192 saved passwords).",
    "SAVED_PASSWORDS_LIST": "\U0001F5C4 <b>Your saved passwords</b>\n\n<blockquote>{} saved. Tap a password's number to delete it, or clear them all.</blockquote>",
    "PASSWORD_DELETED": "\U0001F5D1 Deleted saved password #{}.",
    "PASSWORDS_CLEARED": "\U0001F5D1 All saved passwords cleared.",

    # ---- format question (N4) ----
    "ASK_FORMAT": (
        "\u2705 <b>Archive accepted!</b>\n\n"
        "<blockquote>\U0001F4C1 {}\n\U0001F4CA {}</blockquote>\n\n"
        "Do you want the files in <b>PHOTO format</b> or <b>DOCUMENT format</b>?"
    ),
    "FORMAT_PHOTO_BTN": "\U0001F5BC Photo Format",
    "FORMAT_DOCUMENT_BTN": "\U0001F4C4 Document Format",
    "FORMAT_REMEMBER_OFF": "\u2610 Remember my choice",
    "FORMAT_REMEMBER_ON": "\u2611 Remember my choice",
    "FORMAT_CANCEL_BTN": "\u274C Cancel",
    "FORMAT_CHANGE_BTN": "\U0001F504 Change format",
    "FORMAT_REMEMBERED": "\U0001F4CC Remembered! Change it any time from \u2699\uFE0F Settings \u2192 Default unzip format.",
    "FORMAT_SET_DEFAULT": "\u2705 Default unzip format set to <b>{}</b>.",

    # ---- extraction panel (N5) ----
    "PANEL_TITLE": "\U0001F5C2 <b>Extraction Panel</b>",
    "TREE_PREVIEW": (
        "<blockquote>\U0001F4C1 Folders: {}\n\U0001F4C4 Files: {}\n\U0001F4CA Total size: {}\n"
        "\U0001F4C9 Compression ratio: {}</blockquote>\n\n{}"
    ),
    "SELECT_ALL": "\u2611 Select All",
    "SELECT_NONE": "\u2610 Select None",
    "SELECT_INVERT": "\U0001F504 Invert",
    "FILTER_BY_TYPE": "\U0001F50E Filter by type",
    "FILTER_BY_NAME": "\U0001F522 Filter by name",
    "KEEP_STRUCTURE_ON": "\U0001F4C2 Keep folder structure: ON",
    "KEEP_STRUCTURE_OFF": "\U0001F4C2 Per-folder ZIP: ON",
    "REPACK_BTN": "\U0001F4E6 Send as new archive",
    "ALBUM_MODE_ON": "\U0001F5BC Album mode: ON",
    "ALBUM_MODE_OFF": "\U0001F5BC Album mode: OFF",
    "RENAME_BTN": "\u270F\uFE0F Rename options",
    "DUPLICATES_BTN": "\u267B Duplicates: {}",
    "NESTED_BTN": "\U0001F4E6 Extract inner archives: {}",
    "EXTRACT_BTN": "\U0001F680 Extract Now",
    "CANCEL_BTN": "\u274C Cancel",
    "DANGEROUS_WARNING": (
        "\u26A0\uFE0F <b>Warning: this archive contains potentially dangerous files</b>\n\n"
        "<blockquote>{}</blockquote>\n\nExtract them anyway?"
    ),
    "DANGEROUS_CONFIRM": "\u26A0\uFE0F I understand, continue",
    "CORRUPTED_ARCHIVE": (
        "\u26A0\uFE0F <b>This archive looks corrupted.</b>\n\n<blockquote>{}</blockquote>\n\n"
        "Extract what can be recovered anyway?"
    ),
    "EXTRACT_PARTIAL_BTN": "\U0001F9F9 Extract what is possible",

    # ---- progress / summary (N7) ----
    "EXTRACTING_STATUS": (
        "\U0001F4E6 <b>Extracting...</b>\n\n{}\n\n\U0001F4C4 {}/{} files\n\U0001F4C4 Current: <code>{}</code>"
    ),
    "UPLOADING_STATUS": (
        "\U0001F4E4 <b>Sending files...</b>\n\n{}\n\n\U0001F4C4 {}/{} sent"
    ),
    "PAUSE_BTN": "\u23F8 Pause",
    "RESUME_BTN": "\u25B6 Resume",
    "PAUSED_NOTICE": "\u23F8 <b>Paused.</b> Tap Resume to continue.",
    "CANCELLED_NOTICE": "\u274C <b>Extraction cancelled.</b> Workspace cleaned up.",
    "LIMIT_HIT": "\U0001F6D1 <b>Safety limit reached</b> ({}) - stopping here with what was already extracted.",
    "SUMMARY_CARD": (
        "\u2705 <b>Extraction complete!</b>\n\n"
        "<blockquote>\U0001F4C4 Total files: {}\n\U0001F5BC Photos: {}\n\U0001F4C4 Documents: {}\n"
        "\U0001F3A5 Videos: {}\n\U0001F3B5 Audio: {}\n\u23ED Skipped: {}\n\u274C Failed: {}\n"
        "\U0001F4CA Size: {}\n\u23F1 Time: {}\n\U0001F680 Speed: {}</blockquote>\n\n"
        "<blockquote>\u26A1 PDF & Zip Maker Toolkit Bot</blockquote>"
    ),
    "SHAREABLE_LINKS_BTN": "\U0001F517 Make shareable links",
    "DEEP_LINK_BTN": "\U0001F517 Create deep link",
    "LOG_CHANNEL_BTN": "\U0001F4E2 Send to log channel",
    "OPEN_PDF_TOOLS_BTN": "\U0001F4C4 Open in PDF Tools",
    "IMAGES_TO_PDF_BTN": "\U0001F5BC Images to PDF",

    # ---- tool missing (N2) ----
    "TOOL_MISSING": (
        "\u26A0\uFE0F <b>Cannot open this archive type yet.</b>\n\n"
        "<blockquote>{} requires: {}</blockquote>\n\n"
        "The admin needs to install this dependency on the server. No files were touched."
    ),
}


def _register() -> None:
    eng = LANGUAGES.setdefault("eng", {})
    eng["UNZIP"] = UNZIP_STRINGS


_register()


def uz(key: str, lang: str = "eng", *fmt_args, default: str = "") -> str:
    """Fetch one /unzip UI string, with automatic fallback eng -> default (rule N7)."""
    table = LANGUAGES.get(lang, {}).get("UNZIP") or LANGUAGES.get("eng", {}).get("UNZIP") or {}
    val = table.get(key, UNZIP_STRINGS.get(key, default))
    if fmt_args:
        try:
            return val.format(*fmt_args)
        except Exception:
            return val
    return val
