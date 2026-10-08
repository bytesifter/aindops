#!/usr/bin/env bash
# ================================================================
# @component: and-machine/reclaim/purge
# @desc:      制品销毁（回收档）——清二进制缓存 + 清 registry 中**非基线**镜像，
#             即"回到机器基线"。**判据 = 机器基线清单**（lib/baseline.env），
#             **不需要任何应用镜像前缀**（见 design D14 的 alpha：项目派生项不进机器面）。
#             保留基线清单内的镜像（集群/验证镜像 + 构建基础镜像）；
#             应用镜像的清理归项目自身（项目知道自己的镜像名）。
# @type:      reclaim（破坏性，须 --yes）
# ================================================================
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../lib/common.sh
. "${SCRIPT_DIR}/../lib/common.sh"
# shellcheck source=../lib/ssh.sh
. "${SCRIPT_DIR}/../lib/ssh.sh"
# shellcheck source=../lib/baseline.env
. "${SCRIPT_DIR}/../lib/baseline.env"

do_cache=0 do_images=0
repo="" machine=""
while [ $# -gt 0 ]; do
    case "$1" in
        --cache)   do_cache=1; shift ;;
        --images)  do_images=1; shift ;;
        --machine) machine="${2:-}"; shift 2 ;;
        --repo)    repo="${2:-}"; shift 2 ;;
        --json)    AM_JSON=1; shift ;;
        --yes|-y)  AM_YES=1; shift ;;
        -h|--help) printf '用法: purge.sh [--cache|--images] [--machine <名>] [--repo <路径>] [--yes] [--json]\n'; exit 0 ;;
        *) am_die "未知参数：$1" ;;
    esac
done
[ "${do_cache}" = "0" ] && [ "${do_images}" = "0" ] && { do_cache=1; do_images=1; }
[ -n "${repo}" ] && AM_REPO_ROOT="${repo}"
AM_ROOT="$(am_repo_root)" || am_die "未找到仓库根（用 --repo 指定）"
[ -n "${machine}" ] || machine="$(am_machine_name "${AM_ROOT}")" || am_die "未读到 active"
am_load_machine "${AM_ROOT}" "${machine}"
AM_ACTION="reclaim:purge"
export AM_MACHINE="${machine}" AM_JSON="${AM_JSON:-0}" AM_ACTION AM_YES="${AM_YES:-0}"

am_confirm "制品销毁 ${AM_MACHINE}（清二进制缓存 + 非基线镜像；保留机器基线）" || {
    am_record "purge" SKIP "未确认"
    am_emit
    exit 0
}

am_ssh_reachable || am_die "目标机不可达：$(am_ssh_target)"

if [ "${do_cache}" = "1" ]; then
    if am_ssh_run "rm -rf ${CACHE_DIR}/* 2>/dev/null || true"; then
        am_record "清二进制缓存" PASS "${CACHE_DIR}（下次 provision 将重新下载）"
    else
        am_record "清二进制缓存" FAIL "目标机执行失败"
    fi
fi

if [ "${do_images}" = "1" ]; then
    # 基线 repository 集合（机器面；嵌入目标机脚本，目标机只需本地工具）
    baseline_repos="$(am_baseline_repos | tr '\n' ' ')"
    # 1) 删 registry 文件系统里"非基线"的一级命名空间目录
    #    口径 = 命名空间首段（与 am_baseline_repos 同粒度；见 design D14）
    if am_ssh_run "for d in ${REGISTRY_DATA_DIR}/docker/registry/v2/repositories/*/; do \
        [ -d \"\$d\" ] || continue; r=\$(basename \"\$d\"); \
        case \" ${baseline_repos} \" in *\" \$r \"*) ;; *) rm -rf \"\$d\" ;; esac; \
    done 2>/dev/null || true"; then
        am_record "清非基线 registry 目录" PASS "保留基线命名空间：${baseline_repos}"
    else
        am_record "清非基线 registry 目录" FAIL "目标机执行失败"
    fi
    # 2) 删 k8s 命名空间镜像里"非基线命名空间"的 tag（同样取首段，先剥 registry 主机段）
    if am_ssh_run "for img in \$(nerdctl -n k8s.io images --format '{{.Name}}' 2>/dev/null); do \
        p=\${img}; case \"\${p%%/*}\" in *:*|*.*) p=\${p#*/} ;; esac; \
        r=\${p%%/*}; r=\${r%%:*}; \
        case \" ${baseline_repos} \" in *\" \$r \"*) ;; *) nerdctl -n k8s.io rmi -f \"\$img\" >/dev/null 2>&1 || true ;; esac; \
    done 2>/dev/null || true"; then
        am_record "清非基线镜像" PASS "保留基线命名空间：${baseline_repos}"
    else
        am_record "清非基线镜像" FAIL "目标机执行失败"
    fi
fi

am_emit
am_overall || exit 1
