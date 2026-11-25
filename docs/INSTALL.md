# 安装

## 1. 运行环境

- Python 3.9+，只用标准库；
- Git Bash（Windows）或 bash（macOS / Linux）；
- `tcb` CLI，且已认证一个开通静态托管的 CloudBase 环境；
- `agent-browser`。

`tcb` 和 `agent-browser` 在 WorkBuddy 里通常位于：

```text
~/.workbuddy/binaries/node/cli-connector-packages/tcb
~/.workbuddy/binaries/node/versions/*/agent-browser
```

不在 WorkBuddy 里也没关系，只要 `tcb` 和 `agent-browser` 在 `PATH` 里，或用 `TCB=`、`AB=` 指定绝对路径。

## 2. 获取仓库

```bash
git clone https://github.com/seaneer/wx-article-export.git
cd wx-article-export
```

验证脚本能跑：

```bash
python -m py_compile scripts/wx_scrape.py scripts/finish_scrape.py
bash -n scripts/wx_login.sh
```

## 3. 放到 WorkBuddy skills 目录（可选）

```bash
mkdir -p ~/.workbuddy/skills
cp -r wx-article-export ~/.workbuddy/skills/
```

装好后目录应该是：

```text
~/.workbuddy/skills/wx-article-export/
├── SKILL.md
├── references/
├── scripts/
└── docs/
```

## 4. 准备 CloudBase

1. 在 CloudBase 控制台开通静态托管；
2. 记下环境 ID（`TCB_ENV`）；
3. 记下默认域名，通常是 `<envId>-<appId>.tcloudbaseapp.com`；
4. 本机执行一次 `tcb login` 或让 CloudBase MCP 连接一次，确认 `tcb` 已认证。

二维码页面会部署到你的静态托管，路径是 `index.html` 和 `wx_qr.png`。

## 5. 准备本地目录

```bash
mkdir -p ~/wxjob
```

`~/wxjob` 用来放二维码、cookie、状态文件和登录日志。导出结果默认写到 `scripts/articles/`。

## 6. Windows 注意事项

- 用 Git Bash，不要用原生 CMD 跑 `.sh`；
- 路径写成 `/d/tmp/...` 这种 Git Bash 形式；
- 原生 Python 不认 `/d/...`，命令行参数尽量传 `D:\...` 或统一在 Git Bash 里跑；
- 如果 `tcb` 和 `agent-browser` 不在默认位置，显式指定：

```bash
TCB=/d/tools/tcb AB=/d/tools/agent-browser bash scripts/wx_login.sh
```

继续读：[使用](USAGE.md)、[Agent 用法](AGENTS.md)、[排障](TROUBLESHOOTING.md)。
