# 单元测试报告 master

- 时间：2026-10-18 12:39:33
- 应用：andops
- 分支：master
- 档位（profile）：smoke
- 标准版本：1.9（skill 内部 `references/integration-standards.md`）

## 摘要

- 用例数：144（pytest 110 + 确定性检查 7 + `openspec validate` 16 + shell 套件 11）
- 通过：141
- 失败：3（均为 `and-machine-manage` shell 套件）
- 覆盖率：未统计（项目未接入覆盖率工具，不计失败）
- 结论：**fail**（3 个 shell 套件红，全部归因本轮并入的 `align-machine-domain-value-flow`；按 `integration-standards.md` §九 不阻断收口，驱动新迭代）
- 补齐项：本轮本机可用 bash（`POSIX_SHELL=D:/Program Files/Git/bin/bash.exe`），补跑上一轮记「未执行」的 `bash -n` 与 shell 单元套件

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 84 passed（退出码 0；上一轮 75，本轮并入分支新增 9） |
| `python -m pytest skills/and-article-validate/tests -q` | pass | 26 passed（退出码 0） |
| `check_base_definition.py` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_no_action_verbs.py` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py` | pass | [4.2] 默认常量散落：0 处命中（扫 34 文件） |
| `check_skill_copy_sync.py` | pass | [4.4] 副本同步：0 处不一致 |
| `check_skill_residue.py` | pass | [skill-residue] 残留探测：0 处命中 |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `openspec validate --all` | pass | 16 passed / 0 failed（另含 INFO：2 个待归档 change 的 spec delta 预告归档拒绝，见集成收口报告「异常」） |
| `node cli/node_modules/typescript/bin/tsc --noEmit -p cli/tsconfig.json` | pass | 退出码 0 |
| `bash -n`（`skills/` + `.opencode/skills/` 全量 shell 脚本） | pass | 76 文件语法检查，0 处失败（**上一轮记「未执行」，本轮补齐**） |
| `and-machine-manage/tests/addressing.test.sh` | pass | pass=27 fail=0 |
| `and-machine-manage/tests/floor.test.sh` | pass | pass=20 fail=0 |
| `and-machine-manage/tests/image-name-align.test.sh` | pass | PASS |
| `and-machine-manage/tests/machine-env-prefix.test.sh` | pass | pass=43 fail=0 |
| `and-machine-manage/tests/prepare-configure-contract.test.sh` | pass | PASS |
| `and-machine-manage/tests/registry-ui-surface.test.sh` | pass | PASS（合并冲突合成后复跑） |
| `and-machine-manage/tests/storage-class.test.sh` | pass | pass=10 fail=0 |
| `and-machine-manage/tests/version-defaults.test.sh` | pass | pass=49 fail=0 |
| `and-machine-manage/tests/invariants.test.sh` | **fail** | pass=10 fail=1：`应用宿主数据归属=app` 期望 `app` 实得 `unknown` |
| `and-machine-manage/tests/provision-dag.test.sh` | **fail** | `--plan 无输出`（`provision.sh --plan` 非零退出） |
| `and-machine-manage/tests/observe-readonly.test.sh` | **fail** | 静态项 PASS；“观测执行失败或空（rc=1/1）” |

## 失败根因（3 项，同源）

三项均归因 `feature/align-machine-domain-value-flow`（change `align-machine-domain-value-flow`）引入的「机器域键一律由调用方注入」改造与本轮 master 既有测试 / 入口直调约定不一致：

1. **入口直调被硬失败（影响最大）**：`scripts/lib/common.sh:17` 把 `DNS_SERVERS` 的 `:?` 断言放在 **source 期**，导致 `machine.sh observe --machine 101`、`provision.sh --plan`、`check.sh` 等**任何入口直调**在未注入环境变量时直接非零退出（实跑报错：`common.sh: line 17: DNS_SERVERS: 缺 DNS_SERVERS…`）。`provision-dag` 与 `observe-readonly` 两个套件因此转红。
2. **不变量判据缺注入**：`scripts/lib/floor.lib.sh` 去掉了 `LOCAL_PATH_DIR` 的字面回落（意图为“缺失即不归类 → 保守拒绝”），而 `invariants.test.sh` 仍断言 `/opt/local-path-provisioner/pvc-abc` 归属 `app`，两者未同步 → `invariants` 转红。
3. **归因证据**：本轮在已推送前的并集态（`9db3f70`）上实跑同一批套件为 **11/11 绿**；`invariants` 与 `provision-dag` 在 `feature/align-machine-domain-value-flow` 分支自身工作树上实跑同样为红（该分支准出报告未覆盖这 3 个套件）。

## 关键风险

- **[高] 机器面入口直调回归**：`common.sh` source 期硬断言使 `machine.sh` 各动词在“未由调用方注入机器域键”时不可用；修复建议（新迭代）：把 `DNS_SERVERS` 的 `:?` 从 source 期下移到 `am_load_machine`（保持“缺失即失败”语义，同时恢复 `--help` / `--plan` / 直调可用）。
- **[中] 不变量测试与设计未同步**：`invariants.test.sh` 需按新设计注入 `LOCAL_PATH_DIR`（模拟调用方），否则“应用宿主数据归属”不变量失去守护。
- **[中] 准出证据覆盖缺口**：`align-machine-domain-value-flow` 的 unit 报告只覆盖 4 个套件，未覆盖 `invariants` / `provision-dag` / `observe-readonly`，导致其分支红态未在门禁暴露（smoke 档按报告实有层判，属证据强度缺口）。
- **[中] 两个 complete change 归档仍被 openspec 拒绝**：`fix-qualify-completeness-gate-determinacy`（delta 目标 `and-qualify`）与 `recast-and-machine-into-ai-native-capability`（delta 目标 `and-machine`）指向已改名退役的能力 ID，需新迭代修正 delta 后再归档（非本轮引入）。
- **[低] master worktree 本地残留**：3 个已合并分支的 OpenCode 工作树目录删除被拒（`Permission denied`），已形成“OpenCode 记录在、git 注册已注销”的孤儿记录，交 `and-env-tidy` 兜底（未 `--force`）。

**说明**：master 集成验证的单元层证据（`.opencode/andops.yaml` 声明 `env: skip` 仅跳过环境层，unit 仍跑；本轮 profile=`smoke` 即仅 unit）。
