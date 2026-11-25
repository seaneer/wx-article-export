# Changelog

## 0.1.0 — 2026-11-25

First public release.

### Added

- `wx-article-export` skill for exporting all published WeChat Official Account
  articles to Markdown.
- CloudBase static-hosting QR login flow with 15-second QR rotation.
- Paged enumeration of published articles, including multi-article publishes.
- Public-page body extraction from `#js_content` with balanced-div scanning.
- Stdlib-only HTML→Markdown converter.
- `index.md` generation with date, title, digest and file link.
- `finish_scrape.py` for filling missing/failed articles and rebuilding the index.
- Incremental runs: URL-based deduplication, retry only missing articles.
- `INDEX_TITLE` environment variable for the index heading.
- Agent-neutral documentation and copy-paste prompts for WorkBuddy, Claude Code,
  Codex CLI, Cursor and generic shell agents.
- CI that checks Python syntax, shell syntax and accidental secret files.
- MIT license, contribution guide, security and privacy policies.
