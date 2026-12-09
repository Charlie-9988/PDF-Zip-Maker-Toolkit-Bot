# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - per-user session state machine (rule N1, N5, N7)  │
# ├─────────────────────────────────────────────────────────────┤
# │  In-memory per-user session + queue, following the SAME       │
# │  pattern already used throughout archive/ (create_flow.py's   │
# │  user_states, receiver.py's user_files) rather than inventing │
# │  a new persistence style.                                     │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Any


@dataclass
class UnzipSession:
    user_id: int
    chat_id: int

    # stage: idle | awaiting_archive | awaiting_password | awaiting_format |
    #        panel | awaiting_rename | awaiting_filter_name | awaiting_repack_format |
    #        extracting | confirm_danger | confirm_corrupt | done
    stage: str = "awaiting_archive"

    archive_path: Optional[str] = None
    archive_display_name: str = ""
    archive_kind: Optional[str] = None
    archive_size: int = 0
    workdir: Optional[str] = None

    password: Optional[str] = None
    password_attempts: int = 0
    max_password_attempts: int = 5

    output_format: Optional[str] = None       # "photo" | "document"
    remember_format: bool = False

    entries: List[Any] = field(default_factory=list)   # List[ArchiveEntry]
    selected: Set[str] = field(default_factory=set)     # entry names selected for extraction
    filter_type: Optional[str] = None
    filter_query: Optional[str] = None

    keep_structure: bool = True
    album_mode: bool = False
    sort_mode: str = "name"            # name | date | size | natural
    rename_mode: str = "keep"          # keep | prefix | suffix
    rename_value: str = ""
    dup_policy: str = "auto_rename"    # skip | overwrite | auto_rename
    skip_junk: bool = True
    skip_hidden: bool = False
    allow_dangerous: bool = False
    extract_inner: bool = False
    nest_depth: int = 0

    status_message: Optional[Any] = None
    paused: bool = False
    cancelled: bool = False

    queue: List[Dict[str, Any]] = field(default_factory=list)  # queued archives: {"path":..,"name":..}
    started_at: float = field(default_factory=time.time)

    stats: Dict[str, Any] = field(default_factory=dict)
    sent_names: Set[str] = field(default_factory=set)        # already-sent files, for best-effort resume
    last_sent_refs: List[Any] = field(default_factory=list)   # (file_id, name, size) tuples for "Create deep link"

    # multi-part staging: {base_key: {idx: path}}
    multipart_groups: Dict[str, Dict[int, str]] = field(default_factory=dict)


SESSIONS: Dict[int, UnzipSession] = {}


def get_session(user_id: int) -> Optional[UnzipSession]:
    return SESSIONS.get(user_id)


def get_or_create_session(user_id: int, chat_id: int) -> UnzipSession:
    s = SESSIONS.get(user_id)
    if s is None:
        s = UnzipSession(user_id=user_id, chat_id=chat_id)
        SESSIONS[user_id] = s
    return s


def reset_session(user_id: int) -> None:
    SESSIONS.pop(user_id, None)


def is_active(user_id: int) -> bool:
    s = SESSIONS.get(user_id)
    return s is not None and s.stage not in ("idle",)
