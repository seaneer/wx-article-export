# 排障

## 官方 API 返回 48001

个人未认证订阅号没有「素材管理 / 已发布列表」权限：

- `material/batchget_material` 返回空或 48001；
- `draft/batchget` 只能看到草稿，看不到已发布。

所以本项目走网页会话 + 后台发表记录接口。这不是 API 配置问题，换 AppID 也解决不了。

## 二维码打不开 / 手机超时

- 确认 `CLOUD_DOMAIN` 是 CloudBase 默认域名，且静态托管已开通；
- 确认 `tcb` 已认证，上传成功；
- 二维码页面是 `index_domestic.html`，带防缓存刷新；
- 境外隧道二维码在大陆手机上容易超时，CloudBase 静态托管更稳；
- 手机和电脑不需要同一网络。

## 登录成功但抓取说没 cookie

登录脚本写 `WORKDIR/wx_cookies.txt`，抓取脚本读 `scripts/wx_cookies.txt`。复制一次：

```bash
cp "$WORKDIR/wx_cookies.txt" "$WORKDIR/wx_status.txt" <REPO_PATH>/scripts/
```

也可以把 `WORKDIR` 直接设成 `scripts/` 目录，避免复制。

## agent-browser 报代理错误

`agent-browser` 必须去掉代理：

```bash
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy agent-browser ...
```

`tcb` 上传通常需要代理，两者不要用同一套环境变量。

## 登录页一直不出现 data_ticket

- 确认扫码后点了“确认登录”；
- 看 `$WORKDIR/wx_login.log`；
- 检查 `agent-browser` 会话是否被旧进程占用；
- 换一个 session 名重试，或先结束旧的 `wxlogin` 会话。

## 后台任务没有输出

不要用：

```bash
python wx_scrape.py > run.log 2>&1 &
```

沙箱里重定向可能静默失败。用 Agent 的后台任务工具，或前台运行。

## `rm -rf` 被拦截

用 Python：

```bash
python -c "import shutil; shutil.rmtree('articles', ignore_errors=True)"
```

## 进程杀不干净

`SIGTERM` 有时杀不掉 Python 子进程。先查：

```bash
ps -ef | grep -E 'wx_scrape|agent-browser'
```

确认 PID 后再 `kill -9`，不要批量杀。

## 正文是空的，只有 `#`、`-`、`---`

说明 HTML→Markdown 的文本缓冲没有 flush。仓库版本已经修复；如果你改了 `_emit()`，确认先 flush 文本再写结构标记。

## 某些文章正文抓不到

- 检查原文链接是不是 `content_url`；
- 检查文章是否 `is_deleted`；
- 检查正文容器 `js_content` 是否存在；
- 复杂排版会退化，先抽查确认不是解析器截断。

## Windows 路径报错

原生 Python 不认 Git Bash 的 `/d/...`。统一在 Git Bash 里跑，或把参数改成 `D:\...`。

## 索引标题不对

设置 `INDEX_TITLE`：

```bash
INDEX_TITLE="我的公众号" python wx_scrape.py
```

`wx_scrape.py` 和 `finish_scrape.py` 都读这个变量。

## 还是不行

提 Issue 时附上：

- 操作系统、Python 版本；
- 执行的命令（去掉 cookie/token）；
- 报错文本（去掉账号信息）；
- 哪一步失败：登录 / 枚举 / 正文提取 / 写文件。

**不要附** cookie、二维码、`wx_status.txt`、后台截图、真实文章全文。
