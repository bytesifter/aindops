#!/usr/bin/env bash
# ================================================================
# @component: and-machine-provision/lib/ssh
# @desc:      目标机 ssh 原语（HOST / SSH_USER 由机器配置注入）。
#             脚本经 stdin 在目标机底座 bash 执行——**不依赖目标机上的仓库 checkout**
#             （机器域脚本随 skill 走，不依赖目标机上的固定 checkout，
#              以满足"无项目私有路径硬编码"）。
#             目标机是 Linux；本机检出可能为 CRLF（`core.autocrlf=true`）——
#             送目标机前 [必须] 剥 `\r`，否则远端 bash 会因 `\r` 报错（见 change
#             recast-and-machine-provision-into-ai-native-capability）。
# @type:      lib（定义函数，不执行动作；不设 set -e）
# ================================================================

# 死连检测：连接建立后对端僵死可秒级判死（ServerAlive*；见 change make-machine-observe-bounded design D3）
AM_SSH_OPTS="${AM_SSH_OPTS:--o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 -o ServerAliveInterval=5 -o ServerAliveCountMax=2}"

am_ssh_target() { printf '%s@%s' "${SSH_USER:?缺 SSH_USER：见 norms/defaults/agents-defaults.yaml 的 machine 段（由调用方注入）}" "${HOST:?HOST 未设置}"; }

# 剥 CR：目标机为 Linux，本地 CRLF 检出送过去会污染脚本/命令
am_strip_cr() { tr -d '\r'; }

am_ssh_run() { # $1=远程命令
    local cmd
    cmd="$(printf '%s' "$1" | am_strip_cr)"
    # shellcheck disable=SC2086
    ssh ${AM_SSH_OPTS} "$(am_ssh_target)" "${cmd}"
}

am_ssh_try() { am_ssh_run "$1" >/dev/null 2>&1 || true; }

# 把本地脚本经 stdin 送目标机执行；$1=环境变量前缀（export 风格，可空）
# 注意：前缀与 `bash -s` 之间[必须]有语句分隔符——否则 `export A=B bash -s` 会把
#       `bash` / `-s` 当成 export 的变量名（实测报 "export: '-s': not a valid identifier"），
#       导致目标脚本根本不执行。
am_ssh_pipe() { # $1=env 前缀  < 脚本（stdin）
    local prefix="${1:-}" remote="bash -s"
    [ -n "${prefix}" ] && remote="${prefix}; bash -s"
    remote="$(printf '%s' "${remote}" | am_strip_cr)"
    # shellcheck disable=SC2086
    am_strip_cr | ssh ${AM_SSH_OPTS} "$(am_ssh_target)" "${remote}"
}

# 目标机可达性探测
am_ssh_reachable() { am_ssh_run "true" >/dev/null 2>&1; }

# 目标机是否 root（机器域脚本大多需 root）
am_ssh_is_root() { am_ssh_run "test \"\$(id -u)\" -eq 0" >/dev/null 2>&1; }
