# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - advanced archive extractor (Phase 2, section N)   │
# ├─────────────────────────────────────────────────────────────┤
# │  Brand new feature (rule N9): this is the ONLY extraction     │
# │  implementation in the whole project. It lives under          │
# │  archive/ and reuses the shared archive engine (archive/      │
# │  engine.py), the shared downloader (downloader/fetcher.py),   │
# │  the shared progress/formatter helpers (sentinel/render.py,   │
# │  archive/receiver.py's progress-bar style), the shared        │
# │  workspace manager (sentinel/workspace.py), the unified        │
# │  database (ledger/safebox.py) and the i18n system (core/      │
# │  i18n.py). Do not create a second copy of any of this logic   │
# │  anywhere else in the project.                                │
# ├─────────────────────────────────────────────────────────────┤
# │  Sub-modules:                                                 │
# │   strings.py   - i18n registration + string getter            │
# │   detect.py    - magic-byte archive type detection,           │
# │                   multi-part archive detection                │
# │   safety.py    - zip-slip/symlink/zip-bomb/dangerous-ext       │
# │                   protection, limits from .env                │
# │   passwords.py - encrypted saved-password vault + common       │
# │                   password list                                │
# │   engine.py    - UnzipEngine: list / test / extract for        │
# │                   ZIP, 7z, RAR, TAR family, GZ/BZ2/XZ, and     │
# │                   a patool/libarchive fallback for others      │
# │   state.py     - per-user session state machine + queue        │
# │   delivery.py  - photo/document delivery, albums, thumbnails, │
# │                   parallel uploads, summary card               │
# │   handlers.py  - all /unzip Pyrogram command & callback        │
# │                   handlers (N1, N3, N4, N5, N7, N8)            │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from archive.unzip import handlers  # noqa: F401  (registers all Pyrogram handlers)
