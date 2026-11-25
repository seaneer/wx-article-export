# Contributing

Thanks for helping improve `wx-article-export`.

## Scope

This project is a single-purpose skill: export **published** articles from one
WeChat Official Account into local Markdown. PRs that add drafts, media-asset
download, scheduled cloud jobs or unrelated scraping targets are out of scope.

Good candidates:

- login reliability on different shells;
- HTML→Markdown edge cases;
- better failure reporting;
- documentation and agent prompts;
- tests that do not require a real account.

## Development setup

```bash
git clone https://github.com/seaneer/wx-article-export.git
cd wx-article-export
python -m py_compile scripts/wx_scrape.py scripts/finish_scrape.py
bash -n scripts/wx_login.sh
```

There is no third-party Python dependency. Do not add one unless it removes a
real blocker and is discussed in an issue first.

## Manual test before a PR

A real end-to-end test needs your own account and CloudBase environment:

1. run `wx_login.sh` and scan the QR code;
2. copy `wx_cookies.txt` / `wx_status.txt` into `scripts/`;
3. run `wx_scrape.py`;
4. run `finish_scrape.py`;
5. verify file count, non-empty bodies and `index.md` with the checklist in
   `docs/USAGE.md`.

State clearly in the PR which steps you ran and which you could not run.

## PR rules

- One logical change per PR; keep refactors separate.
- Preserve the stdlib-only runtime.
- Never commit `wx_cookies.txt`, `wx_status.txt`, `wx_state.json`, QR images,
  `articles/`, real article text, account names, backend screenshots or tokens.
- Do not hardcode personal paths. Use `WORKDIR`, `TCB`, `AB`, `INDEX_TITLE`
  environment variables or `$HOME`.
- Update `CHANGELOG.md` for user-visible behaviour.
- Update docs when you change a command, variable or output format.

## Commit messages

Use a short imperative subject, for example:

```text
fix: rebuild index with INDEX_TITLE
docs: add Codex CLI prompt
```

## Reporting bugs

Use the issue template. Include OS, Python version, the failing step and redacted
error text. Do not attach session files or screenshots of the backend.
