# WeChat Article Export

<p align="center">
  <img src="assets/cover.jpg" width="860" alt="WeChat Article Export">
</p>

<p align="center">
  <strong>Export every published WeChat Official Account article to local Markdown.</strong><br>
  One skill directory. Any agent that can read files and run shell commands.<br>
  No API approval. No third-party Python packages.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#agent-access">Agent access</a> ·
  <a href="docs/README.md">Docs</a> ·
  <a href="README.zh-CN.md">中文</a> ·
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

<p align="center">
  <a href="https://github.com/seaneer/wx-article-export/actions/workflows/ci.yml"><img src="https://github.com/seaneer/wx-article-export/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c55e" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-3776ab" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-0ea5e9" alt="Platform">
  <img src="https://img.shields.io/badge/dependencies-stdlib--only-16a34a" alt="stdlib only">
  <img src="https://img.shields.io/badge/status-beta-f59e0b" alt="Status: beta">
</p>

```mermaid
flowchart LR
  P["WeChat Official Account<br/>published articles"] -->|appmsgpublish list| S["wx_scrape.py<br/>enumerate + extract"]
  S --> M["articles/<br/>NNN_title.md + index.md"]
  Q["CloudBase static hosting<br/>QR page"] -.->|scan to log in| L["wx_login.sh<br/>web session cookie"]
  L --> S
  M --> A["Your agent<br/>search / summarize / RAG"]
```

<sub>Architecture is rendered from Markdown (Mermaid), so it does not depend on an image CDN.</sub>

## Why this exists

I have changed laptops a few times. Some drafts and published articles were never
archived locally. When I needed an old piece, the only reliable copy was the
WeChat Official Account backend — page after page, with formatting that does not
survive copy-paste.

This skill turns that backend history into plain Markdown files with a stable
index, so it can live in a Git repo, an Obsidian vault, or a RAG pipeline.

## What it does

- Exports **all published articles** of one Official Account.
- Writes `NNN_title.md` in publish-time order and an `index.md` with date, title,
  digest and file link.
- Expands multi-article publishes into separate files.
- Skips deleted entries.
- Falls back to the publish-record cover for image-only posts.
- Re-runs idempotently: compares original URLs, fills only missing or failed
  articles.
- Uses only the Python standard library — no `requests`, no `beautifulsoup4`.

## Requirements

| Role | Requirements |
| --- | --- |
| Runtime | Python 3.9+ |
| Login page | A CloudBase environment with static hosting enabled; `tcb` CLI authenticated |
| Browser | `agent-browser` available |
| Account | Your own WeChat Official Account; a personal unverified subscription account is supported |
| Network | CloudBase domain reachable from a mainland China phone; `tcb` may use a proxy, `agent-browser` must not |

## Install

```bash
git clone https://github.com/seaneer/wx-article-export.git
mkdir -p ~/.workbuddy/skills
cp -r wx-article-export ~/.workbuddy/skills/
```

The repository is a skill directory, not a pip package. You can also keep it
anywhere and call `scripts/` by absolute path.

## Use

### 1. Scan the QR code

```bash
mkdir -p ~/wxjob && cd ~/wxjob

WORKDIR=~/wxjob \
TCB_ENV=<your-cloudbase-env-id> \
CLOUD_DOMAIN=<env-id>-<app-id>.tcloudbaseapp.com \
bash ~/.workbuddy/skills/wx-article-export/scripts/wx_login.sh
```

Open the printed CloudBase URL on your phone, long-press the QR code, and confirm
in WeChat. Success means `~/wxjob/wx_status.txt` contains `LOGGED_IN` and
`wx_cookies.txt` exists.

### 2. Copy the session files to the scraper

The login script writes to `WORKDIR`; the scraper reads from `scripts/`.

```bash
cp ~/wxjob/wx_cookies.txt ~/wxjob/wx_status.txt \
   ~/.workbuddy/skills/wx-article-export/scripts/
```

### 3. Scrape, then finish

```bash
cd ~/.workbuddy/skills/wx-article-export/scripts
python wx_scrape.py
python finish_scrape.py
```

Output lands in `scripts/articles/`. A full export takes roughly 3.5 seconds per
article. For large accounts, run it as a background task and do not redirect
stdout in sandboxed shells.

Set `INDEX_TITLE` to control the generated index heading:

```bash
INDEX_TITLE="My Account" python wx_scrape.py
```

## Agent access

The skill is deliberately agent-neutral. Point any file-reading agent at this
directory and tell it to read `SKILL.md` first.

### WorkBuddy

```text
Use the wx-article-export skill to export all published articles from my
Official Account to Markdown, write them to ~/wxjob/articles, and rebuild
index.md.
```

### Claude Code / Codex CLI / Cursor

```text
Read SKILL.md and references/api-and-pitfalls.md in this repository first.
Then follow SKILL.md's quick start exactly:
1) run wx_login.sh and give me the CloudBase QR page URL;
2) after I confirm LOGGED_IN, copy wx_cookies.txt and wx_status.txt to scripts/;
3) run wx_scrape.py, then finish_scrape.py.
Do not modify the scripts. Do not upload cookies. Read docs/TROUBLESHOOTING.md
before retrying any failure.
```

More copy-paste prompts: [docs/AGENTS.md](docs/AGENTS.md) and
[docs/PROMPTS.md](docs/PROMPTS.md).

## What it does not do

- Drafts, media-library assets and temporary links are out of scope.
- Images are not downloaded; Markdown keeps the original WeChat image URLs.
- Complex layouts (cards, interactive components, custom SVG) are reduced to
  text. Review heavily designed posts manually.
- Cookies expire after a few hours. This is not a long-running service.
- It only exports your own account. Exporting someone else's account requires
  their authorization and must follow platform rules.

## Security and privacy

- `wx_cookies.txt`, `wx_status.txt`, `wx_state.json`, QR images and `articles/`
  are gitignored. Never commit them.
- The QR page is uploaded to your own CloudBase static hosting. No article
  content is uploaded.
- The tool reads public article pages with the logged-in session; it does not
  change anything in the backend.
- See [SECURITY.md](SECURITY.md) and [PRIVACY.md](PRIVACY.md).

## Repository layout

```text
.
├── SKILL.md                     # agent-facing instructions
├── references/
│   └── api-and-pitfalls.md      # endpoint shape and field notes
├── scripts/
│   ├── wx_login.sh              # CloudBase QR rotation login
│   ├── wx_scrape.py             # enumerate + extract + Markdown
│   ├── finish_scrape.py         # fill gaps + rebuild index
│   └── index_domestic.html      # QR display page
├── docs/
│   ├── INSTALL.md
│   ├── USAGE.md
│   ├── AGENTS.md
│   ├── PROMPTS.md
│   ├── TROUBLESHOOTING.md
│   └── ARCHITECTURE.md
└── .github/                     # CI, issue and PR templates
```

## Contributing

Issues and PRs are welcome. Please do not attach cookies, QR codes, account IDs,
real article exports or screenshots of the backend. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
