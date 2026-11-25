# 使用

## 完整流程

```bash
# 0. 工作目录
mkdir -p ~/wxjob && cd ~/wxjob

# 1. 扫码登录
WORKDIR=~/wxjob \
TCB_ENV=<envId> \
CLOUD_DOMAIN=<envId>-<appId>.tcloudbaseapp.com \
bash ~/.workbuddy/skills/wx-article-export/scripts/wx_login.sh

# 2. 确认登录
grep -q LOGGED_IN ~/wxjob/wx_status.txt && echo OK

# 3. 复制会话
cp ~/wxjob/wx_cookies.txt ~/wxjob/wx_status.txt \
   ~/.workbuddy/skills/wx-article-export/scripts/

# 4. 抓取
cd ~/.workbuddy/skills/wx-article-export/scripts
python wx_scrape.py

# 5. 补漏 + 重建索引
python finish_scrape.py
```

## 登录脚本做了什么

`wx_login.sh` 会：

1. 在 `WORKDIR` 启动 `agent-browser` 会话（固定 session 名 `wxlogin`）；
2. 打开公众号后台登录页；
3. 每 15 秒截图一次，写到 `wx_qr.png`；
4. 用 `tcb hosting deploy` 把 `index_domestic.html` 和二维码上传到 CloudBase；
5. 轮询页面上的 `data_ticket` / 登录状态；
6. 登录成功后把 cookie 写成 Netscape 格式的 `wx_cookies.txt`，状态写成 `wx_status.txt`。

CloudBase 页面地址会在 stdout 打印。手机和电脑不必在同一网络。

## 环境变量

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `WORKDIR` | 否 | 登录产物目录，默认当前目录 |
| `TCB_ENV` | 是 | CloudBase 环境 ID |
| `CLOUD_DOMAIN` | 是 | CloudBase 默认域名 |
| `TCB` | 否 | `tcb` 可执行文件路径，默认自动探测 |
| `AB` | 否 | `agent-browser` 路径，默认自动探测 |
| `INDEX_TITLE` | 否 | 索引标题，默认“公众号历史文章” |

## 输出格式

```text
articles/
├── 001_第一篇.md
├── 002_第二篇.md
└── index.md
```

每篇 Markdown 的结构：

```markdown
# 标题

> 公众号：<账号名> · 发布于 2025-01-01 12:00

---

正文……
```

`index.md` 每行一篇：

```markdown
- 2025-01-01 · [标题](001_标题.md) — 摘要
```

## 增量与幂等

`wx_scrape.py` 每次都会重新枚举发表记录，但按原文 URL 与已有文件比对：

- 已存在的文章跳过；
- 新增文章补抓；
- 上次失败的文章重试；
- 最后重建 `index.md`。

所以日常更新直接再跑一次即可，不需要删目录。

## 只重建索引

```bash
python finish_scrape.py
```

`finish_scrape.py` 会扫描现有 Markdown，找出缺失篇并补抓，然后重建 `index.md`。

## 自定义索引标题

```bash
INDEX_TITLE="我的公众号" python wx_scrape.py
INDEX_TITLE="我的公众号" python finish_scrape.py
```

不设置时默认是“公众号历史文章”，公开仓库里不会出现某个具体账号名。

## 后台运行

文章多时建议用 Agent 的后台任务能力，不要这样写：

```bash
python wx_scrape.py > run.log 2>&1 &
```

沙箱里 shell 重定向可能静默失败。用任务工具捕获 stdout，或者前台运行并接受较长耗时。

## 清理导出目录

不要用 `rm -rf`，沙箱可能拦截。用 Python：

```bash
python -c "import shutil; shutil.rmtree('articles', ignore_errors=True)"
```

## 验收清单

- [ ] `articles/` 文件数等于展开后的文章总数；
- [ ] 每篇 `---` 后的正文不为空；
- [ ] 没有出现只有 `#`、`-`、`---` 的空壳文件；
- [ ] `index.md` 行数等于文章数；
- [ ] 抽查 3 篇，标题、日期、正文开头正确；
- [ ] `wx_cookies.txt`、`wx_status.txt`、`articles/` 没有被 `git add`。
