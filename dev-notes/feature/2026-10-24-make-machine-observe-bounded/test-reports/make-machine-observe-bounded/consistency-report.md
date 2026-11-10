# change↔代码一致性核对报告 make-machine-observe-bounded

- 时间：2026-10-24
- 分支：feature/make-machine-observe-bounded（HEAD `6eec8cd`，master `e8406ee` 已同步）
- 档位（profile）：delivery
- 核对对象（口径重取）：`make-machine-observe-bounded`（`_shared/worktree_branch_changes.py`，source=branch 命名；完成度 11/11 `complete`）
- 核对方式：openspec 自带 change 一致性核对能力（宿主逐个喂入，只读）

## 结论

**可复核 CRITICAL 数：0** —— 无带 `<file>:<lines>` 证据的 CRITICAL，按停止纪律继续闭环。

## 逐项核对（proposal / design / tasks ↔ 实现）

| 项 | change 声明 | 实现证据 | 判定 |
|----|------------|---------|------|
| `--no-size` 投影（shape 不变） | proposal「What Changes」 | `observe.sh:24,30,40,58-60`（解析/短路/透传经 `machine.sh`）；`obs.json` 实测 `size` 空串、`meta.mode=no-size` | 一致 |
| 段界 + `?` 未测得 + meta | proposal / design D2 | `observe.sh:49-50`（缺键 fail-fast）、`:63-67`（timeout 包裹 + `N_TRUNC`）、`:164`（truncated 计数）、meta JSON 实测 `elapsed_sec`/`truncated` | 一致 |
| 声明面键转发链 | proposal / design D2 | `common.sh` `AM_MACHINE_ENV_KEYS` 增键；`agents-defaults.yaml` `observe_section_timeout: 60`；`101.env` 补值；前缀实测含该键 | 一致 |
| ssh 死连检测 | design D3 | `ssh.sh` `AM_SSH_OPTS` 追加 `ServerAliveInterval=5/CountMax=2`；`machine-env-prefix.test.sh` 断言在守 | 一致 |
| allowlist 主证 + 负向用例 | design D4 | `observe-readonly.test.sh` 静态腿（deny 保留 + allowlist + 负向注入 `rm` 被拒） | 一致 |
| 行为腿显式激活 + preflight 分类 | design D5 | `observe-readonly.test.sh` 行为腿（未激活 SKIP、激活 preflight `env_missing`/`env_unreachable`、`--no-size` 双扫描）；真机 60s PASS | 一致 |
| 契约与副本同步 | proposal Impact | `machine-standards.md` §4.4 增补；`.opencode/` 九文件同步；`check_skill_copy_sync` 绿（pytest 112） | 一致 |
| spec 不同步 | design D6 | `skip_specs: true`；`openspec/specs/and-machine-manage` 未改动 | 一致 |
| 任务真实性 | tasks 11/11 | 每项验证在实施会话实际执行（pytest/shell/CLI/真机输出在案） | 一致 |

## Findings

### CRITICAL

（无）

### WARNING

- **W1 段界缺键 fail-fast 的模式条件细化**：design.md D2 表述为「payload 侧缺键即 fail-fast」，实现为**仅默认模式**要求段界键（`observe.sh:49-50`，投影模式无尺寸采集不依赖）。属设计意图内细化（投影模式语义自洽），`tasks.md` 3.2 勾选行已留痕。判定依据：`openspec/changes/make-machine-observe-bounded/design.md`（D2 节）vs `skills/and-machine-manage/scripts/observe/observe.sh:49-50`。**记账继续**。

### SUGGESTION

- **S1 实施追加改动面已回写**：`machine.sh`（`--no-size` 透传）、`floor-set.sh`（`fl_live_ns` 快照缓存 `:55` 处消费）、本地汇整零 fork 化（`esc_into`，`observe.sh:172`）、`buildctl du` 段界（`:88`）、truncated 计数 grep 括号形式（`:164`）——均已在 proposal「Impact」与 tasks 勾选行回写，artifacts 与实现一致。**已消解，留痕**。

## 门禁接口声明

本报告**不**作为 `and-feature-admit` 合并门禁（G3）输入；G3 仅消费分层证据 `summary.json`。
