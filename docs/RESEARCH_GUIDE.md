<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:8b5cf6,100:ec4899&height=120&section=header&text=Research Guide&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Research Guide header" />

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# 🔬 Academic Researcher & Student Handbook

<div align="center">
<h3>Accelerating Literature Review, Data Extraction & Manuscript Preparation</h3>
</div>

Adapted from the original PDF BOT `docs/RESEARCH_GUIDE.md` for **PDF & Zip Maker Toolkit Bot**.

## Purpose

Practical recipes for researchers, academics, and students using the bot's PDF toolkit, LibGen
hub, and (new in this merge) the `/unzip` extractor for bulk literature downloads.

## 1. Literature discovery & retrieval

```
[Telegram Search Query] ──► [Bibliosearch Cloudscraper] ──► [LibGen Mirrors] ──► [Direct PDF Delivery]
```

1. Trigger the inline query `@yourbot <book title or ISBN>`.
2. The bot scrapes active LibGen mirrors, bypassing Cloudflare challenges.
3. Select your target; the bot delivers the PDF straight to your chat.
4. **New:** if your search result or download is a ZIP of multiple papers, send it to `/unzip` and
   choose Document Format to get every PDF back individually.

## 2. Extracting data & tables from scientific papers

- **To Excel:** forward the PDF → tap **PDF to Excel** (`#pdf2excel`) → tables extracted via
  `pdfplumber` + `openpyxl`.
- **To editable Word:** tap **PDF to Word** (`#pdf2word`) → preserves fonts and alignment.

## 3. Digitizing scanned archival papers & theses

1. Send the scanned PDF.
2. Tap **OCR Scanner** (`#ocr`).
3. Tesseract + `ocrmypdf` performs deskewing, binarization, and text layering.
4. The output is fully searchable and copy-pasteable.

## 4. Double-blind peer review preparation

```
Original Manuscript
  ├── 1. Text Redaction (#redact)      ──► blackout names, grants, affiliations
  ├── 2. Metadata Sanitizer (#metadata) ──► scrub Author/Producer/Date tags
  └── Output: anonymous PDF ready for blind review
```

1. **Redact** (`#redact`) — permanently blackout identifying text.
2. **Metadata inspector** (`#metadata`) — wipe embedded metadata.
3. **Flatten forms** (`#flatten`) — freeze any annotation comments into static art.

## 5. Thesis & chapter assembly

- **Merge** (`#merge`) — concatenate title page, chapters, appendices, references.
- **Split** (`#split`) — isolate supplementary tables/figures for separate upload.
- **Page numbering** (`#pagenum`) — continuous "Page X of Y" across combined sections.
- **Bookmarks** (`#bookmarks`) — hierarchical navigation across chapters.
- **New:** bundle the whole thesis folder as a password-protected ZIP with `/create` before
  emailing it to your committee.

## 6. Eye-friendly reading & eco printing

- **Dark mode invert** (`#invert`) — comfortable low-light reading.
- **Grayscale/B&W** (`#bw`) — save printer ink.
- **N-up handouts** (`#2in1`, `#3in1`) — compact, eco-friendly study packs.

## 7. Research notes to PDF (`/txt2pdf`)

1. Run `/txt2pdf`.
2. The TextCraft wizard sets headers, fonts, colors, backgrounds.
3. Full RTL support (Arabic, Persian, Hebrew, Urdu) via native bi-directional reshaping.

## 8. Bulk archive handling for literature reviews (new in this merge)

If a mirror or a colleague sends you a ZIP/RAR/7z full of papers:

1. Send it to the bot (or reply with `/unzip`).
2. Choose **Document Format** (keeps original filenames and quality — important for citation).
3. Use **Select Files** → filter by "PDFs" if the archive is mixed-content.
4. Extracted PDFs get an **"Open in PDF Tools"** follow-up button, so you can OCR or redact them
   immediately without re-uploading.

<div align="center">

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](../README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>
