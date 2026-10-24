# unit 测试证据 rename-audit-family-two-segment / andops

- 时间：2026-10-24 18:37:29 ~ 2026-10-24 18:42:40
- 层：unit
- 应用：andops（本仓无部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/rename-audit-family-two-segment
- 档位（profile）：delivery
- 代码指纹：a1d31fe3d8af
- 标准版本：AGENTS-test 2.1 / verify-standards 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 269 |
| 通过 | 269 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮（add-derivation-migration-duty 253）：+16。`skills/_shared` 112 → 128（+16，converge-audit-skill-structure 轮新增守卫用例；本 change 未新增测试）、`and-article-validate` 26、shell 套件 15、CLI 100，口径同上一轮。

## 分套件结果（rc.tsv 摘要）

| 套件 | rc | 备注 |
|------|----|------|
| pytest-shared（128） | 0 | `python -m pytest skills/_shared/tests`（junit 派生，同目录 junit/） |
| pytest-article（26） | 0 | `python -m pytest skills/and-article-validate/tests`（junit 派生） |
| shell-read-face-contract | 0 | git-bash（D:\Program Files\Git\bin\bash.exe） |
| shell-addressing | 0 | |
| shell-cpu-quota-default | 0 | |
| shell-floor | 0 | |
| shell-image-name-align | 0 | |
| shell-invariants | 0 | 首轮 rc=1，机器缺省键注入后复跑过（见备注 1） |
| shell-machine-env-prefix | 0 | |
| shell-observe-consistency | 0 | |
| shell-observe-readonly | 0 | |
| shell-owner-coverage | 0 | |
| shell-prepare-configure-contract | 0 | |
| shell-provision-dag | 0 | 首轮 rc=1，机器缺省键注入后复跑过（见备注 1） |
| shell-registry-ui-surface | 0 | |
| shell-storage-class | 0 | |
| shell-version-defaults | 0 | |
| cli-npm（100） | 0 | `npm ci && npm test`（本 worktree 缺 node_modules，先按 lockfile 安装） |

## 前置留痕（verify-standards §二）

- **执行入口门禁**（`worktree_ops_gate.py`）：allowed=true，branch=HEAD（游离态）→ 依义务落 `feature/rename-audit-family-two-segment` 后继续。
- **change 完整性前置门禁**：`worktree_branch_changes.py` 判 complete（rename-audit-family-two-segment 9/9，source=worktree）；`worktree_merge_check.py --completeness-only` 同判 complete（9/9，无未完成）。
- **本地镜像同步**：本轮改动命中 `skills/`（2 skill 目录改名 + 3 个其他 skill 交叉引用），验证前运行 `local_copy_sync.py`（mirrored=5, removed=0），运行期注册表实时换挂新 ID（and-design-audit / and-upstream-audit）。

## 备注

1. **shell 两套件首跑失败的根因与处置**：`shell-invariants` / `shell-provision-dag` 首轮 rc=1。根因与上一轮（add-derivation-migration-duty）记录一致：套件经 `and-machine-manage/scripts/lib/common.sh` 依赖**由调用方注入**的机器缺省键（权威 = `norms/agents-defaults.yaml` machine 段），按该段注入（`LOCAL_PATH_DIR` / `ANDOPS_HOME` / `DNS_SERVERS` / `NETPREP_DNS_FALLBACK` / `REGISTRY_PORT` / `REGISTRY_DATA_DIR` / `CONTAINERD_ENDPOINT` / `STORAGE_CLASS` / `SSH_USER` / `CACHE_DIR`）后复跑全过；**复跑即为准出依据**（首轮失败为执行条件缺失，非代码缺陷——本 change 未触及 machine 域脚本）。注入契约未成文问题仍待另行立项（上轮已记账）。
2. **指纹说明**：`code_fingerprint` 由 `skills/_shared/worktree_merge_check.py::code_fingerprint` 计算（`git ls-tree -r HEAD` 剔除证据目录）；证据入库不改变指纹，与门禁复算值一致。

## 关键风险

- 无。本 change 为标识迁移（改名 + 交叉引用 + 台账 + 规范句），行为正文（`references/audit-standards.md`、`lint.py` 逻辑、CLI）无改动，全套件无回归。
