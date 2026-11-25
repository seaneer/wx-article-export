# 微信公众号历史文章导出（Markdown）

<p align="center">
  <img src="assets/cover.jpg" width="860" alt="微信公众号历史文章导出">
</p>

<p align="center">
  <strong>把一个公众号的全部已发布文章，导出成本地 Markdown。</strong><br>
  一个 Skill 目录，任何能读文件、能执行命令的 Agent 都能用。<br>
  不用等官方 API 权限，不装第三方 Python 包。
</p>

<p align="center">
  <a href="#安装">安装</a> ·
  <a href="#使用">使用</a> ·
  <a href="#在-agent-里怎么用">Agent 用法</a> ·
  <a href="docs/README.md">文档</a> ·
  <a href="README.md">English</a> ·
  <a href="CONTRIBUTING.md">参与贡献</a>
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
  P["公众号已发布文章"] -->|appmsgpublish 列表| S["wx_scrape.py<br/>枚举 + 正文提取"]
  S --> M["articles/<br/>NNN_标题.md + index.md"]
  Q["CloudBase 静态托管<br/>二维码展示页"] -.->|扫码登录| L["wx_login.sh<br/>网页会话 cookie"]
  L --> S
  M --> A["你的 Agent<br/>搜索 / 总结 / 知识库"]
```

## 为什么做这个

我换过几台电脑，有些文章写完、发完，本地没有归档。等要找一篇旧文时，唯一靠谱的地方只剩公众号后台：一页页翻，复制出来还带着一堆样式。

这个 Skill 把后台里的已发布文章抓成本地 Markdown，再生成一份索引。之后它可以进 Git、进 Obsidian，或者直接喂给 RAG。

## 功能

- 导出某个公众号的**全部已发布文章**；
- 按发布时间正序生成 `NNN_标题.md`；
- 生成 `index.md`，带日期、标题、摘要和文件链接；
- 一次群发的多图文展开成多篇；
- 已删除文章跳过；
- 纯图片帖用发布记录里的封面兜底；
- 幂等：按原文 URL 比对，只补新增和失败篇；
- 只用 Python 标准库，不依赖 `requests`、`beautifulsoup4`。

## 前置条件

| 项目 | 要求 |
| --- | --- |
| 运行环境 | Python 3.9+ |
| 登录页 | 一个开通静态托管的 CloudBase 环境，`tcb` CLI 已认证 |
| 浏览器 | `agent-browser` 可用 |
| 账号 | 自己的公众号；个人未认证订阅号也支持 |
| 网络 | 手机能访问 CloudBase 域名；`tcb` 可走代理，`agent-browser` 必须去代理 |

## 安装

```bash
git clone https://github.com/seaneer/wx-article-export.git
mkdir -p ~/.workbuddy/skills
cp -r wx-article-export ~/.workbuddy/skills/
```

这是一个 Skill 目录，不是 pip 包。也可以放在任意目录，用绝对路径调用 `scripts/`。

## 使用

### 1. 扫码登录

```bash
mkdir -p ~/wxjob && cd ~/wxjob

WORKDIR=~/wxjob \
TCB_ENV=<你的 CloudBase envId> \
CLOUD_DOMAIN=<envId>-<appId>.tcloudbaseapp.com \
bash ~/.workbuddy/skills/wx-article-export/scripts/wx_login.sh
```

手机打开脚本输出的 CloudBase 地址，长按二维码，识别图中二维码，微信确认登录。

成功标志：`~/wxjob/wx_status.txt` 里出现 `LOGGED_IN`，并生成 `wx_cookies.txt`。

### 2. 把会话文件复制到 scripts/

登录脚本写到 `WORKDIR`，抓取脚本从 `scripts/` 读：

```bash
cp ~/wxjob/wx_cookies.txt ~/wxjob/wx_status.txt \
   ~/.workbuddy/skills/wx-article-export/scripts/
```

### 3. 抓取、补漏

```bash
cd ~/.workbuddy/skills/wx-article-export/scripts
python wx_scrape.py
python finish_scrape.py
```

结果在 `scripts/articles/`。实测约 3.5 秒一篇，文章多时放后台跑。

索引标题可以自定义：

```bash
INDEX_TITLE="我的公众号" python wx_scrape.py
```

## 在 Agent 里怎么用

这个 Skill 不绑定某一个 Agent。把仓库目录交给能读文件的 Agent，让它先读 `SKILL.md` 即可。

### WorkBuddy

```text
使用 wx-article-export 技能，把我公众号已发布的历史文章全部导出为 Markdown，
输出到 ~/wxjob/articles，并生成 index.md。
```

### Claude Code / Codex CLI / Cursor

```text
先完整读取这个仓库里的 SKILL.md 和 references/api-and-pitfalls.md，
然后严格按 SKILL.md 的“快速开始”执行：
1) 运行 wx_login.sh，把 CloudBase 二维码页面地址发给我；
2) 我确认 LOGGED_IN 后，把 wx_cookies.txt 和 wx_status.txt 复制到 scripts/；
3) 运行 wx_scrape.py，再运行 finish_scrape.py。
不要修改脚本，不要上传 cookie。失败先读 docs/TROUBLESHOOTING.md。
```

更多提示词：[docs/AGENTS.md](docs/AGENTS.md)、[docs/PROMPTS.md](docs/PROMPTS.md)。

## 不适合什么

- 不导草稿、素材库和临时链接；
- 不下载正文图片，Markdown 里保留微信图床链接；
- 卡片、互动组件、特殊 SVG 这些复杂排版会退化成文字；
- cookie 几小时就过期，它不是长期后台服务；
- 只导自己的号。抓别人的文章要先确认授权和平台规则。

## 安全与隐私

- `wx_cookies.txt`、`wx_status.txt`、`wx_state.json`、二维码图片和 `articles/` 都已 gitignore，不要提交。
- 二维码页面只上传到你自己的 CloudBase 静态托管；文章内容不上传。
- 工具只读取公开文章页，不修改公众号后台。
- 详见 [SECURITY.md](SECURITY.md) 和 [PRIVACY.md](PRIVACY.md)。

## 目录结构

```text
.
├── SKILL.md                     # 给 Agent 读的执行说明
├── references/
│   └── api-and-pitfalls.md      # 接口结构与字段说明
├── scripts/
│   ├── wx_login.sh              # CloudBase 二维码轮转登录
│   ├── wx_scrape.py             # 枚举 + 正文提取 + Markdown
│   ├── finish_scrape.py         # 补抓 + 重建索引
│   └── index_domestic.html      # 二维码展示页
├── docs/
│   ├── INSTALL.md
│   ├── USAGE.md
│   ├── AGENTS.md
│   ├── PROMPTS.md
│   ├── TROUBLESHOOTING.md
│   └── ARCHITECTURE.md
└── .github/                     # CI、Issue 和 PR 模板
```

## 贡献

欢迎提 Issue 和 PR。请不要附带 cookie、二维码、账号 ID、真实文章导出文件或后台截图。见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## License

MIT，见 [LICENSE](LICENSE)。
