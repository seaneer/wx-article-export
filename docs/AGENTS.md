# 在不同 Agent 里使用

这个仓库是一个 **Skill 目录**：核心是 `SKILL.md`，脚本都是普通 bash / Python。只要 Agent 能读文件、能执行命令，就能用。

## 通用原则

1. 先让 Agent **完整读 `SKILL.md`**，不要只给它一句“帮我导出公众号”；
2. 明确告诉它工作目录、CloudBase envId、CloudBase 域名；
3. 扫码登录这一步必须交给人，Agent 只负责生成二维码页面和轮询状态；
4. 明确禁止它上传 cookie、二维码、`wx_status.txt`；
5. 失败时让它先读 `docs/TROUBLESHOOTING.md`，不要瞎猜。

## WorkBuddy

安装到：

```text
~/.workbuddy/skills/wx-article-export/
```

然后对 Agent 说：

```text
使用 wx-article-export 技能，把我公众号已发布的历史文章全部导出为 Markdown。
工作目录用 ~/wxjob，CloudBase envId 是 <TCB_ENV>，域名是 <CLOUD_DOMAIN>。
先启动扫码登录，把页面地址发给我；我登录后你再抓取、补漏、生成 index.md。
不要把 cookie 或二维码发到聊天里。
```

WorkBuddy 会自动读取 Skill 的 `SKILL.md`。

## Claude Code

把仓库放到项目里，或单独 clone 到任意目录。提示词：

```text
Read /path/to/wx-article-export/SKILL.md and references/api-and-pitfalls.md in full.
Then execute the quick start exactly. Use WORKDIR=/path/to/wxjob,
TCB_ENV=<TCB_ENV>, CLOUD_DOMAIN=<CLOUD_DOMAIN>.
Stop after printing the CloudBase QR page URL and wait for my confirmation.
After I confirm, copy wx_cookies.txt and wx_status.txt into scripts/,
run wx_scrape.py, then finish_scrape.py.
Do not modify scripts. Do not print or upload cookies.
```

## Codex CLI

```text
Read SKILL.md first and follow its quick start. This is a shell-heavy task:
use bash scripts/wx_login.sh with WORKDIR/TCB_ENV/CLOUD_DOMAIN set, wait for
my scan, then run python scripts/wx_scrape.py and python scripts/finish_scrape.py.
Keep all session files inside WORKDIR. Never commit wx_cookies.txt or articles/.
```

## Cursor

在 Cursor 里打开仓库，把 `SKILL.md` 加进上下文，然后：

```text
@SKILL.md 按里面的快速开始执行公众号文章导出。
先只做登录步骤，把 CloudBase 二维码页面地址给我。
我确认登录后，再运行 wx_scrape.py 和 finish_scrape.py。
```

## 通用 shell Agent

如果 Agent 不支持 Skill 概念，就直接给它一段可执行的任务说明：

```text
You are an execution agent. Export all published articles from my WeChat
Official Account to Markdown.

Repository: <REPO_PATH>
Workdir: <WORKDIR>
CloudBase envId: <TCB_ENV>
CloudBase domain: <CLOUD_DOMAIN>
Index title: <INDEX_TITLE>

Steps:
1. Read <REPO_PATH>/SKILL.md and references/api-and-pitfalls.md.
2. Run <REPO_PATH>/scripts/wx_login.sh with WORKDIR, TCB_ENV, CLOUD_DOMAIN.
3. Print the CloudBase page URL and wait for me to scan.
4. Verify <WORKDIR>/wx_status.txt contains LOGGED_IN.
5. Copy wx_cookies.txt and wx_status.txt to <REPO_PATH>/scripts/.
6. Run wx_scrape.py, then finish_scrape.py.
7. Check file count, non-empty bodies, and index.md.
8. On failure, read docs/TROUBLESHOOTING.md. Never upload cookies or QR codes.
```

## 不让 Agent 碰浏览器

如果你已经手动登录，只让 Agent 做本地抓取：

```text
Do not open a browser. I already logged in manually. wx_cookies.txt and
wx_status.txt are in <WORKDIR>. Read SKILL.md, copy those two files to
scripts/, then run wx_scrape.py and finish_scrape.py. Report the acceptance
checklist result.
```

## 权限边界建议

给 Agent 的最小权限：

- 读仓库目录；
- 读写 `WORKDIR`；
- 读写 `scripts/` 下的 cookie/status；
- 执行 `python`、`bash`、`tcb`、`agent-browser`。

不需要：

- 访问其他项目目录；
- 读取浏览器全部历史；
- 访问 Git 凭据；
- 上传任何文件到非 CloudBase 目的地。
