# downloader/ package - unified URL / cloud-link / LibGen downloader (rule C13)
# NOTE: fetcher.py is now the ONE URL dispatcher (Phase 2, rule C13 - see
# MERGE_REPORT.md section 8.2). webnab.py no longer registers its own
# filters.text message handler; its Telegram-link / Google-Drive / pdfkit
# pipeline is called as a plain function (handle_telegram_or_pdf_link) from
# fetcher.unified_url_handler.
