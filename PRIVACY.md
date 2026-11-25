# Privacy

## Local-first

`wx-article-export` runs on your machine. The only outputs are files under the
working directory and `scripts/articles/`. There is no server operated by the
project.

## Data flow

| Data | Destination | Purpose |
| --- | --- | --- |
| Login QR image | Your CloudBase static hosting | Scan with a phone |
| QR display HTML | Your CloudBase static hosting | Render the QR page |
| Web session cookie | Local `wx_cookies.txt` | Call the backend |
| Login status | Local `wx_status.txt` | Determine when to scrape |
| Article HTML | Local memory / Markdown | Convert to Markdown |
| Article Markdown | Local `articles/` | Your archive |

Nothing is sent to the maintainer or to any analytics service.

## Third parties

- **WeChat / Tencent**: the source of the articles and the login session.
- **CloudBase / Tencent Cloud**: hosts the QR page in your own environment.

Their terms and privacy policies apply to those interactions.

## What is stored

- Article title, publish time, digest, body text and original image URLs.
- A local index pointing at Markdown files.
- A short-lived session cookie.

## Deletion

Remove the work directory and `scripts/articles/`:

```bash
python -c "import shutil; shutil.rmtree('articles', ignore_errors=True)"
rm -f wx_cookies.txt wx_status.txt wx_state.json wx_qr.png wx_login.log
```

The tool keeps no remote copy. If you deployed the QR page, remove it from your
CloudBase static hosting as well.

## Children and sensitive content

The tool exports the account owner's own published articles. It does not collect
data from other accounts, contact lists, chat messages or private user profiles.
