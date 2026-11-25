#!/usr/bin/env bash
# 公众号扫码登录（CloudBase 国内通道轮转二维码）——参数化版本
#
# 用法（在一条命令里内联全部环境变量后后台运行）:
#   WORKDIR=/d/tmp/wxjob \
#   TCB_ENV=<your-cloudbase-env-id> \
#   CLOUD_DOMAIN=<env-id>-<app-id>.tcloudbaseapp.com \
#   bash wx_login.sh
#
# 前置条件:
#   1. tcb CLI 已认证（CloudBase MCP 连接过一次即可）
#   2. 该 CloudBase 环境静态托管已开通
#   3. agent-browser 可用（WorkBuddy 内置）
#
# 产出（均在 WORKDIR 下）:
#   wx_qr.png       当前登录二维码（已同步上传到 CloudBase）
#   wx_cookies.txt  登录成功后的 cookie（name=value 每行一条）
#   wx_state.json   浏览器会话状态
#   wx_status.txt   "LOGGED_IN <时间戳> <带token的后台URL>"
#   wx_login.log    过程日志
#
# 用户操作: 手机打开 https://$CLOUD_DOMAIN/index.html → 长按二维码 → 识别图中二维码 → 微信内确认登录

set -u
WORKDIR="${WORKDIR:-$(pwd)}"
TCB_ENV="${TCB_ENV:?set TCB_ENV (CloudBase envId)}"
CLOUD_DOMAIN="${CLOUD_DOMAIN:?set CLOUD_DOMAIN (default hosting domain), e.g. <envId>-<appId>.tcloudbaseapp.com}"
TCB="${TCB:-$(command -v tcb 2>/dev/null || true)}"
if [ -z "${TCB}" ] && [ -x "$HOME/.workbuddy/binaries/node/cli-connector-packages/tcb" ]; then
  TCB="$HOME/.workbuddy/binaries/node/cli-connector-packages/tcb"
fi
AB="${AB:-$(command -v agent-browser 2>/dev/null || true)}"
if [ -z "${AB}" ]; then
  AB="$(ls "$HOME"/.workbuddy/binaries/node/versions/*/agent-browser 2>/dev/null | sort | tail -1)"
fi
if [ -z "${TCB}" ] || [ -z "${AB}" ]; then
  echo "缺少 tcb 或 agent-browser。请先安装，或用 TCB=/path/to/tcb AB=/path/to/agent-browser 指定。" >&2
  exit 1
fi

cd "$WORKDIR"
UNSET="env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy"
export AGENT_BROWSER_SESSION=wxlogin
QR="$WORKDIR/wx_qr.png"
LOG="$WORKDIR/wx_login.log"
STATUS="$WORKDIR/wx_status.txt"

log(){ echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
log "===== domestic login start (env=$TCB_ENV) ====="

# 0) 准备二维码展示页（img 带 ?t= 时间戳防 CDN/浏览器缓存，15s 自动换图）
cp "$(dirname "$0")/index_domestic.html" "$WORKDIR/index_domestic.html" 2>/dev/null || true
"$TCB" hosting deploy "$WORKDIR/index_domestic.html" index.html -e "$TCB_ENV" 2>&1 | tail -2 | tee -a "$LOG"

# 1) 打开公众号登录页。必须去掉代理让微信走本机出口 IP 出码；tcb 上传时保留代理。
$UNSET "$AB" open "https://mp.weixin.qq.com/" >/dev/null 2>&1
sleep 7

# 2) 循环：截图二维码元素 → 上传 CloudBase → 检测登录态
i=0
while true; do
  i=$((i+1))
  $UNSET "$AB" screenshot ".login__type__container__scan__qrcode" "$QR" >/dev/null 2>&1
  if [ -s "$QR" ]; then
    "$TCB" hosting deploy "$QR" wx_qr.png -e "$TCB_ENV" 2>&1 | tail -1 >> "$LOG"
  fi
  CK=$($UNSET "$AB" cookies 2>/dev/null)
  if echo "$CK" | grep -q "data_ticket"; then
    log "LOGIN DETECTED"
    printf '%s\n' "$CK" > "$WORKDIR/wx_cookies.txt"
    $UNSET "$AB" state save "$WORKDIR/wx_state.json" >/dev/null 2>&1
    URLNOW=$($UNSET "$AB" get url 2>/dev/null)
    echo "LOGGED_IN $(date +%s) $URLNOW" > "$STATUS"
    break
  fi
  if [ "$i" -gt 140 ]; then log "TIMEOUT (35min)"; break; fi
  sleep 15
done
log "===== domestic login end ====="
