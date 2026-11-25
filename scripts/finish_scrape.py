#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Finish scrape: fetch missing/failed articles, rebuild index.md."""
import os, re, time
import wx_scrape as ws

items = ws.list_published()
print("expected total:", len(items))

OUT = ws.OUTDIR
# map existing files -> original url
url2file = {}
for fn in sorted(os.listdir(OUT)):
    if not fn.endswith(".md") or fn == "index.md":
        continue
    try:
        txt = open(os.path.join(OUT, fn), encoding="utf-8").read()
    except Exception:
        continue
    m = re.search(r"\*\*原文：\*\*\s*(\S+)", txt)
    if m:
        url2file[m.group(1)] = fn

missing, failed = [], []
for it in items:
    fn = url2file.get(it["url"])
    if not fn:
        missing.append(it)
    elif "正文获取失败" in open(os.path.join(OUT, fn), encoding="utf-8").read():
        failed.append(it)
print("missing:", len(missing), "failed:", len(failed))

def save(it, seq, fname=None):
    htm = ws.fetch(it["url"], is_json=False, referer=it["url"])
    md = ws.html_to_md(ws.extract_js_content(htm)) if htm else ""
    if not md.strip():
        md = "_(正文获取失败，请访问原文：%s)_" % it["url"]
        return None
    title = it["title"] or "untitled"
    ctime = time.strftime("%Y-%m-%d", time.localtime(it["time"])) if it["time"] else ""
    safe = re.sub(r'[\\/:*?"<>|\s]+', "_", title)[:60] or "untitled"
    if not fname:
        fname = "%03d_%s.md" % (seq, safe)
    path = os.path.join(OUT, fname)
    n = 2
    while os.path.exists(path) and fname is None:
        fname = "%03d_%s_%d.md" % (seq, safe, n)
        path = os.path.join(OUT, fname)
        n += 1
    with open(path, "w", encoding="utf-8") as f:
        f.write("# %s\n\n" % title)
        if ctime: f.write("**发布：** %s  \n" % ctime)
        if it["digest"]: f.write("**摘要：** %s  \n" % it["digest"])
        f.write("**原文：** %s  \n\n" % it["url"])
        f.write("---\n\n")
        f.write(md)
    url2file[it["url"]] = fname
    print("saved:", fname)
    return fname

for seq, it in enumerate(items, 1):
    if it in missing or it in failed:
        old = url2file.get(it["url"]) if it in failed else None
        r = save(it, seq, old)
        time.sleep(1.0)

# rebuild index
rows, ok = [], 0
for seq, it in enumerate(items, 1):
    fn = url2file.get(it["url"])
    if not fn:
        rows.append("- %s [⚠缺失] %s" % (seq, it["title"]))
        continue
    ctime = time.strftime("%Y-%m-%d", time.localtime(it["time"])) if it["time"] else ""
    rows.append("- %s [%s](%s)%s" % (ctime, it["title"], fn,
                 " — " + it["digest"][:40] if it["digest"] else ""))
    ok += 1
with open(os.path.join(OUT, "index.md"), "w", encoding="utf-8") as f:
    f.write("# %s — 历史文章索引\n\n" % ws.INDEX_TITLE)
    f.write("共 %d 篇（已发布，按时间正序）\n\n" % ok)
    f.write("\n".join(rows) + "\n")
print("DONE. index.md rebuilt: %d articles" % ok)
