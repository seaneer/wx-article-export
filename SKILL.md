---
name: wx-article-export
description: 导出微信公众号全部已发布历史文章为本地 Markdown（含索引）。适用于“导出/抓取/同步公众号历史文章”“公众号文章转 Markdown”“接入知识库”等场景。核心链路：CloudBase 静态托管国内通道扫码登录 → appmsgpublish 发表记录接口分页枚举 → 公开页正文提取 → HTML 转 Markdown（多图文展开、封面兜底、正文体检）。
license: MIT
---

# 微信公众号历史文章导出（Markdown）

## 这个 Skill 做什么

把一个公众号的**全部已发布文章**抓取为本地 Markdown：

- `NNN_标题.md`，按发布时间正序编号；
- `index.md`，索引里带日期、标题、摘要和文件链接；
- 一次群发里的多图文会展开成多篇；
- 已删除文章跳过；纯图片帖用发布记录封面兜底；
- 重复运行按原文 URL 去重，只补新增和失败篇；
- 纯 Python 标准库实现，无第三方运行时依赖。

**只导出已发布文章，不导出草稿。** 正文图片保留微信图床链接，不做本地图片归档。

## 前置条件

1. 一个开通了静态托管的 CloudBase 环境，`tcb` CLI 已认证；
2. `agent-browser` 可用；
3. Python 3.9+（只用标准库）；
4. 一个工作目录，用来放 cookie、状态文件和导出结果。

CloudBase 的作用只是托管登录二维码页面。境外隧道二维码在大陆手机上经常超时，改用 CloudBase 静态托管更稳。

## 快速开始

### 1. 安装

```bash
mkdir -p ~/.workbuddy/skills
cp -r /path/to/wx-article-export ~/.workbuddy/skills/
```

不使用 WorkBuddy 也可以直接把仓库放在任意目录，脚本按自身位置定位文件。

### 2. 扫码登录

```bash
mkdir -p ~/wxjob && cd ~/wxjob

WORKDIR=~/wxjob \
TCB_ENV=<你的 CloudBase envId> \
CLOUD_DOMAIN=<envId>-<appId>.tcloudbaseapp.com \
bash ~/.workbuddy/skills/wx-article-export/scripts/wx_login.sh
```

脚本会输出一个 CloudBase 展示页地址。手机打开页面，长按二维码，识别图中二维码，微信确认登录。

成功标志：`~/wxjob/wx_status.txt` 出现 `LOGGED_IN`，并生成 `wx_cookies.txt`。

**注意路径：** 登录脚本把 cookie 写到 `WORKDIR`，抓取脚本从 `scripts/` 目录读 cookie。登录成功后复制一次：

```bash
cp ~/wxjob/wx_cookies.txt ~/wxjob/wx_status.txt \
   ~/.workbuddy/skills/wx-article-export/scripts/
```

### 3. 抓取

```bash
cd ~/.workbuddy/skills/wx-article-export/scripts
python wx_scrape.py
```

导出结果在 `scripts/articles/`。文章多时放后台跑，实测约 3.5 秒一篇。后台任务不要用 shell 重定向，stdout 用任务工具捕获。

### 4. 验收和补漏

```bash
cd ~/.workbuddy/skills/wx-article-export/scripts
python finish_scrape.py
```

验收三项：

- 文件数等于展开后的文章总数；
- 每篇 `---` 之后的中文字符数最少大于 0，平均在千字量级；
- `index.md` 每行都有日期、标题和文件链接。

## 在不同 Agent 里怎么用

### WorkBuddy

把目录放到 `~/.workbuddy/skills/wx-article-export`，然后直接说：

```text
使用 wx-article-export 技能，把我公众号已发布的历史文章全部导出为 Markdown，
输出到 ~/wxjob/articles，并生成 index.md。
```

Agent 会读取本 Skill，按登录、抓取、验收三步执行。

### Claude Code / Codex CLI / Cursor 等能读文件的 Agent

把仓库放到本地任意目录，给 Agent 一个明确指令：

```text
请先完整读取当前目录的 SKILL.md 和 references/api-and-pitfalls.md，
然后严格按 SKILL.md 的“快速开始”执行：
1) 用 wx_login.sh 生成 CloudBase 扫码页，等我扫码登录；
2) 登录成功后把 cookie/status 复制到 scripts/；
3) 运行 wx_scrape.py，最后运行 finish_scrape.py 补漏并重建 index.md。
不要修改脚本，不要上传 cookie。遇到错误先读 docs/TROUBLESHOOTING.md。
```

### 通用 Agent 提示词模板

```text
你是一个执行型 Agent。任务：导出我的微信公众号已发布历史文章为本地 Markdown。

已知条件：
- 仓库路径：<REPO_PATH>
- 工作目录：<WORKDIR>
- CloudBase envId：<TCB_ENV>
- CloudBase 域名：<CLOUD_DOMAIN>
- 索引标题：<INDEX_TITLE>

执行要求：
1. 先读 <REPO_PATH>/SKILL.md 和 references/api-and-pitfalls.md；
2. 按 SKILL.md 的 Step 1 启动扫码登录，把展示页地址发给我，等我确认登录；
3. 登录成功后检查 wx_status.txt 是否包含 LOGGED_IN；
4. 把 wx_cookies.txt、wx_status.txt 复制到 scripts/；
5. 运行 wx_scrape.py，再运行 finish_scrape.py；
6. 按 SKILL.md 的验收清单检查文件数、正文长度和 index.md；
7. 任何步骤失败，先读 docs/TROUBLESHOOTING.md，不要猜测，不要上传 cookie。
```

### 不想让 Agent 操作浏览器

只让 Agent 做本地部分：

```text
不要操作浏览器。我已经手动完成扫码登录，cookie 和 status 已放在 <WORKDIR>。
请读取 SKILL.md，检查 cookie/status，然后运行 wx_scrape.py 和 finish_scrape.py，
最后按验收清单汇报结果。
```

## 提示词里的关键约束

- **不要让 Agent 把 cookie、二维码、AppSecret 发到聊天里。**
- **不要让 Agent 把 `wx_cookies.txt`、`wx_status.txt`、`articles/` 提交到 Git。**
- **不要用 shell 重定向跑后台任务。** 沙箱里可能静默失败。
- **不要用 `rm -rf` 清目录。** 用 `python -c "import shutil; shutil.rmtree('articles', ignore_errors=True)"`。
- **agent-browser 要去代理**，`tcb` 上传保留代理。
- **只导自己的公众号。** 抓别人的文章先确认授权和平台规则。

## Resources

- `scripts/wx_login.sh`：CloudBase 二维码轮转登录；
- `scripts/index_domestic.html`：二维码展示页，防缓存自动刷新；
- `scripts/wx_scrape.py`：发表记录枚举、正文提取、HTML→Markdown；
- `scripts/finish_scrape.py`：补抓缺失/失败篇并重建索引；
- `references/api-and-pitfalls.md`：接口结构、字段说明和沙箱踩坑；
- `docs/`：安装、使用、Agent 提示词、排障和架构说明。
