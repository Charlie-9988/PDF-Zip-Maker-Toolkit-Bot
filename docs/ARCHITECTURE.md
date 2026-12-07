<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:8b5cf6,100:ec4899&height=120&section=header&text=Architecture&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Architecture header" />

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# 🏗️ PDF & Zip Maker Toolkit Bot — Technical Architecture & Internals

<div align="center">
<h3>Under the Hood: Concurrency Model, Multi-Engine Pipeline, Archive Engine & B2B Relays</h3>
</div>

Adapted from the original PDF BOT `docs/ARCHITECTURE.md`, extended with the merged archive/unzip
subsystem.

## High-level system architecture

See the animated diagram in [`../assets/architecture.svg`](../assets/architecture.svg) and the
ASCII version in [README.md → Architecture](../README.md#architecture).

```
                 ┌─────────────────────────────────┐
                 │        Telegram Cloud MTProto    │
                 └─────────────────────────────────┘
                                 │
                 ┌─────────────────────────────────┐
                 │   Kurigram Asynchronous Client   │
                 │   (20 Workers / 20 Transports)   │
                 └─────────────────────────────────┘
                                 │
          ┌──────────────────────┴──────────────────────┐
          ▼                                              ▼
┌───────────────────────┐                     ┌───────────────────────┐
│ sentinel/pipeline.py   │                     │ aiogram 3 B2B Bridge  │
│ (ban → fsub → stop-bot)│                     │ (cross-bot webhook)   │
└───────────────────────┘                     └───────────────────────┘
          │                                              │
   ┌──────┴───────────────────┬───────────────┐          │
   ▼                          ▼               ▼          ▼
┌─────────────┐    ┌─────────────────┐  ┌───────────┐  ┌──────────────┐
│ pdftools/   │    │ archive/        │  │ downloader│  │ pulse/        │
│ (43 ops,    │    │ (+ unzip/)      │  │ (cloud +  │  │ (Flask health │
│ AIO, OCR)   │    │                 │  │ LibGen)   │  │ server)       │
└─────────────┘    └─────────────────┘  └───────────┘  └──────────────┘
          │                          │
          ▼                          ▼
┌─────────────────────────────────────────────┐
│       MongoDB Safebox (Motor, async)         │
└─────────────────────────────────────────────┘
```

## Concurrency & worker management

- **Client driver:** Kurigram (Pyrogram fork) with `TgCrypto` for C-accelerated MTProto crypto.
- **Worker pool:** `workers=20`, `max_concurrent_transmissions=20`.
- **File workspaces:** each chat gets an isolated workspace, auto-cleaned on completion, error, or
  `/cancel` (`sentinel/workspace.py` — shared by the PDF pipeline, the archive creator, and `/unzip`).
- **Memory safeguards:** `psutil`-based RAM guard (`sentinel/ramguard.py`) runs before any large
  file operation, including `/unzip` extraction.

## The archive engine (new in this merge)

`archive/engine.py` is the ONE shared archive engine (rule C12): it creates ZIP/TAR/TAR.GZ/7z
archives (used by `/create`) and also bundles PDFs into ZIP/TAR for the `pdf_archive.py`
"Archive export" operation and the `/unzip` "send as new archive" repack action — one code path,
three call sites, zero duplication.

## The `/unzip` extraction engine (new in this merge)

`archive/unzip/engine.py`'s `UnzipEngine` is the ONE extraction implementation in the project
(rule N9). It detects archive type by magic bytes (`archive/unzip/detect.py`), enforces zip-slip
and zip-bomb limits (`archive/unzip/safety.py`), and reuses the shared downloader, progress style,
workspace manager, database and i18n modules — see [`MERGE_REPORT.md`](../MERGE_REPORT.md) section
8 for the full Phase 2 build report.

## Dual-engine B2B bridge protocol

1. **Primary MTProto client** — handles interactive chats, inline queries, and document transfers.
2. **Secondary aiogram 3 microservice** (`bridge/nexus_aiogram.py`) — a B2B relay bridge; partner
   bots forward documents via webhook (`POST /webhook/bridge/<token>`).

## Database layer (MongoDB Safebox)

```json
{
  "id": 123456789,
  "lang": "eng",
  "thumb": "AgACAgIAAxkBAAI...",
  "capt": "Custom caption text with {filename}",
  "fname": true,
  "api": "convertapi_key_optional",
  "beta": false,
  "banned": false,
  "zip_count": 12,
  "extractions": 4,
  "files_extracted": 58,
  "bytes_extracted": 193482112,
  "unzip_fmt": "photo",
  "unzip_pwds": ["<fernet-encrypted>", "..."]
}
```

## Unified keep-alive (Pulse WebKeeper)

One Flask microservice binds `0.0.0.0:${PORT:-8080}` and exposes `/`, `/health`, and `/ping` for
uptime monitors (UptimeRobot, BetterStack), plus a self-ping loop if `RENDER_URL` is set.

<div align="center">

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](../README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>
