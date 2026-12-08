# downloader/ package - unified URL / cloud-link / LibGen downloader (rule C13)
# NOTE (Phase 2 TODO): fetcher.py (ZIP BOT cloud hosts) and webnab.py (PDF BOT
# URL/Google-Drive-to-PDF) both currently react to any text message containing
# an http(s) link. They are functionally complementary today (webnab targets
# Telegram message links + generic web pages; fetcher targets direct/cloud
# file links) but should be merged into ONE dispatcher that inspects the URL
# once and routes it, to fully satisfy rule C13. Tracked in MERGE_REPORT.md.
