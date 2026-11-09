# unit 测试证据 add-derivation-migration-duty / andops

- 时间：2026-10-24 00:08:59 ~ 13:59:00（跨诊断复跑窗口；pytest 首跑与 shell 首轮在窗口前段，见「备注」）
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/add-derivation-migration-duty
- 档位（profile）：delivery
- 代码指纹：627e0767aba3
- 标准版本：AGENTS-test 2.1 / verify-standards 1.9

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 253 |
| 通过 | 253 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（253）：不变。`skills/_shared` 112、`and-article-validate` 26、shell 套件 15、CLI 100，与上一轮同口径。

## 分套件结果（rc.tsv 摘要）

| 套件 | rc | 备注 |
|------|----|------|
| pytest-shared（112） | 0 | `python -m pytest skills/_shared/tests` |
| pytest-article（26） | 0 | `python -m pytest skills/and-article-validate/tests` |
| shell-read-face-contract | 0 | git-bash（D:\Program Files\Git\bin\bash.exe） |
| shell-addressing | 0 | |
| shell-cpu-quota-default | 0 | |
| shell-floor | 0 | |
| shell-image-name-align | 0 | |
| shell-invariants | 0 | 首轮 rc=1，注入后复跑过（见备注） |
| shell-machine-env-prefix | 0 | |
| shell-observe-consistency | 0 | |
| shell-observe-readonly | 0 | 首轮 rc=1，注入后复跑过（见备注）；目标机 101 在线已实证（ssh echo） |
| shell-owner-coverage | 0 | |
| shell-prepare-configure-contract | 0 | |
| shell-provision-dag | 0 | 首轮 rc=1，注入后复跑过（见备注） |
| shell-registry-ui-surface | 0 | |
| shell-storage-class | 0 | |
| shell-version-defaults | 0 | |
| cli-npm（100） | 0 | `npm ci && npm test`（本 worktree 缺 node_modules，先按 lockfile 安装） |

## 环境层

- **不适用（已声明 skip）**：`.opencode/andops.yaml` `env: "skip"`（本仓为规范 / 工具仓，无部署、无环境层测试）。部署（步骤 7）与系统内 / 端到端（步骤 8）按 `and-feature-qualify` verify-standards §五记不适用，unit 照跑。

## 备注

1. **shell 三套件首跑失败的根因与处置**：`shell-invariants` / `shell-provision-dag` / `shell-observe-readonly` 首轮 rc=1。根因：三套件经 `and-machine-manage/scripts/lib/common.sh` 依赖一组**由调用方注入**的机器缺省键（`LOCAL_PATH_DIR` / `ANDOPS_HOME` / `DNS_SERVERS` / `NETPREP_DNS_FALLBACK` / `REGISTRY_PORT` / `REGISTRY_DATA_DIR` / `CONTAINERD_ENDPOINT` / `STORAGE_CLASS` / `SSH_USER` / `CACHE_DIR`），缺省权威 = `norms/agents-defaults.yaml` machine 段（common.sh 报错文本与 §六.5 指向一致）。按该段全量注入环境后复跑，三套件全过；**复跑即为准出依据**（首轮失败为执行条件缺失，非代码缺陷——代码自上一轮 pass（fde11dff）以来 shell/pytest 域无改动，本 change 仅改 `norms/AGENTS-deploy.md`）。该现象与 master 轮报告记录的中断轮（runs/20261023-230000-2cd13fe，同三套件 rc=1）一致，互为佐证：注入契约未成文是跨轮次复发的执行缝隙，宜另行立项成文。
2. **目标机可达性**：`observe-readonly` 依赖目标机 101（192.168.56.101）；本轮实测 `ssh root@192.168.56.101 echo` 返回正常，观测两轮 path 集合一致。
3. **指纹说明**：`code_fingerprint` 由守卫引擎 `skills/_shared/worktree_merge_check.py::code_fingerprint` 计算（排除证据目录自身）；证据入库不改变指纹，与门禁复算值一致。
