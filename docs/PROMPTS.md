# 提示词模板

把 `<...>` 换成你的真实值。不要把这些值写进公开仓库。

## 1. 全量首次导出

```text
使用 wx-article-export 技能，把我公众号的全部已发布文章导出为 Markdown。

仓库：<REPO_PATH>
工作目录：<WORKDIR>
CloudBase envId：<TCB_ENV>
CloudBase 域名：<CLOUD_DOMAIN>
索引标题：<INDEX_TITLE>

要求：
1. 先读 SKILL.md 和 references/api-and-pitfalls.md；
2. 启动扫码登录，把 CloudBase 页面地址发给我，等我确认；
3. 登录成功后复制 cookie/status 到 scripts/；
4. 运行 wx_scrape.py，再运行 finish_scrape.py；
5. 按 SKILL.md 的验收清单检查文件数、正文长度、index.md；
6. 不要把 cookie、二维码、账号名发到聊天里。
```

## 2. 增量更新

```text
继续用 wx-article-export 更新我的公众号归档。
先检查 scripts/ 下 cookie 是否还有效；如果已过期，重新走扫码登录。
然后运行 wx_scrape.py，只补新增文章，最后重建 index.md。
不要删除已有 articles/。
```

## 3. 只补失败篇

```text
用 wx-article-export 的 finish_scrape.py 补抓失败或缺失的文章。
先对比 articles/ 与发表记录，列出缺失编号和标题，再补抓。
补完后抽查 3 篇正文，确认不是只有 #、-、--- 的空壳。
不要从头全量重抓。
```

## 4. 登录过期，重新扫码

```text
wx-article-export 的 cookie 过期了。请重新运行 wx_login.sh，
把新的 CloudBase 二维码页面地址给我。我确认登录后，
把新的 wx_cookies.txt 和 wx_status.txt 复制到 scripts/，
再运行 wx_scrape.py 做增量更新。
```

## 5. 只验收，不抓取

```text
不要运行抓取。只检查 wx-article-export 的导出结果：
1) articles/ 文件数；
2) 每篇正文是否非空；
3) index.md 是否有日期、标题、链接；
4) 是否有只有 Markdown 符号、没有正文的空壳文件。
输出问题清单，不要修改文件。
```

## 6. 给知识库/搜索用

```text
把 wx-article-export 导出的 articles/ 整理成适合检索的格式。
保留原始 Markdown 不动，另外生成一份清单：
标题、日期、文件名、摘要、正文前 200 字。
不要改正文，不要合并文章，不要上传到任何外部服务。
```

## 7. 禁止事项（可以直接附在任一提示词后面）

```text
硬性约束：
- 不修改 scripts/ 下的脚本；
- 不提交 wx_cookies.txt、wx_status.txt、wx_state.json、二维码、articles/；
- 不把 cookie、二维码、账号 ID、后台截图发到聊天或任何外部服务；
- 后台任务不用 shell 重定向；
- 清理目录不用 rm -rf，改用 Python shutil.rmtree；
- 失败先读 docs/TROUBLESHOOTING.md，不要猜测或绕过。
```
