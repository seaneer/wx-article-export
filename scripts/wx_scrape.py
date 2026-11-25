#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch all PUBLISHED articles of the WeChat official account (订阅号) via the
logged-in MP web session, then save each as Markdown.

Uses the NEW publish-record endpoint (legacy appmsg_list returns empty for
personal subscription accounts):
  https://mp.weixin.qq.com/cgi-bin/appmsgpublish?sub=list&begin=0&count=10&token=...&lang=zh_CN&f=json
Response: publish_page (JSON-string) -> publish_list[] -> publish_info (JSON-string)
          -> sent_info.time (publish ts) + appmsg_info[] (title/content_url/digest)

Requires: wx_cookies.txt + wx_status.txt (contains token=...)
"""
import os, sys, re, json, time, html, urllib.request, urllib.error
from html.parser import HTMLParser

BASE = os.path.dirname(os.path.abspath(__file__))
COOKIE_FILE = os.path.join(BASE, "wx_cookies.txt")
STATUS_FILE = os.path.join(BASE, "wx_status.txt")
OUTDIR = os.path.join(BASE, "articles")
INDEX_TITLE = os.environ.get("INDEX_TITLE", "公众号历史文章")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

def get_token():
    try:
        s = open(STATUS_FILE, encoding="utf-8").read()
        m = re.search(r"[?&]token=(\d+)", s)
        if m:
            return m.group(1)
    except Exception:
        pass
    return ""

def get_cookie():
    try:
        lines = open(COOKIE_FILE, encoding="utf-8").read().splitlines()
        return "; ".join(ln.strip() for ln in lines if ln.strip() and "=" in ln)
    except Exception as e:
        print("cookie read err:", e)
        return ""

TOKEN = get_token()
COOKIE = get_cookie()

def fetch(url, is_json=True, referer="https://mp.weixin.qq.com/"):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Referer", referer)
    if COOKIE:
        req.add_header("Cookie", COOKIE)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        data = e.read().decode("utf-8", "ignore")
    except Exception as e:
        print("fetch err:", e, url[:80])
        return None
    if is_json:
        try:
            return json.loads(data)
        except Exception:
            return {"_raw": data[:500]}
    return data

# ---------- list all published articles via appmsgpublish ----------
def list_published():
    """Return flat list of article dicts sorted by publish time ascending."""
    arts = []
    begin, COUNT, pages = 0, 10, 0
    while True:
        url = ("https://mp.weixin.qq.com/cgi-bin/appmsgpublish?sub=list"
               "&begin=%d&count=%d&token=%s&lang=zh_CN&f=json" % (begin, COUNT, TOKEN))
        j = fetch(url)
        if not j or j.get("base_resp", {}).get("ret") != 0:
            print("publish list err at begin=%d:" % begin, str(j)[:200])
            break
        try:
            page = json.loads(j.get("publish_page") or "{}")
        except Exception:
            print("publish_page parse err at begin=%d" % begin)
            break
        plist = page.get("publish_list", [])
        for it in plist:
            try:
                pi = json.loads(it.get("publish_info") or "{}")
            except Exception:
                continue
            ts = (pi.get("sent_info") or {}).get("time", 0)
            for m in pi.get("appmsg_info", []):
                if m.get("is_deleted"):
                    continue
                cu = m.get("content_url") or ""
                if not cu:
                    continue
                arts.append({
                    "title": (m.get("title") or "").strip(),
                    "url": cu,
                    "digest": m.get("digest") or "",
                    "time": int(ts or 0),
                    "cover": m.get("cover") or "",
                    "appmsgid": m.get("appmsgid"),
                    "itemidx": m.get("itemidx"),
                })
        pages += 1
        print("page %d (begin=%d): +%d msgs, total flat=%d, total_count=%s"
              % (pages, begin, len(plist), len(arts), page.get("total_count")))
        if len(plist) < COUNT or pages >= 30:
            break
        begin += COUNT
        time.sleep(1)
    # dedupe by url, sort by publish time ascending
    seen, uniq = set(), []
    for a in arts:
        if a["url"] in seen:
            continue
        seen.add(a["url"])
        uniq.append(a)
    uniq.sort(key=lambda x: (x["time"], x.get("appmsgid") or 0, x.get("itemidx") or 0))
    return uniq

# ---------- minimal HTML -> Markdown ----------
class MD(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.buf = []
        self.bold = 0
        self.ital = 0
        self.code = 0
        self.pre = False
        self.in_a = False
        self.a_href = ""
        self.li_stack = []

    def _flush(self):
        t = "".join(self.buf)
        self.buf = [t]

    def _emit(self, s):
        # 把缓冲区里累积的文本先写进输出，再写结构标记（修复文本丢失 bug）
        t = "".join(self.buf)
        self.buf = []
        if t:
            self.out.append(t)
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("p", "section", "div", "article", "blockquote"):
            self._emit("\n\n")
        elif tag in ("h1", "h2", "h3", "h4"):
            self._emit("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "br":
            self._emit("\n")
        elif tag in ("strong", "b"):
            self.bold += 1; self.buf.append("**")
        elif tag in ("em", "i"):
            self.ital += 1; self.buf.append("*")
        elif tag == "code":
            self.code += 1; self.buf.append("`")
        elif tag == "pre":
            self.pre = True; self._emit("\n```\n")
        elif tag == "ul":
            self.li_stack.append("ul")
        elif tag == "ol":
            self.li_stack.append("ol")
        elif tag == "li":
            self._flush()
            ind = "  " * max(0, len(self.li_stack) - 1)
            if self.li_stack and self.li_stack[-1] == "ol":
                self.out.append("\n" + ind + "1. ")
            else:
                self.out.append("\n" + ind + "- ")
        elif tag == "a":
            self.in_a = True; self.a_href = a.get("href", "")
            self.buf.append("[")
        elif tag == "img":
            src = a.get("data-src") or a.get("src") or ""
            if src:
                self._emit("\n\n![image](" + src + ")\n\n")
        elif tag == "hr":
            self._emit("\n\n---\n\n")
        elif tag == "table":
            self._emit("\n")

    def handle_endtag(self, tag):
        if tag in ("strong", "b"):
            if self.bold: self.bold -= 1; self.buf.append("**")
        elif tag in ("em", "i"):
            if self.ital: self.ital -= 1; self.buf.append("*")
        elif tag == "code":
            if self.code: self.code -= 1; self.buf.append("`")
        elif tag == "pre":
            self.pre = False; self._emit("\n```\n")
        elif tag in ("p", "section", "div", "article", "blockquote"):
            self._emit("\n\n")
        elif tag in ("h1", "h2", "h3", "h4"):
            self._emit("\n\n")
        elif tag == "ul":
            if self.li_stack and self.li_stack[-1] == "ul": self.li_stack.pop()
        elif tag == "ol":
            if self.li_stack and self.li_stack[-1] == "ol": self.li_stack.pop()
        elif tag == "a":
            if self.in_a:
                self.in_a = False
                self.buf.append("](" + self.a_href + ")")

    def handle_data(self, data):
        if self.pre:
            self.out.append(data)
        else:
            t = re.sub(r"\s+", " ", data)
            if t:
                self.buf.append(t)

    def get_md(self):
        t = "".join(self.buf)
        self.buf = []
        if t:
            self.out.append(t)
        s = "".join(self.out)
        s = re.sub(r"\n{3,}", "\n\n", s)
        return s.strip() + "\n"

def html_to_md(htm):
    if not htm:
        return ""
    p = MD()
    try:
        p.feed(htm)
    except Exception as e:
        return "[parse error: %s]\n%s" % (e, htm[:1000])
    return p.get_md()

def extract_js_content(htm):
    """Extract full balanced <div id=js_content>...</div> block (nested-safe)."""
    m = re.search(r'<div[^>]*\bid=["\']js_content["\'][^>]*>', htm)
    if not m:
        return htm
    start = m.end()
    depth = 1
    for tag in re.finditer(r'<(/?)div\b[^>]*>', htm[start:]):
        if tag.group(1) == "/":
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return htm[start:start + tag.start()]
    return htm[start:]

def main():
    if not TOKEN:
        print("NO TOKEN — not logged in yet.")
        sys.exit(2)
    if not COOKIE:
        print("NO COOKIE")
        sys.exit(2)
    os.makedirs(OUTDIR, exist_ok=True)

    print("listing published articles (appmsgpublish) ...")
    items = list_published()
    print("total articles to fetch:", len(items))

    index_rows = []
    ok = 0
    for seq, it in enumerate(items, 1):
        title = it["title"] or ("article_%s_%s" % (it.get("appmsgid"), it.get("itemidx")))
        ctime = time.strftime("%Y-%m-%d", time.localtime(it["time"])) if it["time"] else ""
        link = it["url"]
        htm = fetch(link, is_json=False, referer=link)
        content_md = html_to_md(extract_js_content(htm)) if htm else ""
        if not re.sub(r"!\[image\]\([^)]*\)|\s", "", content_md).strip():
            # 正文无有效文字：图片消息型文章用封面图兜底
            if it.get("cover"):
                content_md = "![封面](%s)\n\n_(图片消息型文章，正文为海报图)_" % it["cover"]
            else:
                content_md = "_(正文获取失败，请访问原文：%s)_" % link
        safe = re.sub(r'[\\/:*?"<>|\s]+', "_", title)[:60] or "untitled"
        fname = "%03d_%s.md" % (seq, safe)
        path = os.path.join(OUTDIR, fname)
        n = 2
        while os.path.exists(path):
            fname = "%03d_%s_%d.md" % (seq, safe, n)
            path = os.path.join(OUTDIR, fname)
            n += 1
        with open(path, "w", encoding="utf-8") as f:
            f.write("# %s\n\n" % title)
            if ctime: f.write("**发布：** %s  \n" % ctime)
            if it["digest"]: f.write("**摘要：** %s  \n" % it["digest"])
            f.write("**原文：** %s  \n\n" % link)
            f.write("---\n\n")
            f.write(content_md)
        index_rows.append("- %s [%s](%s)%s" % (ctime, title, fname, " — " + it["digest"][:40] if it["digest"] else ""))
        ok += 1
        print("saved %3d/%d:" % (seq, len(items)), title[:36], "->", fname)
        time.sleep(1.0)

    with open(os.path.join(OUTDIR, "index.md"), "w", encoding="utf-8") as f:
        f.write("# %s — 历史文章索引\n\n" % INDEX_TITLE)
        f.write("共 %d 篇（已发布，按时间正序）\n\n" % ok)
        f.write("\n".join(index_rows) + "\n")
    print("DONE. %d articles saved to %s" % (ok, OUTDIR))

if __name__ == "__main__":
    main()
