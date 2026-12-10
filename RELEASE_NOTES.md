<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff6ea9,50:ff9462,100:ffa94f&height=120&section=header&text=Release%20Notes%20v3.0.0&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Release%20Notes%20v3.0.0 header" />

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# PDF & Zip Maker Toolkit Bot — v3.0.0 "The Merge"

> **Release tag:** `v3.0.0`
> **License:** GNU General Public License v3.0 (GPL-3.0)
> **Merge of:** ZIP BOT (`Zip-Maker-Bot-Zip-Creater-Bot`) + PDF BOT (`PDF-TOOL-BOT`) + the new
> `/unzip` advanced archive extractor.

## Highlights

**PDF & Zip Maker Toolkit Bot** unifies two previously separate Telegram bots into one
production-ready project, built on **Python 3.11**, **Kurigram** (the only Pyrogram-family client,
rule C10), **PyMuPDF**, **Ghostscript**, **Tesseract 5**, **LibreOffice headless**, and **Motor**
(async MongoDB).

## What's new in v3.0.0

### 1. Unified archive engine (from ZIP BOT)
- Create ZIP, TAR, TAR.GZ and 7z archives with AES-256 / AES-128 / ZipCrypto or 7z passwords.
- File queue, pinned summary message, folder-structure mode, custom thumbnails, expiring share
  links.

### 2. The complete PDF toolkit (from PDF BOT)
- **43 dedicated PDF-operation modules** (44+ distinct operations): merge, split, compress,
  watermark, stamp, OCR, encrypt/decrypt, redact, sign, N-Up layouts, and conversions to/from
  Word, Excel, PowerPoint, Images and Text.
- AIO batch pipeline, LibGen research hub, inline Internet Archive search, 17-language interface,
  a full per-user settings panel, group document analyser, Telegram Stars donation, and a B2B
  aiogram bridge.

### 3. Brand-new: `/unzip` advanced archive extractor
- 11 supported archive-type families (ZIP, 7z, RAR/RAR5, TAR, TAR.GZ, TAR.BZ2, TAR.XZ, GZ, BZ2, XZ,
  ISO) detected by file signature, not just extension.
- Automatic password detection with retries, a saved-password vault, and "try common passwords".
- The signature question asked immediately after `/unzip`: **Photo Format or Document Format**,
  with a "Remember my choice" setting.
- A full extraction panel: file-tree preview, per-file selection with filters, album mode,
  duplicate handling, nested-archive extraction, junk/hidden-file filtering, and repack-as-new-archive.
- Zip-slip and zip-bomb protection, RAM guard, per-chat workspace isolation, and guaranteed cleanup
  on success, error, or cancel.
- A retro checkbox progress bar for download/extraction/upload, with Pause/Resume/Cancel and a
  final summary card.

### 4. One of everything else that used to be two
Every overlapping feature between the two source bots — `/start`/`/help`/`/stats`, broadcast,
ban/unban, the admin dashboard, force-subscribe, thumbnails, the database layer, the config system,
the keep-alive server, the URL downloader, the file receiver, rename, logging, and the command
vault — now has exactly **one** implementation. See [`MERGE_REPORT.md`](MERGE_REPORT.md) for the
full feature-by-feature audit of what was kept from which bot.

## Verified operations inventory (43 files)

```
pdfzip_toolkit_bot/pdftools/reactor/ops/
├── pdf_2in1.py        ├── pdf_flatten.py     ├── pdf_rotate.py
├── pdf_2in1h.py       ├── pdf_footer.py      ├── pdf_saturate.py
├── pdf_3in1.py        ├── pdf_format.py      ├── pdf_sign.py
├── pdf_3in1h.py       ├── pdf_header.py      ├── pdf_split.py
├── pdf_archive.py     ├── pdf_invert.py      ├── pdf_stamp.py
├── pdf_bookmarks.py   ├── pdf_merge.py       ├── pdf_striplinks.py
├── pdf_bw.py          ├── pdf_message.py     ├── pdf_text.py
├── pdf_combine.py     ├── pdf_metadata.py    ├── pdf_to_excel.py
├── pdf_compress.py    ├── pdf_ocr.py         ├── pdf_to_images.py
├── pdf_decrypt.py     ├── pdf_pagenum.py     ├── pdf_to_ppt.py
├── pdf_deeplink.py    ├── pdf_preview.py     ├── pdf_to_word.py
├── pdf_deletepage.py  ├── pdf_qr.py          ├── pdf_watermark.py
├── pdf_draw.py        ├── pdf_redact.py      ├── pdf_watermark45.py
├── pdf_encrypt.py     ├── pdf_rename.py      └── pdf_zoom.py
└── pdf_extract.py

pdfzip_toolkit_bot/archive/unzip/     (NEW in this merge)
├── __init__.py  ├── delivery.py  ├── detect.py  ├── engine.py
├── handlers.py  ├── passwords.py ├── safety.py  ├── state.py
├── strings.py   └── tree.py
```

## Quick setup

```bash
git clone https://github.com/YOUR_GITHUB_USER/YOUR_REPO.git
cd PDF-Zip-Maker-Toolkit-Bot
pip install -r requirements.txt
cp .env.example .env
cd pdfzip_toolkit_bot && python __main__.py
```

## Contributors & acknowledgments

- **Original authors:** RoxyBasicNeedBot (both source projects)
- Built on [PyMuPDF](https://pymupdf.readthedocs.io), [Kurigram](https://github.com/KurimuzonAkuma/pyrogram),
  [Tesseract OCR](https://github.com/tesseract-ocr/tesseract), [Ghostscript](https://www.ghostscript.com),
  [LibreOffice](https://www.libreoffice.org), [pyzipper](https://github.com/danifus/pyzipper),
  [py7zr](https://github.com/miurahr/py7zr), and [rarfile](https://github.com/markokr/rarfile).

See [`MERGE_REPORT.md`](MERGE_REPORT.md) for the complete merge audit, including every placeholder
that still needs to be filled in before this is deployed.

<div align="center">

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>
