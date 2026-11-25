# Security policy

## What this tool touches

- It uses a logged-in **web session** to call the Official Account backend and
  read published article pages. It does not modify articles, drafts or account
  settings.
- Session cookies are written to `wx_cookies.txt` and status to `wx_status.txt`
  in the work directory. Both are gitignored.
- The login QR page and QR image are uploaded to **the user's own CloudBase
  static hosting**. No article content or cookie is uploaded.
- Article Markdown is written locally. Images are not downloaded; Markdown keeps
  the original WeChat image URLs.
- There is no telemetry, no analytics and no third-party service.

## Treat these as secrets

- `wx_cookies.txt`
- `wx_status.txt`
- `wx_state.json`
- `wx_qr.png`, `wx_login.log`
- `articles/` when the account is private

A cookie grants access to the backend with the same privileges as the logged-in
user. Never paste it into an issue, a chat, a screenshot or a public repository.

## Reporting a vulnerability

Open a **private security advisory** on GitHub:

<https://github.com/seaneer/wx-article-export/security/advisories/new>

Please do not file a public issue for:

- cookie or token leakage;
- a path that uploads local files to an unintended destination;
- command injection through environment variables or filenames;
- bypass of the "published only / own account only" boundary.

Include reproduction steps and the affected version. We aim to acknowledge within
72 hours.

## Hardening checklist for users

- Keep `~/wxjob` on an encrypted volume if the machine is shared.
- Delete `wx_cookies.txt` and `wx_status.txt` when you no longer need them.
- Do not put the work directory inside a Git repository, or verify `.gitignore`
  first.
- Review `git status` before every push; `articles/` must not be staged.
- Use a dedicated CloudBase environment for the QR page if possible.
- Revoke the WeChat web session from the phone when you finish a one-off export.

## Supported scope

This is a local, single-user tool. It is not a multi-tenant service and does not
claim to protect against a compromised local machine.
