## What changed

<!-- One or two sentences. -->

## Why

<!-- Link the issue or describe the user-visible problem. -->

## How tested

- [ ] `python -m py_compile scripts/wx_scrape.py scripts/finish_scrape.py`
- [ ] `bash -n scripts/wx_login.sh`
- [ ] Manual login + scrape (describe account size and result)
- [ ] Docs only

## Checklist

- [ ] No `wx_cookies.txt`, `wx_status.txt`, `wx_state.json`, QR image, `articles/`
      or real article text is included.
- [ ] No hardcoded personal path; uses `WORKDIR`, `TCB`, `AB`, `INDEX_TITLE`.
- [ ] `CHANGELOG.md` updated for user-visible behaviour.
- [ ] Docs updated if a command, variable or output changed.
- [ ] Runtime remains Python stdlib only.
