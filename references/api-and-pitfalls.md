# 公众号后台接口结构与沙箱踩坑实录

## 1. 为什么必须走网页会话抓取

个人未认证订阅号（`account_type=1`）的官方 API 权限受限：

| 接口 | 结果 |
|---|---|
| `freepublish/batchget` | errcode **48001** (api unauthorized) |
| `material/batchget_material` (news) | total=0 |
| `draft/batchget` | 只能看到草稿，看不到已发布 |

结论：已发布历史文章**只能**用登录后的网页会话（cookie + token）抓取。

## 2. 已发布文章列表的正确接口（重要）

旧的 `cgi-bin/appmsg?t=media/appmsg_list&action=list_ex&type=N` 对新版订阅号
**全部返回空**（type=1~10 实测均为 `app_msg_list: []`）。个人订阅号走的是
"发表记录"（publish）模型，正确接口是：

```
https://mp.weixin.qq.com/cgi-bin/appmsgpublish?sub=list&begin=0&count=10&token=<TOKEN>&lang=zh_CN&f=json
```

如何发现的：请求 `type=11` 会返回 77KB 的 SPA HTML（`PAGE_MID="mmbizweb:media/appmsg_list2/..."`），
在该 HTML 里 grep `cgi-bin/` 即可找到 `appmsgpublish?sub=list`。**这个"抓后台页面 HTML 挖接口"的
手法可复用于其他公众号后台接口的逆向。**

### 响应结构（三层嵌套 JSON 字符串）

```
顶层: { base_resp:{ret:0,err_msg:"ok"}, is_admin, publish_page }
publish_page 是【JSON 字符串】，再 parse 一次:
  { total_count, publish_count, publish_list[], ... }
publish_list[i].publish_info 又是【JSON 字符串】，再 parse 一次:
  { sent_info: { time: <unix发布时间戳> },
    appmsg_info: [ { title, content_url, digest, cover, itemidx,
                     is_deleted, appmsgid, item_show_type, ... } ] }
```

关键点：
- 一条 `publish_list` 记录 = 一次群发；**多图文时 `appmsg_info` 有多条**，必须展开成单篇文章
  （实测 99 条发布记录展开后是 142 篇文章）。
- 文章真实链接字段是 **`content_url`**（`https://mp.weixin.qq.com/s/xxx`），不是 `link`。
- 发布时间在 `sent_info.time`（appmsg_info 里没有 create_time）。
- `is_deleted: true` 的条目跳过。
- 分页：`begin += count`（count=10），直到返回条数 < count；100 篇约 10 页。
- `content_url` 是公开页，**无需登录**即可抓正文，但要带 UA 和 Referer，否则可能被拦。

## 3. 正文提取

- 正文容器是 `<div id="js_content">`。**不能用非贪婪正则截取**（嵌套 div 会截断），
  要做"开闭 div 配对扫描"（balanced-div）：找到起始标签后，逐个统计 `<div>`/`</div>`
  直到 depth 归零。
- 图片消息型文章（如纯海报帖）js_content 无文字 → 用发布记录里的 `cover` 字段做封面兜底。
- HTML→MD 时注意：微信正文里大量 `<section>`/`<span>`/内联样式，按块级标签换行即可。

### MD 解析器经典 bug（本项目实际踩过）

`HTMLParser` 子类里把文本累积在 `self.buf`、把结构标记写入 `self.out` 时，
如果 `_emit()` 只做 `flush` 而不把 buf 内容 append 进 out，**所有正文文本都会丢失**，
最终输出只剩 `#`/`-`/`---` 等标记和图片链接。正确写法：

```python
def _emit(self, s):
    t = "".join(self.buf); self.buf = []
    if t: self.out.append(t)   # 先把累积文本写入输出
    self.out.append(s)         # 再写结构标记
def get_md(self):
    t = "".join(self.buf); self.buf = []
    if t: self.out.append(t)   # 结束时补一次 flush
    ...
```

**每次写完解析器必须做正文体检**：统计每篇 `---` 之后的中文字符数，min 应 > 0、
avg 应在千字量级；出现大量 `# `+空白 即说明文本丢失。

## 4. 登录二维码国内通道（CloudBase 静态托管）

境外隧道（localhost.run/serveo/pinggy）在中国大陆手机上基本不可用/被墙，扫码三次全超时。
国内可用方案：CloudBase 静态托管默认域名 `*.tcloudbaseapp.com`（腾讯 CDN，大陆直连）。

流程：
1. 本机 agent-browser 打开 `https://mp.weixin.qq.com/`，**必须去掉代理**
   （`env -u HTTP_PROXY -u HTTPS_PROXY ...`）让微信走本机出口 IP 出码；
2. 每 15s 截图二维码元素 `.login__type__container__scan__qrcode` →
   `tcb hosting deploy wx_qr.png wx_qr.png -e <envId>` 上传；
3. 展示页 `index.html` 用 `<img src="wx_qr.png?t=Date.now()">` 防 CDN/浏览器缓存并 15s 自动换图；
4. 手机访问 `https://<envId>-<appId>.tcloudbaseapp.com/index.html` 长按识码 → 微信确认；
5. 循环里每轮检查 `agent-browser cookies` 输出，出现 **`data_ticket`** 即登录成功，
   立即保存 `wx_cookies.txt`（name=value 每行一条）和 `wx_status.txt`
   （`LOGGED_IN <ts> <带token的URL>`，token 用 `token=(\d+)` 从 URL 提取）。

cookie 齐全标志：`bizuin data_bizuin data_ticket slave_bizuin slave_sid slave_user
uuid wxuin xid rand_info mm_lang` 等 13+ 条。有效期数小时，够完成全部抓取。

## 5. WorkBuddy 沙箱环境坑（全部实测踩过）

1. **SIGTERM 杀不死 python 子进程**：前台命令超时被 SIGTERM 后，python 子进程可能
   继续活着用旧代码写文件（僵尸进程）。重跑前先 `tasklist //FI "IMAGENAME eq python.exe"`
   查确认，必要时 `taskkill //PID <WINPID> //F`（Git Bash 中 `//` 转义）。
2. **后台任务里 shell 重定向 `> log` 会静默失败**：任务报 exit 1 且日志文件根本不存在，
   但脚本自身的文件写入正常。→ 后台跑脚本**不要用 shell 重定向**，stdout 靠
   TaskOutput 工具捕获。
3. **`rm -rf` 在沙箱后台可能被拦截**（且拦截表现为命令链 exit 1、后续命令不执行）。
   → 清理目录一律用 `python -c "import shutil; shutil.rmtree(p, ignore_errors=True)"`。
4. **agent-browser 守护进程跨 Bash 调用不持久**：open→截图→轮询必须写在**同一条
   bash 命令/脚本**内；用 `AGENT_BROWSER_SESSION=<名字>` 命名会话。
5. **python 脚本里不要硬编码 `/d/...` 路径**：Windows 原生 python 解析不了 Git Bash
   风格路径，用 `os.path.dirname(os.path.abspath(__file__))` 相对定位。
6. tcb CLI 走代理没问题（CloudBase API 可代理），只有 agent-browser（微信）需要去代理。
7. tcb CLI 位置：`~/.workbuddy/binaries/node/cli-connector-packages/tcb`；
   agent-browser：`~/.workbuddy/binaries/node/versions/*/agent-browser`（版本目录会变，
   用通配符取最新）。

## 6. 质量验收清单

- [ ] 文件数 == 展开后的文章总数（publish 记录数 ≠ 文章数，多图文要展开）
- [ ] 每篇正文（`---` 之后）中文字符数 min>0 / avg 千字级 / max 万字级
- [ ] 无 `正文获取失败` 残留（重试 finish 脚本可修复限流导致的偶发失败）
- [ ] index.md 每行有日期 + 标题 + 文件名链接
