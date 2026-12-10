<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:8b5cf6,100:ec4899&height=200&section=header&text=PDF%20%26%20Zip%20Maker%20Toolkit%20Bot&fontSize=40&fontColor=ffffff&animation=twinkling&fontAlignY=38&desc=Archive%20%E2%80%A2%20Extract%20%E2%80%A2%20Convert%20%E2%80%A2%20OCR%20%E2%80%A2%20Secure&descAlignY=58&descSize=18" width="100%" alt="PDF & Zip Maker Toolkit Bot animated header" />

<!-- Self-hosted animated banner (hand-written SVG, SMIL/CSS only, no JS) -->
<img src="assets/banner.svg" width="100%" alt="PDF & Zip Maker Toolkit Bot animated banner: floating PDF, ZIP and gear icons over a shifting cyan-violet-pink gradient" />

<!-- Typing animation: external service with a self-hosted SVG fallback -->
<a href="#overview">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=20&pause=1000&color=22D3EE&center=true&vCenter=true&width=600&lines=Create+ZIP%2C+TAR+and+7z+Archives;Unzip+Anything+-+Photo+or+Document+Format;44%2B+Powerful+PDF+Tools;OCR%2C+Convert%2C+Compress%2C+Watermark+and+More;Fast%2C+Secure%2C+Multi-Language" alt="Typing SVG" />
</a>

<!--
  If the readme-typing-svg.demolab.com service above is ever unreachable
  (external services can go down), the exact same cycling taglines are
  also available as a fully self-hosted, dependency-free SVG fallback:
  assets/typing.svg (uses CSS @keyframes only, no external calls).
  Uncomment the line below to use the fallback instead of the service:
  <img src="assets/typing.svg" width="640" height="50" alt="Typing effect tagline fallback (self-hosted)" />
-->

<br/>

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Kurigram](https://img.shields.io/badge/Kurigram-2.2+-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://github.com/KurimuzonAkuma/pyrogram)
[![MongoDB](https://img.shields.io/badge/MongoDB-Motor%20Async-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![PyMuPDF](https://img.shields.io/badge/PyMuPDF-fitz-FF6F00?style=for-the-badge)](https://pymupdf.readthedocs.io/)
[![Tesseract](https://img.shields.io/badge/Tesseract-OCR%205-4285F4?style=for-the-badge)](https://github.com/tesseract-ocr/tesseract)
[![Ghostscript](https://img.shields.io/badge/Ghostscript-10-D4AA00?style=for-the-badge)](https://www.ghostscript.com/)
[![LibreOffice](https://img.shields.io/badge/LibreOffice-Headless-18A303?style=for-the-badge&logo=libreoffice&logoColor=white)](https://www.libreoffice.org/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge)](LICENSE)
[![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/PDF_Zip_Maker_Toolkit_Bot)

<br/>

<a href="https://t.me/PDF_Zip_Maker_Toolkit_Bot"><img src="https://img.shields.io/badge/%F0%9F%A4%96_Try_the_Bot-0ea5e9?style=for-the-badge" alt="Try the Bot" /></a>
<a href="https://t.me/YOUR_CHANNEL"><img src="https://img.shields.io/badge/%F0%9F%93%A2_Updates_Channel-8b5cf6?style=for-the-badge" alt="Updates Channel" /></a>
<a href="https://t.me/YOUR_SUPPORT_USERNAME"><img src="https://img.shields.io/badge/%F0%9F%92%AC_Support-ec4899?style=for-the-badge" alt="Support" /></a>
<a href="#deployment"><img src="https://img.shields.io/badge/%F0%9F%9A%80_Deploy-10b981?style=for-the-badge" alt="Deploy" /></a>

<br/><br/>

**↳ Jump to:** [Overview](#overview) · [Features](#feature-highlights) · [Unzip](#b-advanced-unzip-extractor-unzip) · [Commands](#commands) · [Deploy](#deployment) · [Config](#configuration) · [Architecture](#architecture) · [FAQ](#faq-troubleshooting) · [Credits](#license-credits)

</div>

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />
<!-- fallback if the SVG fails to render: ────────────────────────────────── -->

> [!NOTE]
> This README documents the **merged, final** build of **PDF & Zip Maker Toolkit Bot** — produced by combining every feature of **ZIP BOT** (`Zip-Maker-Bot-Zip-Creater-Bot`) and **PDF BOT** (`PDF-TOOL-BOT`) into one project, plus the brand-new `/unzip` advanced archive extractor. See [`MERGE_REPORT.md`](MERGE_REPORT.md) for the full feature-by-feature merge audit.


## 📑 Table of Contents

- [📖 Overview](#overview)
- [✨ Feature Highlights](#feature-highlights)
  - [🗄️ a. Archive Creator](#a-archive-creator)
  - [📂 b. Advanced Unzip / Extractor (`/unzip`)](#b-advanced-unzip-extractor-unzip)
  - [☁️ c. Smart Downloader](#c-smart-downloader)
  - [🗂️ d. File Queue and Folder Mode](#d-file-queue-and-folder-mode)
  - [🖼️ e. Thumbnails, Captions and Rename](#e-thumbnails-captions-and-rename)
  - [🔗 f. Share Links](#f-share-links)
  - [📄 g. PDF Surgery](#g-pdf-surgery)
  - [🎨 h. Visual Studio](#h-visual-studio)
  - [🔄 i. Converters and N-Up](#i-converters-and-n-up)
  - [🔍 j. OCR, Research and Inline Search](#j-ocr-research-and-inline-search)
  - [🔐 k. Security and Privacy](#k-security-and-privacy)
  - [⚙️ l. AIO Pipeline and Batch Flow](#l-aio-pipeline-and-batch-flow)
  - [🌐 m. Languages and Settings Panel](#m-languages-and-settings-panel)
  - [👥 n. Groups](#n-groups)
  - [🛡️ o. Admin and Protection Layer](#o-admin-and-protection-layer)
  - [☕ p. Support](#p-support)
  - [🏗️ q. Platform](#q-platform)
- [🔀 How It Works](#how-it-works)
- [⌨️ Commands](#commands)
- [🖥️ Preview](#preview)
- [🚀 Deployment](#deployment)
- [🔧 Configuration](#configuration)
- [💻 Local Installation](#local-installation)
- [🏛️ Architecture](#architecture)
- [🧪 Tech Stack](#tech-stack)
- [❓ FAQ & Troubleshooting](#faq-troubleshooting)
- [🤝 Contributing and Support](#contributing-and-support)
- [📜 License & Credits](#license-credits)

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 📖 Overview

**PDF & Zip Maker Toolkit Bot** is a single, unified Telegram bot that merges two previously
separate projects — a ZIP/TAR/7z **archive-creation bot** and a 44-operation **PDF toolkit bot** —
and adds a brand-new, production-grade **advanced archive extractor** (`/unzip`) on top. One bot,
one database, one command vault: archive your files, extract anything back out, and perform
surgery on your PDFs, without ever switching apps.

**Who it's for:** students and researchers who need OCR + LibGen in one place, teams who need to
password-protect and share files quickly, anyone who regularly converts, compresses, watermarks or
signs PDFs, and anyone who just wants a reliable way to zip/unzip files directly inside Telegram.

**Key highlights:**

- 🗄️ **Create** ZIP, TAR, TAR.GZ and 7z archives with AES-256 / AES-128 / ZipCrypto password protection.
- 📂 **Extract anything** with `/unzip` — 11 archive-type families, automatic password detection, a
  full file-tree preview, per-file selection, and the signature **Photo Format vs Document Format**
  choice asked immediately after the archive is received.
- 📄 **43 dedicated PDF-operation modules** covering 44+ distinct PDF operations: merge, split,
  compress, watermark, stamp, OCR, encrypt, convert to Word/Excel/PowerPoint/Images, and far more.
- ☁️ **One smart downloader** for Pixeldrain, GoFile, MediaFire, GitHub, Dropbox, OneDrive, MEGA,
  Google Drive and any direct link — results route straight into the PDF tools or the archive queue.
- 🌐 **17-language interface** with per-user settings (language, thumbnail, filename, caption,
  personal ConvertAPI key).
- 🛡️ **One unified security layer**: ban system, force-subscribe, flood/RAM guards, admin dashboard,
  and zip-slip / zip-bomb protected extraction.

<div align="center">

| 📊 Metric | 🔢 Count | Source |
|---|---|---|
| Python source files | **167** | counted directly in `pdfzip_toolkit_bot/` at merge time |
| Dedicated PDF-operation modules | **43** (44+ distinct operations) | `pdftools/reactor/ops/*.py` |
| Archive formats you can **create** | **4** — ZIP, TAR, TAR.GZ, 7z | `archive/engine.py` |
| Archive type families `/unzip` can **extract** | **11** — ZIP, 7z, RAR/RAR5, TAR, TAR.GZ, TAR.BZ2, TAR.XZ, GZ, BZ2, XZ, ISO | `archive/unzip/detect.py` |
| Interface languages | **17** | `core/langs/*.py` |
| Distinct commands | **31** (39 command keywords incl. aliases) | `sentinel/cmdvault.py` / `cmdlist.py` |
| Documented environment variables | **37** | `.env.example` |
| Hand-written SVG assets shipped | **54** (icons) + 8 (banner/divider/typing/footer/workflow/architecture) | `assets/` |

</div>

> [!TIP]
> Every number above is counted directly from the shipped code, not estimated — see
> [`README validation`](#faq-troubleshooting) and the `validate_readme.py` script referenced in
> `MERGE_REPORT.md` for how these were verified.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## ✨ Feature Highlights

<div align="center">
<table>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/archive.svg" width="30" height="30" alt="a. Archive Creator icon" /><br/>
<b>a. Archive Creator</b><br/>
<sub>ZIP, TAR, TAR.GZ & 7z archives with AES-256/128/ZipCrypto passwords.</sub><br/>
<a href="#a-archive-creator">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/unzip.svg" width="30" height="30" alt="b. Advanced Unzip icon" /><br/>
<b>b. Advanced Unzip</b><br/>
<sub>Extract anything — password detection, preview tree, Photo/Document choice.</sub><br/>
<a href="#b-advanced-unzip-extractor-unzip">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/downloader.svg" width="30" height="30" alt="c. Smart Downloader icon" /><br/>
<b>c. Smart Downloader</b><br/>
<sub>Pixeldrain, GoFile, MediaFire, Drive, MEGA, Dropbox, OneDrive, direct links.</sub><br/>
<a href="#c-smart-downloader">→ details</a>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/folder.svg" width="30" height="30" alt="d. Queue & Folders icon" /><br/>
<b>d. Queue & Folders</b><br/>
<sub>File queue management plus caption-based folder structure mode.</sub><br/>
<a href="#d-file-queue-and-folder-mode">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/thumbnail.svg" width="30" height="30" alt="e. Thumbnails & Rename icon" /><br/>
<b>e. Thumbnails & Rename</b><br/>
<sub>Custom thumbnails, captions, default filenames and rename.</sub><br/>
<a href="#e-thumbnails-captions-and-rename">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/share.svg" width="30" height="30" alt="f. Share Links icon" /><br/>
<b>f. Share Links</b><br/>
<sub>Expiring share links (1h-7d) with auto-cleanup and a /mylinks list.</sub><br/>
<a href="#f-share-links">→ details</a>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/pdf.svg" width="30" height="30" alt="g. PDF Surgery icon" /><br/>
<b>g. PDF Surgery</b><br/>
<sub>Merge, split, extract, delete, rotate, zoom, flatten, bookmarks and more.</sub><br/>
<a href="#g-pdf-surgery">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/visual-studio.svg" width="30" height="30" alt="h. Visual Studio icon" /><br/>
<b>h. Visual Studio</b><br/>
<sub>Compress, watermark, stamps, header/footer, grayscale, invert, sketch.</sub><br/>
<a href="#h-visual-studio">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/convert.svg" width="30" height="30" alt="i. Converters & N-Up icon" /><br/>
<b>i. Converters & N-Up</b><br/>
<sub>PDF ↔ Word/Excel/PowerPoint/Images/Text, N-Up layouts.</sub><br/>
<a href="#i-converters-and-n-up">→ details</a>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/ocr.svg" width="30" height="30" alt="j. OCR & Research icon" /><br/>
<b>j. OCR & Research</b><br/>
<sub>Tesseract OCR, LibGen search, Internet Archive inline search.</sub><br/>
<a href="#j-ocr-research-and-inline-search">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/security.svg" width="30" height="30" alt="k. Security & Privacy icon" /><br/>
<b>k. Security & Privacy</b><br/>
<sub>Encrypt, decrypt, redact, sign, QR stamp, deep links.</sub><br/>
<a href="#k-security-and-privacy">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/pipeline.svg" width="30" height="30" alt="l. AIO Pipeline icon" /><br/>
<b>l. AIO Pipeline</b><br/>
<sub>Chain multiple PDF operations in one batch session.</sub><br/>
<a href="#l-aio-pipeline-and-batch-flow">→ details</a>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/language.svg" width="30" height="30" alt="m. Languages & Settings icon" /><br/>
<b>m. Languages & Settings</b><br/>
<sub>17 languages plus a full per-user settings panel.</sub><br/>
<a href="#m-languages-and-settings-panel">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/groups.svg" width="30" height="30" alt="n. Groups icon" /><br/>
<b>n. Groups</b><br/>
<sub>Group document analyser and a custom group welcome handler.</sub><br/>
<a href="#n-groups">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/admin.svg" width="30" height="30" alt="o. Admin & Protection icon" /><br/>
<b>o. Admin & Protection</b><br/>
<sub>Dashboard, broadcast, ban, force-sub, RAM guard, flood control.</sub><br/>
<a href="#o-admin-and-protection-layer">→ details</a>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="assets/icons/donate.svg" width="30" height="30" alt="p. Support icon" /><br/>
<b>p. Support</b><br/>
<sub>Telegram Stars donation, beta mode, credits, Contact-Admin relay.</sub><br/>
<a href="#p-support">→ details</a>
</td>
<td width="33%" valign="top">
<img src="assets/icons/bridge.svg" width="30" height="30" alt="q. Platform icon" /><br/>
<b>q. Platform</b><br/>
<sub>B2B bridge, unified keep-alive server, MongoDB, Docker.</sub><br/>
<a href="#q-platform">→ details</a>
</td>
<td width="33%"></td>
</tr>
</table>
</div>

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🗄️ a. Archive Creator

<img src="assets/icons/archive.svg" width="26" height="26" alt="" align="left" />  
Turn any files you send the bot into a password-protected archive. Covers every ZIP BOT archive feature (A1-A2, A4, A21).


| Feature | What it does | Command / Button |
|---|---|---|
| Multi-format archive engine | Build ZIP, TAR, TAR.GZ or 7z archives from any files you send (documents, photos, videos, audio, voice notes). | `/create` |
| Guided create flow | Choose format → archive name → password yes/no → encryption type → password → final archive. | `/create` buttons |
| ZIP encryption choices | AES-256, AES-128 or ZipCrypto, via `pyzipper`; minimum password length enforced (4 chars). | inline buttons |
| 7z password support | 7z archives support real password protection via `py7zr`. | inline buttons |
| TAR / TAR.GZ | Plain TAR or gzip-compressed TAR, no password (by design — TAR has no native encryption). | inline buttons |
| Retro checkbox progress bar | ☑️/☐ style bar with percentage, speed and ETA for every download and upload. | automatic |
| Multi-user concurrency | Every user's archive-creation state is isolated — many people can build archives at once. | automatic |

<img src="assets/divider-zip.svg" width="100%" height="8" alt="animated gradient divider" />

## 📂 b. Advanced Unzip / Extractor (`/unzip`)

<img src="assets/icons/unzip.svg" width="26" height="26" alt="" align="left" />  `/unzip` is the brand-new feature that did not exist in either source bot (section N of the build spec) — a full, production-grade archive extractor with 11 supported archive-type families, automatic password handling, a file-tree preview, per-file selection, safety limits, and the signature **Photo Format vs Document Format** question.

### The animated flow

<img src="assets/workflow.svg" width="100%" alt="Animated workflow: general tool flow, and the /unzip send archive, password, format question, extraction panel, receive files flow" />

### The critical question — asked immediately after `/unzip`

As soon as the archive (and password, if any) is accepted, the bot **immediately** asks:

> **"Do you want the files in PHOTO format or DOCUMENT format?"**
> `[ 🖼 Photo Format ]`  `[ 📄 Document Format ]`  `[ ❌ Cancel ]`
> `[ ☐ Remember my choice ]`

| Format | Behaviour |
|---|---|
| 🖼 **Photo Format** | Images (jpg/jpeg/png/webp/gif/bmp/heic/tiff) sent as Telegram photos; videos as videos; audio as audio; voice as voice; animations as animations. Files that *can't* be a photo (pdf, docx, apk, txt, ...) are always sent as documents — the mixed-content rule. |
| 📄 **Document Format** | Every file sent as a Telegram document, original filename, original quality, no recompression. |

"Remember my choice" saves the pick as your default `/unzip` format (readable/settable from the
settings panel too); a "Change format" option stays available afterwards.

### Supported archive types (ONE shared engine, magic-byte detection)

| Family | Engine | Password support |
|---|---|---|
| ZIP | `pyzipper` (AES-256/128/ZipCrypto) → stdlib `zipfile` fallback | ✅ |
| 7z | `py7zr` | ✅ (incl. encrypted headers) |
| RAR / RAR5 | `rarfile` (+ `unrar`/`p7zip` binary) | ✅ |
| TAR / TAR.GZ / TAR.BZ2 / TAR.XZ | stdlib `tarfile` | — |
| GZ / BZ2 / XZ | stdlib `gzip`/`bz2`/`lzma` | — |
| ISO + other | `patool` / `libarchive-c` fallback | — |

Detection is by **file signature (magic bytes)**, not just extension, with a clear message instead
of a crash if a required tool is missing.

### The extraction panel (shown after the format is chosen)

| Option | What it does |
|---|---|
| File-tree preview | Folder/file counts, total size, compression ratio, icon-tagged file list — before you extract anything. |
| Select files | Paged list with checkboxes, Select All / None / Invert, filter by type (images/videos/audio/documents/PDFs/APKs/other) or by name/extension. |
| Keep folder structure | Folder-heading messages per folder, or repack each folder as its own archive. |
| Send as new archive | Re-packs extracted/selected files with the same shared archive engine (ZIP/TAR/7z). |
| Album mode | Groups photos into Telegram albums (10 per album); sort by name, size or natural order. |
| Rename | Keep original names, or add a prefix/suffix. |
| Thumbnails | Applies your custom thumbnail (same one used by the archive creator) to documents/videos. |
| Auto video thumbnails/durations | Best-effort via `ffmpeg`, skipped gracefully if unavailable. |
| Nested archives | Detects a zip-inside-a-zip and offers to extract inner archives too, with a depth limit. |
| Duplicate handling | Skip, overwrite, or auto-rename. |
| Junk/hidden filtering | `Thumbs.db`, `.DS_Store`, `__MACOSX` and hidden files filtered automatically. |
| Follow-up actions | "Open in PDF Tools" / "Images to PDF" on extracted files, "Make shareable links" (reuses `/share`), "Create deep link", "Send to log channel" (admin). |

### Passwords and safety

- Auto-detects whether an archive is encrypted, asks for the password, verifies it, allows up to
  **5 retries** and `/cancel` at any point.
- "Try common passwords" and "Use my saved password list" (your own encrypted list, manageable
  with `/unzippwds`, deletable at any time) — never logged, never kept after the job finishes.
- **Zip-slip / path-traversal protection**: every entry's resolved path is checked before writing.
- **Zip-bomb protection**: configurable `MAX_EXTRACT_SIZE`, `MAX_EXTRACT_FILES`, `MAX_NEST_DEPTH`.
- Dangerous extensions (`.exe .bat .scr .apk ...`) trigger an explicit confirmation button.
- RAM guard, per-chat workspace manager and disk-space checks run before every extraction, and the
  workspace is always cleaned up — on success, on error, and on `/cancel`.
- Corrupted-archive integrity test with an "extract what is possible" partial-recovery option.

### Progress, speed and the final summary

Retro checkbox progress bar for download, extraction and upload; a live status message with
Pause/Resume/Cancel; parallel uploads (`UNZIP_PARALLEL_UPLOADS`) with automatic FloodWait retry; and
a final summary card — files by type, skipped, failed, total size, time taken, average speed.

### Example chat transcript (honest text mock-up, not a real screenshot)

```
You:  [sends secret_photos.zip]
Bot:  🔍 Archive detected: secret_photos.zip (18.4 MB, encrypted)
      🔑 This archive is password protected. Send the password, or /cancel.

You:  mypassword123
Bot:  ✅ Password accepted.

      Do you want the files in PHOTO format or DOCUMENT format?
      [ 🖼 Photo Format ]  [ 📄 Document Format ]  [ ❌ Cancel ]
      [ ☐ Remember my choice ]

You:  [taps Photo Format]
Bot:  📦 secret_photos.zip
      📁 2 folders · 🖼 14 files · 💾 18.4 MB · ratio 62%

      [ 📋 Preview Tree ]  [ ✅ Select Files ]  [ 📤 Extract All ]
      [ 🗂 Keep Structure: ON ]  [ 🔁 Duplicates: rename ]  [ ❌ Cancel ]

You:  [taps Extract All]
Bot:  ⬇️ Extracting... ☑☑☑☐☐☐☐☐☐☐  32%  •  4.1 MB/s  •  ETA 00:08
      [ ⏸ Pause ]  [ ⏹ Cancel ]

Bot:  ✅ Extraction complete!
      🖼 12 photos · 🎞 2 videos · 0 failed · 18.4 MB in 11s (1.7 MB/s)
      [ 🔗 Make Shareable Links ]  [ 🔁 Extract Another ]
```

<img src="assets/divider-zip.svg" width="100%" height="8" alt="animated gradient divider" />

## ☁️ c. Smart Downloader

<img src="assets/icons/downloader.svg" width="26" height="26" alt="" align="left" />  
ONE unified downloader (rule C13) covering every host from both source bots plus PDF-specific link ingestion.


| Feature | What it does | Command / Button |
|---|---|---|
| Cloud hosts | Pixeldrain, GoFile, MediaFire, GitHub releases, Dropbox, OneDrive (1drv.ms), MEGA, Google Drive. | paste any link |
| Direct links | zip/rar/7z/tar/gz/mp4/mkv/avi/mp3/wav/pdf/doc(x)/xls(x)/jpg/png/gif/apk/exe and more. | paste any link |
| Smart filename detection | Uses the `Content-Disposition` header and browser-style headers; 1-hour timeout for large files. | automatic |
| Web URL → PDF ingest | Detects URLs in text, including Google Drive links, and converts web pages to PDF. | paste a URL |
| Result routing | PDFs route to the PDF tools keyboard; archives offer an Unzip/Extract button; everything else offers Add to Archive Queue. | inline buttons |

<img src="assets/divider-zip.svg" width="100%" height="8" alt="animated gradient divider" />

## 🗂️ d. File Queue and Folder Mode

<img src="assets/icons/folder.svg" width="26" height="26" alt="" align="left" />  
Manage everything you've sent before building an archive, and optionally organise it into folders.


| Feature | What it does | Command / Button |
|---|---|---|
| File queue | View the queue, remove the last file, clear all with a confirmation dialog, refresh, or jump straight to Create. | `/files` |
| Per-file cancel | Cancel an individual file's upload from the queue list. | inline button |
| Pinned summary message | A pinned message auto-updates as you add files, so you always know what's queued. | automatic |
| Folder-structure mode | Toggle, view, clear, or get help; folder paths are read from captions like `/Folder/Sub/file`, `Folder/Sub/file`, `[Folder] file`, `{Folder} file`. | `/folder` |
| Folder priority | Caption folder > current folder set by `/folder` > root. | automatic |

<img src="assets/divider-zip.svg" width="100%" height="8" alt="animated gradient divider" />

## 🖼️ e. Thumbnails, Captions and Rename

<img src="assets/icons/thumbnail.svg" width="26" height="26" alt="" align="left" />  
ONE thumbnail system (rule C6), reachable from both dedicated commands and the settings panel.


| Feature | What it does | Command / Button |
|---|---|---|
| Custom thumbnail | Add (reply to a photo), delete or view your custom thumbnail; falls back to a default thumbnail if unset. | `/addthumb` `/delthumb` `/viewthumb` |
| Default filename & caption | Set a default filename and a caption template supporting the `{filename}` token. | settings panel |
| Powered-by caption footer | Outputs get a configurable "Powered by" caption footer. | automatic |
| Rename | One rename feature covers both PDF renaming and the archive-naming step in `/create`. | `/rename` |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔗 f. Share Links

<img src="assets/icons/share.svg" width="26" height="26" alt="" align="left" />  
Create expiring, shareable download links for any file you send the bot.


| Feature | What it does | Command / Button |
|---|---|---|
| Create a share link | Reply to a file and choose an expiry: 1h, 6h, 12h, 24h, 48h or 7 days. | `/share` |
| List active links | See every link you still have active, with a delete button on each. | `/mylinks` |
| Download via link | Anyone with the link (and bot deep-link) can download the file until it expires. | deep link |
| Automatic cleanup | Expired links are cleaned up automatically. | automatic |
| Reused by `/unzip` | The "Make shareable links" result action on extracted files reuses this exact system. | inline button |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 📄 g. PDF Surgery

<img src="assets/icons/pdf.svg" width="26" height="26" alt="" align="left" />  
The structural editing core — send any PDF and the bot's main action keyboard appears automatically, no command needed.


| Feature | What it does | Command / Button |
|---|---|---|
| Merge | Sequentially merge two or more PDFs into one file. | inline button |
| Split | Single page, continuous ranges, or comma-separated arbitrary pages. | inline button |
| Extract pages | Pull out selected pages into a standalone PDF. | inline button |
| Combine | Concatenate distinct uploaded documents into an indexed portfolio. | inline button |
| Delete page(s) | Remove specific pages or ranges without leaving gaps. | inline button |
| Rotate | 90° / 180° / 270° / 360°, all pages or selected pages. | inline button |
| Zoom & margins | Rescale inner content margins from 50% to 150%. | inline button |
| Cover preview | Contact-sheet grid thumbnail preview of every page. | inline button |
| Metadata inspector | View, wipe, or set custom Author/Producer/Date metadata tags. | inline button |
| Flatten forms | Bake fillable form fields into fixed vector drawings. | inline button |
| Page numbers | Page X / X of Y / Roman numerals, 4 position choices. | inline button |
| Bookmarks / TOC export | Extract, edit, or build hierarchical Table of Contents bookmarks. | inline button |
| Strip hyperlinks | Remove active URLs and tracking links from the text. | inline button |

<img src="assets/divider-pdf.svg" width="100%" height="8" alt="animated gradient divider" />

## 🎨 h. Visual Studio

<img src="assets/icons/visual-studio.svg" width="26" height="26" alt="" align="left" />  
Everything that changes how a PDF *looks* — compression, branding, and artistic filters.


| Feature | What it does | Command / Button |
|---|---|---|
| Compress | Ghostscript Low (/printer), Medium (/ebook) or High (/screen), with a real size-saved percentage. | inline button |
| Watermark | Text, image or PDF-template watermark, 10-100% opacity, top/middle/bottom alignment. | inline button |
| Watermark 45° | Diagonal security watermark stamped across every page. | inline button |
| Official stamps | 14 stamps (CONFIDENTIAL, APPROVED, DRAFT, TOP SECRET, ...) in 6 colors. | inline button |
| Header / Footer | Persistent running header or footer text banners. | inline button |
| Black & White | Desaturate all raster/vector elements to grayscale. | inline button |
| Invert (dark mode) | Invert page luminosity for comfortable low-light reading. | inline button |
| Saturate | Deepen ink levels and brighten backgrounds on washed-out scans. | inline button |
| Draw / Sketch filter | Freehand annotation boxes, highlights, and a pencil-sketch visual filter. | inline button |

<img src="assets/divider-pdf.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔄 i. Converters and N-Up

<img src="assets/icons/convert.svg" width="26" height="26" alt="" align="left" />  
Move content between formats in either direction, and lay out multiple pages per sheet.


| Feature | What it does | Command / Button |
|---|---|---|
| PDF to Word | Fully editable `.docx` via `pdf2docx` + LibreOffice fallback. | inline button |
| PDF to Excel | Tables extracted into structured `.xlsx` via `pdfplumber` + `openpyxl`. | inline button |
| PDF to PowerPoint | Editable `.pptx` slide decks via `python-pptx`. | inline button |
| PDF to Images | PNG/JPEG, delivered individually, as documents, or bundled into ZIP/TAR. | inline button |
| PDF to Text | Plain `.txt`, web `.html`, or machine-readable `.json`. | inline button |
| Images to PDF | Photobox queue assembles multiple images into one PDF; `/hd` for high-quality processing. | `/hd` `/delete` |
| Text to PDF | Title, paragraph, background and custom font/size options. | `/txt2pdf` |
| Message to PDF | Render a forwarded Telegram message/chat transcript into a clean PDF. | inline button |
| Web URL to PDF | Snapshot any public web page into a PDF via `pdfkit`/wkhtmltopdf. | paste a URL |
| Documents to PDF | Word/images/other documents converted via PyMuPDF, ConvertAPI, or LibreOffice fallback. | send a document |
| N-Up layouts | 1×1, 1×2, 2×1, 1×3, 3×1, 2×2 (2-in-1), 2-in-1 horizontal, 3-in-1, 3-in-1 horizontal. | `Format` hub button |
| PDF archive export | Bundle PDFs into a ZIP/TAR using the same shared archive engine as `/create`. | inline button |

<img src="assets/divider-pdf.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔍 j. OCR, Research and Inline Search

<img src="assets/icons/ocr.svg" width="26" height="26" alt="" align="left" />  
Make scanned documents searchable, and find new ones without leaving Telegram.


| Feature | What it does | Command / Button |
|---|---|---|
| Tesseract OCR | Adds an invisible, fully searchable text layer behind scanned raster pages via `tesseract-ocr` + `ocrmypdf`. | inline button |
| LibGen research hub | Search books/papers by title, author, ISBN or MD5 across LibGen mirrors with Cloudflare bypass and mirror selection. | bibliosearch |
| Inline Internet Archive search | `@yourbot <query>` inline query returns results directly in any chat. | inline query |
| PDF picker / elector / open-in-bot | Pick a result, open it in the bot, with a fallback answer if nothing matches. | inline query |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔐 k. Security and Privacy

<img src="assets/icons/security.svg" width="26" height="26" alt="" align="left" />  
Protect, anonymize, or verify a document's contents.


| Feature | What it does | Command / Button |
|---|---|---|
| Encrypt | AES-256 password encryption with separate user + owner passwords. | inline button |
| Decrypt | Strip user/owner password restrictions given the correct key. | inline button |
| Redact | Irreversibly black out selected text/PII; the underlying text stream is destroyed. | inline button |
| Digital sign | Burn a signature image or approval block onto a signature line. | inline button |
| QR code stamp | Generate and stamp a scannable QR code encoding a URL or text. | inline button |
| Deep link | Shareable `t.me` bot-start links that reopen a stored PDF later. | inline button |

<img src="assets/divider-pdf.svg" width="100%" height="8" alt="animated gradient divider" />

## ⚙️ l. AIO Pipeline and Batch Flow

<img src="assets/icons/pipeline.svg" width="26" height="26" alt="" align="left" />  
Run a whole sequence of PDF operations without re-uploading the file between every step.


| Feature | What it does | Command / Button |
|---|---|---|
| AIO batch pipeline | Chain multiple operations (decrypt → compress → watermark → rename, etc.) in a single session, including on password-protected files. | `AIO` button |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🌐 m. Languages and Settings Panel

<img src="assets/icons/language.svg" width="26" height="26" alt="" align="left" />  
Every text in the bot can speak your language, and every default is yours to configure.


| Feature | What it does | Command / Button |
|---|---|---|
| 17-language interface | eng, hnd, arb, ben, chn, deu, fas, frn, ita, jpn, kor, prt, rus, spn, tha, tur, uzb, with automatic language detection. | `/lang` |
| Settings panel | Default language, default thumbnail, default filename, default caption, personal ConvertAPI key, reset to default. | settings button |
| Default unzip format | Your remembered Photo/Document choice for `/unzip`, readable and settable from here too. | settings button |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 👥 n. Groups

<img src="assets/icons/groups.svg" width="26" height="26" alt="" align="left" />  
Group-chat-specific features, separate from one-on-one PDF/archive sessions.


| Feature | What it does | Command / Button |
|---|---|---|
| Group document analyser | Analyse documents shared in a group chat. | `/analyse` (alias `/check`) |
| Group welcome handler | Custom welcome message when the bot is added to or greets a new group. | automatic |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🛡️ o. Admin and Protection Layer

<img src="assets/icons/admin.svg" width="26" height="26" alt="" align="left" />  
Keeps the bot safe, fair, and observable for the people running it.


| Feature | What it does | Command / Button |
|---|---|---|
| Admin dashboard | Stats, Users, Broadcast, Server info, DB size, Refresh — all aliases of one handler. | `/dashboard` (alias `/admin` `/panel` `/report`) |
| Broadcast | Copy or forward a message to all users, with PM/non-subscriber targeting. | `/cast` (alias `/send`) |
| Ban / Unban | Ban with a reason and full ban-info lookup; one global ban filter runs before every handler. | `/ban` `/unban` |
| Force Subscribe | Up to 3 channels, join buttons, and an "I joined / check" re-check callback. | automatic |
| Stop switch | Toggle the whole bot on/off. | `/stop` |
| Re-register commands | Refresh the bot's command menu. | `/set` |
| RAM guard | `psutil` memory check before processing large files. | automatic |
| Flood protection | Rate-limits abusive senders before they reach any handler. | automatic |
| Logging | Writes to both a log file and the Telegram log channel. | automatic |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## ☕ p. Support

<img src="assets/icons/donate.svg" width="26" height="26" alt="" align="left" />  
Ways to support the project and try experimental features early.


| Feature | What it does | Command / Button |
|---|---|---|
| Donate | Support the bot with real Telegram Stars payments, plus a coffee button; pre-checkout and successful-payment handlers. | `/donate` |
| Beta mode | Opt in to beta features via a referral-gated beta pass. | `/beta` |
| Credits | See who built the bot and the original source projects. | credits button |
| Contact Admin relay | The 📩 Contact Admin button opens a chat-style prompt; your message is forwarded straight to the owner's DM (works without any public username). | 📩 Contact Admin button |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🏗️ q. Platform

<img src="assets/icons/bridge.svg" width="26" height="26" alt="" align="left" />  
The infrastructure every other feature runs on.


| Feature | What it does | Command / Button |
|---|---|---|
| B2B bridge | aiogram-based webhook bridge + channel relay so partner bots can forward documents in for processing. | `BRIDGE_TOKEN` |
| Unified keep-alive server | One Flask server exposing `/`, `/health` and `/ping` for uptime monitors. | automatic |
| MongoDB (Motor) | One async database layer storing users, groups, thumbnails, bans, beta flags, counters and saved passwords. | automatic |
| Docker | Single Dockerfile installing every system dependency both source bots needed (Ghostscript, Tesseract, LibreOffice, wkhtmltopdf, ocrmypdf, p7zip, unrar, libarchive, ffmpeg). | `docker-compose up` |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

<details>
<summary><b>📜 Click to expand: the complete list of all 43 PDF-operation modules, grouped by category</b></summary>


#### 1. Document Assembly & Restructuring

| File | Operation | What it does |
|---|---|---|
| `pdf_merge.py` | Merge | Sequentially merge 2+ PDFs into one. |
| `pdf_split.py` | Split | Single page / ranges / comma-separated pages. |
| `pdf_combine.py` | Combine | Concatenate uploaded documents into a portfolio. |
| `pdf_deletepage.py` | Delete page(s) | Remove pages/ranges without gaps. |
| `pdf_extract.py` | Extract pages | Pull selected pages into a standalone PDF. |
| `pdf_rotate.py` | Rotate | 90° / 180° / 270° / 360°. |
| `pdf_2in1.py` | 2-in-1 vertical | Stack 2 pages vertically per sheet. |
| `pdf_2in1h.py` | 2-in-1 horizontal | 2 pages side-by-side landscape. |
| `pdf_3in1.py` | 3-in-1 vertical | 3 pages vertically per sheet. |
| `pdf_3in1h.py` | 3-in-1 horizontal | 3 pages across a widescreen sheet. |
| `pdf_format.py` | Format hub / N-Up | A3/A4/A5/Letter/Legal/Tabloid, portrait/landscape reflow, N-Up layouts. |
| `pdf_zoom.py` | Zoom & margins | Rescale content margins 50%-150%. |

#### 2. Multi-Format Conversions & Extraction

| File | Operation | What it does |
|---|---|---|
| `pdf_to_word.py` | PDF to Word | Editable `.docx` via pdf2docx/LibreOffice. |
| `pdf_to_excel.py` | PDF to Excel | Tables into `.xlsx` via pdfplumber/openpyxl. |
| `pdf_to_ppt.py` | PDF to PowerPoint | Editable `.pptx` via python-pptx. |
| `pdf_to_images.py` | PDF to Images | PNG/JPEG, individual/document/ZIP/TAR. |
| `pdf_text.py` | Text extraction | Plain text, HTML, or JSON output. |
| `pdf_rename.py` | Rename | Clean new filename, correct MIME/extension. |

#### 3. Security, Anonymization & Integrity

| File | Operation | What it does |
|---|---|---|
| `pdf_redact.py` | Redact | Irreversible blackout of sensitive text. |
| `pdf_metadata.py` | Metadata inspector | View/wipe/set Author, Producer, Dates. |
| `pdf_encrypt.py` | Encrypt | 128/256-bit AES password encryption. |
| `pdf_decrypt.py` | Decrypt | Strip password restrictions with the right key. |
| `pdf_flatten.py` | Flatten forms | Freeze form fields into fixed vector art. |
| `pdf_striplinks.py` | Strip hyperlinks | Remove URLs/tracking links from text. |

#### 4. Optical Enhancements, OCR & Filters

| File | Operation | What it does |
|---|---|---|
| `pdf_ocr.py` | OCR | Tesseract + ocrmypdf searchable text layer. |
| `pdf_compress.py` | Compress | Ghostscript Low/Medium/High profiles. |
| `pdf_bw.py` | Black & White | Desaturate to grayscale. |
| `pdf_invert.py` | Dark mode invert | Invert luminosity for low-light reading. |
| `pdf_saturate.py` | Saturate | Deepen ink, brighten washed-out scans. |
| `pdf_preview.py` | Contact-sheet preview | Thumbnail grid of every page. |
| `pdf_draw.py` | Draw / sketch filter | Annotation boxes and pencil-sketch filter. |

#### 5. Annotations, Branding & Dynamic Elements

| File | Operation | What it does |
|---|---|---|
| `pdf_watermark.py` | Watermark | Text/image/PDF, opacity, alignment. |
| `pdf_watermark45.py` | 45° watermark | Diagonal security watermark. |
| `pdf_pagenum.py` | Page numbering | Page X / X of Y / Roman numerals. |
| `pdf_header.py` | Header | Persistent top banner text. |
| `pdf_footer.py` | Footer | Persistent bottom banner text. |
| `pdf_qr.py` | QR code stamp | Scannable QR code encoding URL/text. |
| `pdf_stamp.py` | Official stamps | 14 stamps x 6 colors. |
| `pdf_sign.py` | Digital sign | Signature image/approval block. |
| `pdf_bookmarks.py` | Bookmarks / TOC | Extract/edit/build hierarchical bookmarks. |
| `pdf_archive.py` | Archive export | Bundle into ZIP/TAR via the shared archive engine. |

#### 6. Academic Discovery & Specialized Engines

| File | Operation | What it does |
|---|---|---|
| `pdf_message.py` | Message to PDF | Chat transcripts rendered as clean PDFs. |
| `pdf_deeplink.py` | Deep link | Shareable bot-start links reopening a stored PDF. |

</details>

<img src="assets/divider-pdf.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔀 How It Works

<img src="assets/architecture.svg" width="100%" alt="Animated system architecture diagram" />

```mermaid
sequenceDiagram
    participant U as User
    participant B as PdfZipToolkitBotApp
    participant S as Sentinel (ban/fsub/flood)
    participant A as archive/ (incl. unzip/)
    participant P as pdftools/ (44+ ops)
    participant D as MongoDB (ledger/safebox)

    U->>B: sends a file / archive / command
    B->>S: run global gate (ban -> force-sub -> stop-bot)
    S-->>B: allowed
    alt file is a PDF
        B->>P: show PDF action keyboard
        U->>P: taps an operation
        P->>D: read/write user settings, counters
        P-->>U: result file
    else file is an archive and /unzip was used
        B->>A: start_unzip_from_message()
        A->>U: password? Photo or Document format?
        U->>A: answers
        A->>A: preview tree, extract, deliver
        A->>D: bump_extraction_stats()
        A-->>U: extracted files + summary card
    else other document / media
        B->>A: add to archive queue (archive/receiver.py)
        U->>A: /create
        A-->>U: ZIP / TAR / 7z archive
    end
```

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## ⌨️ Commands

Generated directly from the real command vault (`sentinel/cmdvault.py`) — nothing here is invented.

> [!IMPORTANT]
> **PDF tools need no command at all.** Just send a PDF and the inline action keyboard appears automatically (`pdftools/reactor/mainboard.py`).

Commands are grouped by the **same feature areas (a–q)** used in
[Feature Highlights](#feature-highlights) — every command appears in exactly one group.

### 👤 User Commands (25)

#### 🚀 Getting started (core)

| Command | What it does |
|---|---|
| `/start` | 🚀 Start the bot / show the welcome panel |
| `/help` | ❓ How to use the bot |
| `/stats` | 📊 Bot statistics |
| `/cancel` | ❌ Cancel current operation (alias: /refresh /clear /reset) |
| `/id` | 🆔 Your user ID and chat ID (works in groups too) |
| `/ping` | 🏓 Telegram latency, bot uptime and version |

#### 🗄️ a. Archive Creator · 🗂️ d. Queue & Folders

| Command | What it does |
|---|---|
| `/create` | 📦 Create a ZIP / TAR / 7z archive |
| `/files` | 📁 View your file queue |
| `/folder` | 📂 Toggle folder-structure mode |
| `/delete` | 🗑 Clear images-to-PDF queue |

#### 🗜️ b. Advanced Unzip / Extractor

| Command | What it does |
|---|---|
| `/unzip` | 🗜 Extract any archive (ZIP/7z/RAR/TAR/...) |
| `/unzippwds` | 🔐 Manage your saved /unzip passwords |

#### 🖼️ e. Thumbnails, Captions & Rename

| Command | What it does |
|---|---|
| `/rename` | ✏️ Set a default rename pattern |
| `/addthumb` | 🖼 Add a custom thumbnail |
| `/delthumb` | 🗑 Delete your custom thumbnail |
| `/viewthumb` | 👁 View your custom thumbnail |

#### 🔗 f. Share Links

| Command | What it does |
|---|---|
| `/share` | 🔗 Create an expiring share link |
| `/mylinks` | 📋 List your active share links |

#### 📄 g.–j. PDF, Photo & Text tools

| Command | What it does |
|---|---|
| `/txt2pdf` | 📝 Convert text to PDF |
| `/hd` | 🖼 High quality photo processing |
| `/pdfinfo` | ℹ️ PDF pages, size, encryption & metadata (reply to a PDF) |

> ☁️ **c. Downloader**, **k. Security**, **l. AIO Pipeline** and **j. inline search** need **no
> command** — paste a URL, or use the inline keyboards that appear on every PDF.

#### 🌐 m. Languages · 👥 n. Groups · ☕ p. Support

| Command | What it does |
|---|---|
| `/lang` | 🌐 Change interface language |
| `/analyse` | 🔍 Analyse a document (groups; alias: /check) |
| `/beta` | 🔰 Become a beta user |
| `/donate` | ☕ Support the bot with Stars |

### 🛠️ Admin Commands — 🛡️ o. Admin & Protection (6, shown only to admins)

| Command | What it does |
|---|---|
| `/dashboard` | 🛠 Admin dashboard (alias: /admin /panel /report) |
| `/cast` | 📢 Broadcast message to all users (alias: /send) |
| `/ban` | 🚫 Ban a user |
| `/unban` | ✅ Unban a user |
| `/stop` | ⏹ Stop/Start the bot |
| `/set` | ⚙ Re-register bot commands |

> [!NOTE]
> Several commands are aliases of the same handler (rule C of the merge spec): `/cancel` ≡ `/refresh` ≡ `/clear` ≡ `/reset`; `/dashboard` ≡ `/admin` ≡ `/panel` ≡ `/report`; `/cast` ≡ `/send`; `/analyse` ≡ `/check`. Counting every alias separately gives **39 total command keywords** across **31 distinct commands**.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🖥️ Preview

> [!WARNING]
> These are **honest, hand-typed text mock-ups** of the actual inline keyboards, not real screenshots.
> No fake images are included in this README. Replace the comment below with real screenshots once
> you have them.

<!-- 📸 PLACEHOLDER: put real screenshots here, e.g.
     <img src="assets/screenshots/pdf-menu.png" width="320" alt="PDF action keyboard screenshot" />
     <img src="assets/screenshots/unzip-flow.png" width="320" alt="/unzip flow screenshot" /> -->

**The PDF action keyboard** (appears automatically when you send any PDF, no command needed):

```
You:  [sends report.pdf]
Bot:  📄 report.pdf  •  12 pages  •  2.1 MB

      [ 🔀 Merge ]     [ ✂️ Split ]     [ 🗑 Delete Pages ]
      [ 🔄 Rotate ]    [ 🔍 Zoom ]      [ 📝 Rename ]
      [ 🗜 Compress ]  [ 💧 Watermark ] [ 🏷 Stamp ]
      [ 🌓 Invert ]    [ ⬛ B&W ]       [ 🔠 OCR ]
      [ 📄➜📝 To Word ] [ 📄➜📊 To Excel ] [ 📄➜🖼 To Images ]
      [ 🔐 Encrypt ]   [ 🔓 Decrypt ]   [ ✍️ Sign ]
      [ ⚙️ AIO Pipeline ]              [ ℹ️ Metadata ]
      [ ↻ Refresh ]    [ 🏠 Home ]      [ ✖️ Close ]
```

**The `/unzip` extraction panel** — see the full transcript in [section b](#b-advanced-unzip-extractor-unzip) above.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🚀 Deployment

### One-click deploy

| Platform | Button |
|---|---|
| **Render** | [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot) |
| **Koyeb** | [![Deploy to Koyeb](https://www.koyeb.com/static/images/deploy/button.svg)](https://app.koyeb.com/deploy?type=git&repository=github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot&branch=main&name=pdf-zip-maker-toolkit-bot) |
| **Railway** | [![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot) |
| **Heroku** | [![Deploy to Heroku](https://img.shields.io/badge/Deploy%20to%20Heroku-430098?style=for-the-badge&logo=heroku&logoColor=white)](https://heroku.com/deploy?template=https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot) |

> [!NOTE]
> Deploy buttons and clone URLs point at this repository
> (`Charlie-9988/PDF-Zip-Maker-Toolkit-Bot`). If you are forking, replace that path with your own.
> the one-click buttons above will not work until then. See [MERGE_REPORT.md](MERGE_REPORT.md) for
> the full placeholder list.

### Docker (recommended)

```bash
git clone https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot.git
cd PDF-Zip-Maker-Toolkit-Bot
cp .env.example .env
# edit .env with your credentials (see Configuration below)
docker-compose up -d
docker-compose logs -f
```

See [`DOCKER.md`](DOCKER.md) for the full Docker guide (manual `docker build`/`docker run`,
cloud-provider recipes, monitoring and troubleshooting).

### VPS (no Docker)

```bash
sudo apt-get update && sudo apt-get install -y \
    ghostscript tesseract-ocr tesseract-ocr-eng libreoffice-nogui \
    libmagic1 p7zip-full unrar libarchive-dev libarchive13 ffmpeg

git clone https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot.git
cd PDF-Zip-Maker-Toolkit-Bot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your credentials
cd pdfzip_toolkit_bot && python __main__.py
```

See [`QUICKSTART.md`](QUICKSTART.md) for the full 5-minute setup walkthrough.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🔧 Configuration

All 37 environment variables are documented once in [`.env.example`](.env.example) (rule E of the merge spec). Copy it to `.env` and fill in your own values.

> [!TIP]
> **Make it yours:** set `OWNER_USERNAME` (e.g. `@yourname`) — or just `OWNER_ID`, which the bot
> turns into a `tg://user?id=…` deep link — and every Contact-Admin / Support / Report-issue link,
> in all 17 languages, plus the "Powered by" watermark, generated-PDF metadata, log-channel tags
> and the web landing page will show **your** identity. The bot never displays a repository URL
> unless you explicitly set `SOURCE_CODE`. Works the same on Railway, Render or any host — it only
> reads your environment variables.

### Required

| Variable | Type | Required | Default | Description |
|---|---|---|---|---|
| `API_ID` | int | ✅ Yes | `—` | Telegram API ID from my.telegram.org. |
| `API_HASH` | string | ✅ Yes | `—` | Telegram API hash from my.telegram.org. |
| `BOT_TOKEN` | string | ✅ Yes | `—` | Bot token from @BotFather. `API_TOKEN` accepted as a legacy fallback. |
| `MONGODB_URI` | string | ✅ Yes | `—` | MongoDB Atlas (or self-hosted) connection string. |

### Optional

| Variable | Type | Required | Default | Description |
|---|---|---|---|---|
| `DATABASE_NAME` | string | No | `pdfziptoolkitbot` | MongoDB database name. |
| `OWNER_ID` | int | No | `—` | Your Telegram numeric user ID. |
| `OWNER_USERNAME` | string | No | `—` | **Your identity**: `@name`, `name`, or a full `https://t.me/...` link. Drives every Contact-Admin / Support / Report-issue link, the "Powered by" watermark on processed files, generated-PDF metadata, log-channel tags and the web landing page. If unset, `OWNER_ID` is used instead (`tg://user?id=…` deep link). Empty = no identity. |
| `ADMINS` | int list | No | `—` | Space/comma-separated admin user IDs. `ADMIN_IDS` accepted as a legacy fallback. |
| `LOG_CHANNEL` | int | No | `—` | Channel ID the bot logs events to. |
| `LOG_FILE` | string | No | `log.txt` | Local log file path. |
| `SEND_RESTART` | bool | No | `True` | Send a message on restart. |
| `FORCE_SUB_ENABLED` | bool | No | `False` | Turn force-subscribe on/off. |
| `UPDATE_CHANNEL` | int | No | `0` | Legacy PDF-BOT force-sub channel 1 (folds into `FORCE_SUB_CHANNELS`). |
| `UPDATE_CHANNEL_2` | int | No | `0` | Legacy PDF-BOT force-sub channel 2 (folds into `FORCE_SUB_CHANNELS`). |
| `FORCE_SUB_CHANNELS` | int list (≤3) | No | `—` | Up to 3 channel IDs users must join. `UPDATE_CHANNEL`/`UPDATE_CHANNEL_2` accepted as legacy fallbacks. |
| `MAX_FILE_SIZE` | int (MB) | No | `200` | Largest file the bot will process. |
| `DEFAULT_LANG` | string | No | `eng` | Default interface language code. |
| `MULTI_LANG_SUP` | bool | No | `True` | Enable the 17-language interface. |
| `DEFAULT_NAME` | string/bool | No | `False` | Default output filename, or False to keep original. |
| `DEFAULT_CAPTION` | string/bool | No | `False` | Default caption template (`{filename}` supported). |
| `CONVERT_API` | string/bool | No | `False` | Global ConvertAPI key (users can set their own in settings). |
| `REFER_BETA` | bool | No | `False` | Require a referral to unlock beta mode. |
| `ADMIN_ONLY` | bool | No | `False` | Restrict the whole bot to admins only. |
| `INLINE_SEARCH` | bool | No | `True` | Enable inline Internet Archive search. |
| `COFFEE` | bool | No | `True` | Show the coffee/donate button. |
| `BRIDGE_TOKEN` | string | No | `—` | Shared secret for the aiogram B2B webhook bridge. |
| `RENDER_URL` | string | No | `—` | Public URL to self-ping and prevent PaaS spin-down. |
| `SOURCE_CODE` | URL | No | owner identity | Source link shown in /help, /about. Defaults to `OWNER_USERNAME`'s Telegram, else `tg://user?id=` `OWNER_ID` — **never** a repository URL unless you set this explicitly. |
| `OWNED_CHANNEL` | URL | No | owner identity | Your updates channel link (Support-Channel button). Defaults to your Telegram identity. |
| `REPORT_LINK` | URL | No | owner identity | Overrides the Contact-Admin / report-issue link everywhere. |
| `FEEDBACK_LINK` | URL | No | owner identity | Overrides the feedback link shown in support flows. |

### Extraction limits (`/unzip`)

| Variable | Type | Required | Default | Description |
|---|---|---|---|---|
| `MAX_EXTRACT_SIZE` | int (bytes) | No | `2147483648` | Zip-bomb guard — max total extracted size (default 2 GB). |
| `MAX_EXTRACT_FILES` | int | No | `5000` | Zip-bomb guard — max number of files per extraction. |
| `MAX_NEST_DEPTH` | int | No | `5` | Max nested-archive depth `/unzip` will recurse into. |
| `UNZIP_PARALLEL_UPLOADS` | int | No | `3` | Concurrent upload workers used by `/unzip`'s delivery step. |

### Server / keep-alive

| Variable | Type | Required | Default | Description |
|---|---|---|---|---|
| `PORT` | int | No | `8080` | Port for the unified Flask keep-alive server. |
| `HOST` | string | No | `0.0.0.0` | Bind host for the keep-alive server. |

### How to get your credentials

| Credential | Where to get it |
|---|---|
| `API_ID` / `API_HASH` | [my.telegram.org](https://my.telegram.org) → API Development Tools |
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) on Telegram → `/newbot` |
| `MONGODB_URI` | [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) → free cluster → Connect → Connect your application |
| `OWNER_ID` | Message [@userinfobot](https://t.me/userinfobot) on Telegram |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 💻 Local Installation

### Prerequisites

<p>
<img src="https://skillicons.dev/icons?i=python" height="32" alt="Python" />&nbsp;
<img height="32" alt="Ghostscript" src="https://img.shields.io/badge/Ghostscript-grey?style=flat-square" />&nbsp;
<img height="32" alt="Tesseract" src="https://img.shields.io/badge/Tesseract-grey?style=flat-square" />&nbsp;
<img height="32" alt="LibreOffice" src="https://img.shields.io/badge/LibreOffice-grey?style=flat-square" />&nbsp;
<img height="32" alt="ffmpeg" src="https://img.shields.io/badge/ffmpeg-grey?style=flat-square" />&nbsp;
<img height="32" alt="7z/unrar" src="https://img.shields.io/badge/7z%20%2F%20unrar-grey?style=flat-square" />
</p>

- Python 3.11+
- Ghostscript (PDF compression)
- Tesseract OCR + `eng` language pack
- LibreOffice (headless, for document conversion)
- ffmpeg (optional, for `/unzip` video thumbnails)
- `p7zip-full` + `unrar` (7z / RAR extraction)
- MongoDB (Atlas free tier works fine)

### Windows

```powershell
winget install Python.Python.3.11
winget install --id Ghostgum.gsview -e   REM or use the official Ghostscript installer
winget install UB-Mannheim.TesseractOCR
git clone https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot.git
cd PDF-Zip-Maker-Toolkit-Bot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
cd pdfzip_toolkit_bot
python __main__.py
```

### Linux (Debian/Ubuntu)

```bash
sudo apt-get update && sudo apt-get install -y \
    python3.11 python3.11-venv ghostscript tesseract-ocr tesseract-ocr-eng \
    libreoffice-nogui libmagic1 p7zip-full unrar libarchive-dev libarchive13 ffmpeg

git clone https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot.git
cd PDF-Zip-Maker-Toolkit-Bot
python3.11 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cd pdfzip_toolkit_bot && python __main__.py
```

### macOS

```bash
brew install python@3.11 ghostscript tesseract libreoffice ffmpeg p7zip
git clone https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot.git
cd PDF-Zip-Maker-Toolkit-Bot
python3.11 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
cd pdfzip_toolkit_bot && python __main__.py
```

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🏛️ Architecture

<img src="assets/architecture.svg" width="100%" alt="Animated architecture diagram" />

```
PDF-Zip-Maker-Toolkit-Bot/
├── MERGE_REPORT.md            full merge audit (Phase 1, 2 and 3)
├── README.md                  this file
├── requirements.txt           merged dependencies (rule F)
├── Dockerfile / docker-compose.yml / start.sh
├── .env.example                every env var documented once (rule E)
├── LICENSE                     GPL v3 (from PDF BOT)
├── assets/                     SVG banner, dividers, typing, footer, workflow, architecture, icons/
├── docs/                       ARCHITECTURE.md, OPERATIONS_GUIDE.md, RESEARCH_GUIDE.md
└── pdfzip_toolkit_bot/         the single package, single entry point
    ├── __main__.py             ONE Client instance (PdfZipToolkitBotApp)
    ├── core/                   config (nexus.py), i18n + 17 langs, ledger, signals, betapass
    ├── ledger/                 MongoDB safebox (Motor) + cache
    ├── sentinel/                ban/fsub/flood/RAM-guard/workspace/progress/cmdvault/pipeline
    ├── archive/                 ZIP/TAR/7z engine, /create, /files, /folder, /share
    │   └── unzip/               the /unzip advanced extractor (Phase 2, section N)
    ├── pdftools/                reactor/ (mainboard + 43 ops/), textcraft/, photobox, inbox
    ├── downloader/               unified URL/cloud/LibGen downloader, inline search
    ├── admin/                    dashboard, broadcast, ban
    ├── user/                     start, help/stats, settings, lang, donate, rename, groups
    ├── bridge/                   aiogram B2B bridge, webhook, channel relay
    ├── pulse/                    Flask keep-alive + self-pinger
    └── utils/                    reserved (see "Known limitations" in MERGE_REPORT.md)
```

### Handler registration & order (why it matters)

Handlers are wired in **two passes** at startup (`__main__.py::start`):

1. **Plugin scan** — `load_plugins()` registers everything under `pdftools/` (22 handlers).
2. **Deferred registration** — `sentinel/handlerreg.py::register_deferred_handlers()` then walks
   every explicitly-imported module (`user/`, `admin/`, `archive/`, `downloader/`, `sentinel/`,
   `bridge/`) and adds the handlers stashed by the class-level `@RoxyBot.on_*` decorators. Without
   this pass the bot boots cleanly but silently ignores `/start`, `/lang` and every non-plugin
   command — this exact gap was the "bot answers nothing" production bug.

Dispatch then runs **group by group, lowest first**:

| Order | Group | What runs |
|---|---|---|
| 1 | `-1001` | 📥 Update logger — one log line per incoming update (diagnostics; never stops propagation) |
| 2 | `-1000` | **`sentinel/pipeline.py`** — the ONE global gate: ban check → force-sub check → stop-bot filter |
| 3 | `-100` | Conversation handler (`sentinel/dialogstream.py`) — resolves pending dialog prompts |
| 4 | `-3 … -1` | Sentinel extras: stop-bot message filter, banned-user notices, non-subscriber gate |
| 5 | `0 … 8` | Commands, file receivers, PDF/ZIP action keyboards, text-input states |

Inside the command groups the practical order is: **commands** (`/start`, `/create`, `/unzip`, …) →
**file receivers** (PDF → action keyboard, archive-looking file → Unzip button, other media →
queue) → **text-input states** (`/create` flow, textcraft, `/unzip` prompts), all gated by
`sentinel/cmdlist.py` so a real command typed mid-flow is never swallowed as free text.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🧪 Tech Stack

<p>
<img src="https://skillicons.dev/icons?i=python,docker,mongodb,flask" alt="Python, Docker, MongoDB, Flask" />
</p>

| Layer | Library / Tool |
|---|---|
| Telegram client | Kurigram (Pyrogram fork) + TgCrypto |
| Bot-to-bot bridge | aiogram 3 |
| PDF engine | PyMuPDF (fitz), PyPDF2, fpdf2, pdf2docx, pdfplumber, pdfkit, reportlab |
| OCR / compression / office | ocrmypdf, Tesseract, Ghostscript, LibreOffice headless |
| Archive engines | pyzipper, py7zr, rarfile, patool, libarchive-c |
| Images / QR | Pillow, qrcode |
| Office formats | openpyxl, python-pptx, aspose-words (optional) |
| Database | Motor (async MongoDB driver), pymongo |
| Web / HTTP | aiohttp, aiofiles, requests, Flask, Werkzeug |
| Utilities | python-dotenv, psutil, hachoir, cryptography, ffmpeg-python |
| Research / search | beautifulsoup4, lxml, tldextract |
| i18n | arabic-reshaper, python-bidi |

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## ❓ FAQ & Troubleshooting

<details>
<summary><b>The bot isn't responding at all</b></summary>

Check `BOT_TOKEN` is correct, make sure no other process is running the same bot token, and see
[`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) for the full diagnostic checklist.
</details>

<details>
<summary><b>`/unzip` says a tool is missing</b></summary>

Some archive formats need an optional system binary (`unrar`/`p7zip` for RAR, `libarchive` for ISO).
The Docker image already installs all of them; for a local install see
[Local Installation](#local-installation). The bot will tell you exactly which package is missing
instead of crashing.
</details>

<details>
<summary><b>Why does `/unzip` ask Photo Format or Document Format?</b></summary>

So you get the right Telegram message type for what you're extracting — photos render inline as
photos, but a PDF or APK always needs to stay a document. Tick "Remember my choice" to skip the
question next time; you can change it again from Settings.
</details>

<details>
<summary><b>MongoDB connection fails</b></summary>

Double-check `MONGODB_URI`, and if you're using MongoDB Atlas, whitelist your server's IP (or
`0.0.0.0/0` for testing only). See [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md).
</details>

<details>
<summary><b>How do I deploy with Docker?</b></summary>

See [`DOCKER.md`](DOCKER.md) for the complete guide, including Render/Railway/DigitalOcean recipes.
</details>

<details>
<summary><b>Where do I start from scratch?</b></summary>

[`QUICKSTART.md`](QUICKSTART.md) walks through getting credentials, configuring `.env`, and running
the bot in under 5 minutes.
</details>

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 🤝 Contributing and Support

Pull requests and issues are welcome. Please open an issue describing the bug or feature before
sending a large PR, and keep the ONE-implementation-per-feature rule from
[`MERGE_REPORT.md`](MERGE_REPORT.md) in mind — no duplicate handlers for the same command or
callback pattern.

- 🐛 **Report an issue:** https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot/issues
- 🔧 **Open a pull request:** https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot/pulls
- 💬 **Support chat:** https://t.me/YOUR_SUPPORT_USERNAME

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

## 📜 License & Credits

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)** — see
[`LICENSE`](LICENSE) for the full text.

- **Maintained by:** [**Charlie-9988**](https://github.com/Charlie-9988) — this repository:
  feature merges, the `/unzip` extractor, bug-fix passes, branding and deployment.

> [!IMPORTANT]
> **PDF & Zip Maker Toolkit Bot** is a merge of two source projects. Both are credited here in full,
> as required by rule 4 of the build specification.

- **Original ZIP BOT** — *Zip Maker Bot / Zip Creater Bot* — archive creation, file queue, folder
  mode, thumbnails, share links, admin dashboard, broadcast, ban system, force-subscribe, URL
  downloader. Author credit: **RoxyBasicNeedBot**.
- **Original PDF BOT** — *PDF TOOL BOT* — 44+ PDF operations, AIO pipeline, 17-language i18n,
  settings panel, LibGen research hub, inline search, B2B bridge, security layer. Author credit:
  **RoxyBasicNeedBot**. Ships its original GPL v3 `LICENSE`, kept verbatim in this merged project.
- **New in this merge:** the `/unzip` advanced archive extractor (section N of the build spec) —
  built from scratch for this project, reusing the shared archive engine, downloader, progress,
  workspace, database and i18n modules from both source projects.

**Original credit lines (kept unchanged in every ported file's header comment):**
GitHub: https://github.com/RoxyBasicNeedBot · Telegram: https://t.me/roxybasicneedbot1

### Acknowledgements

Built on top of [Kurigram](https://github.com/KurimuzonAkuma/pyrogram),
[PyMuPDF](https://pymupdf.readthedocs.io/), [Ghostscript](https://www.ghostscript.com/),
[Tesseract OCR](https://github.com/tesseract-ocr/tesseract), [LibreOffice](https://www.libreoffice.org/),
[pyzipper](https://github.com/danifus/pyzipper), [py7zr](https://github.com/miurahr/py7zr),
[rarfile](https://github.com/markokr/rarfile), [Motor](https://motor.readthedocs.io/),
[aiogram](https://aiogram.dev/), and every other library listed in [Tech Stack](#tech-stack).

The original duck stickers and several icons in `assets/icons/` are reused from the original
PDF BOT's `assets/` folder — credit: **RoxyBasicNeedBot**.

<img src="assets/divider.svg" width="100%" height="8" alt="animated gradient divider" />

<div align="center">

<img src="assets/footer.svg" width="100%" alt="Thanks for using PDF & Zip Maker Toolkit Bot" />

### Thanks for using PDF & Zip Maker Toolkit Bot ⚡

<a href="https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot/stargazers"><img src="https://img.shields.io/badge/⭐_Star_this_repo-fbbf24?style=for-the-badge" alt="Star this repo" /></a>
<a href="https://t.me/YOUR_CHANNEL"><img src="https://img.shields.io/badge/📢_Join_Updates-8b5cf6?style=for-the-badge" alt="Join Updates" /></a>
<a href="https://t.me/YOUR_SUPPORT_USERNAME"><img src="https://img.shields.io/badge/💬_Get_Support-ec4899?style=for-the-badge" alt="Get Support" /></a>

[⬆️ Back to top](#) · [🐛 Report Issue](https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot/issues) · [🔧 Pull Request](https://github.com/Charlie-9988/PDF-Zip-Maker-Toolkit-Bot/pulls)

Copyright © 2026 — Original work by **RoxyBasicNeedBot** · Merged, maintained & extended by **Charlie-9988** as **PDF & Zip Maker Toolkit Bot**
Licensed under **GPL v3.0**

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ec4899,50:8b5cf6,100:0ea5e9&height=120&section=footer" width="100%" alt="footer wave" />

</div>
