# 架构说明

## 总体流程

```text
┌────────────────────┐
│ 公众号后台登录页    │
└─────────┬──────────┘
          │ agent-browser 驱动
          ▼
┌────────────────────┐      tcb hosting deploy      ┌──────────────────┐
│ wx_login.sh        │ ───────────────────────────► │ CloudBase 静态页  │
│ 每 15 秒截图二维码  │                              │ index.html + QR  │
└─────────┬──────────┘                              └────────┬─────────┘
          │ cookie / status                                  │ 手机扫码
          ▼                                                  ▼
┌────────────────────┐                              ┌──────────────────┐
│ scripts/           │                              │ 微信确认登录      │
│ wx_cookies.txt     │ ◄────────────────────────────┴──────────────────┘
│ wx_status.txt      │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐      appmsgpublish list     ┌──────────────────┐
│ wx_scrape.py       │ ───────────────────────────► │ 公众号后台接口    │
│ 枚举 + 去重         │ ◄─────────────────────────── │ 发表记录          │
└─────────┬──────────┘                              └──────────────────┘
          │ content_url
          ▼
┌────────────────────┐
│ 公开文章页          │
│ #js_content 正文    │
└─────────┬──────────┘
          │ HTML → Markdown
          ▼
┌────────────────────┐
│ articles/          │
│ NNN_标题.md        │
│ index.md           │
└────────────────────┘
```

## 三个脚本的职责

### `scripts/wx_login.sh`

- 启动 `agent-browser`，打开公众号登录页；
- 定时截图，得到二维码；
- 用 `tcb` 把二维码和展示页部署到 CloudBase；
- 轮询登录状态，成功后导出 cookie；
- 只负责“拿到一个有效网页会话”，不做抓取。

### `scripts/wx_scrape.py`

- 用 cookie 调 `appmsgpublish?sub=list` 分页枚举发表记录；
- 把一次群发里的多图文展开成多条；
- 跳过 `is_deleted`；
- 用 `content_url` 抓公开页；
- 从 `<div id="js_content">` 提取正文；
- HTML→Markdown，写 `NNN_标题.md`；
- 按 URL 去重，最后生成 `index.md`。

### `scripts/finish_scrape.py`

- 扫描现有 `articles/`；
- 对比发表记录，找出缺失或失败篇；
- 复用 `wx_scrape.py` 的抓取逻辑补抓；
- 重建 `index.md`。

## 为什么不用官方 API

个人未认证订阅号：

- `material/batchget_material` 返回 `48001` 或无数据；
- `draft/batchget` 只能看到草稿；
- 已发布列表没有开放接口。

网页后台自己用了 `appmsgpublish`，所以项目复用同一套网页会话。代价是 cookie 会过期，需要定期扫码。

## 正文提取

公众号正文在：

```html
<div class="rich_media_content js_underline_content" id="js_content">
  ...
</div>
```

不能用简单的非贪婪正则截断，因为正文里有嵌套 `div`。仓库版本用开闭标签配对扫描，保证拿到完整容器。

HTML→Markdown 是纯标准库实现。关键点：写结构标记前必须先 flush 文本缓冲，否则会出现只有 `#`、`-`、`---` 的空壳文件。

## 安全边界

- cookie 只在本地文件，不上传；
- 二维码页面只上传到用户自己的 CloudBase；
- 不写入公众号后台，只读；
- 不下载正文图片；
- `articles/` 和会话文件都在 `.gitignore` 里；
- 公开仓库不含任何真实账号数据、二维码、cookie、token、内部路径。

## 已知限制

- 只支持已发布文章；
- 复杂排版会退化；
- 图片仍是微信图床链接，长期可能失效；
- cookie 有效期短；
- 只适合自己的公众号。
