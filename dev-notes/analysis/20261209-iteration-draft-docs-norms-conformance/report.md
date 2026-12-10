# 迭代三件套起草报告：docs-norms-conformance

- **迭代标识**：`feat_dir` = `docs-norms-conformance`；目录 `dev-notes/feature/2026.12.09-docs-norms-conformance/`；页脚声明 `**批次**：2026.12.09`、`**change 清单**`：5 项、`**内容面**：mixed`（身份以页脚为准，目录名只是投影）。
- **entry_fingerprint**：branch `feature/docs-norms-conformance` / worktree `.agents/worktrees/docs-norms-conformance` / host `LAPTOP-54A5IK37` / session `lead`。
- **草案来源**：5 个 change 工件（`proposal` / `design` / `tasks`）+ 工作区 diff（49 项：修改 19 / 重命名 24 / 新增 6）。`git diff master...HEAD` 为空——本轮改动**全部未提交**，故 diff 面取工作区。
- **三件套原状**：`requirements.md` / `design.md` / `test-plan.md` 均**不存在**，本 skill 全部新建，无覆盖冲突。

## 一、输入解析

| 输入 | 取值 |
|---|---|
| 迭代页脚 | 批次 `2026.12.09`；change 清单 = `complete-content-face-routing`、`conform-technical-doc-obligations`、`align-host-doc-placement`、`align-priority-pick-n-wording`、`align-product-tag-naming`；内容面 `mixed` |
| change 工件 | 上述 5 个 change 的 proposal / design / tasks 全可读；另有 `clear-doc-conformance-debts` 已于 2026-12-09 废弃并移出清单（其前提被证伪，见迭代 `design.md` D6） |
| diff 范围 | 工作区：`norms/core/`（4 文件）、`skills/_shared/tests/`（1 文件 + 副本）、`skills/_shared/references/`（2 快照）、`docs/technical/`（5 篇）、`docs/architecture/`（1）、`norms/agents-defaults.yaml`、`dev-notes/host/`（24 项 `git mv`）、迭代层 4 文件、5 个 change 目录 |
| 既有三件套 | 无 |

## 二、草案清单

| 文件 | 结构 | 内容要点 |
|---|---|---|
| `requirements.md` | 4 节（需求清单 / 优先级 / 判据摘要 / 下游承接项） | **R-1..R-13**，全迭代唯一编号；优先级按台账原档 + 治根面（R-6 / R-7~R-9 / R-12 记 P1）；每条含可观察判据；下游承接项记「规范与默认布局口径随 `aind update` 分发，非 BREAKING」 |
| `design.md` | 4 节（背景与约束 / 决策摘要 / 关键取舍 / 下游承接项） | **D1..D7**，覆 5 个 change 的关键裁决 + F-129 废弃 + `rollback/` 落点按实况；关键取舍记 4 项「放弃了什么、代价是什么」 |
| `test-plan.md` | 3 节（覆盖取舍 / 分层表态 / 通过标准） | 覆盖取舍按「验证成本 x 风险」；**分层表态为待确认占位**（见 §四）；通过标准含 unit/systest 的可判定命令与「已知基线」说明 |

结构校验：`skills/_shared/dev_notes_layout.py dev-notes/feature/2026.12.09-docs-norms-conformance` → **rc=0**（二级标题集合与占位判定通过；`test-stances` 段当前为待确认占位，故未按正式表态计入）。

## 三、冲突与建议增补

- **无覆盖冲突**（三件套原不存在）。
- **与迭代 README 的一致性**：README 已记「废弃 1 个 change + F-129 关闭 + F-111 判据脱管」，与本 `design.md` D6、`requirements.md` R-13 一致，无互斥表述。
- **建议增补（交人后续判断）**：
  1. `requirements.md` 的 R-7~R-9 若在 qualify 阶段发现迁位内容有变，判据需收紧为「逐字节对拍」。
  2. `test-plan.md` 通过标准里的「已知基线」（`check_skill_contracts` 2 处 `roadmap` 旧名）属 D-51 相邻面，本批未修；若人在表态时要求本批清零，需扩范围。

## 四、分层表态（已确认，已写入）

起草按标准 [禁止] 预填，故先出建议；人（会话 `lead`）于 **2026-12-09** 选择「e2e 也 needed（三层全跑）」，三行已写入 `test-plan.md` 的 `test-stances` 段：

| 层 | 确认 stance | 理由（写入文件的原文本） |
|---|---|---|
| unit | `needed` | 断言落点均在共享检查器（`check_docs` 两项新断言 / `check_norms` / `check_core_snapshot`），unit 层直接覆盖判定正确性；共享 pytest 含检查器行为回归 |
| systest | `needed` | 规范改动横跨 `norms/core` 四文件，属跨检查器面（规范一致性 + 快照对拍 + 契约守卫），且需对 5 个 change 逐个做结构校验 |
| e2e | `needed` | 人判 2026-12-09：本批触及部署落点判据的消费面（`AGENTS-docs` §1.8 与 `agents-defaults` `layout`）与共享检查器，以部署域全动词演练验证入口仍可跑通 |

**与起草建议的差异**：起草建议 `e2e = not_needed`（改动面不含 `deploy/`），人改判 `needed`。已按该表态补 e2e 通过标准：`build` → `up` → `check --env <env> --json` → `smoke` → `recycle` 逐个 `exit 0`，证据落 `test-reports/e2e/`；前提为目标机可达，不可达记 `blocked` 不记 `pass`。

## 五、未覆盖项与原因

1. **e2e 可判定标准**：起草时建议 `not_needed` 故未展开，人改判 `needed` 后已补写入 `test-plan.md`（全动词序列 + 证据落点 + 目标机不可达时的 `blocked` 口径）。
2. **R-9「迁位内容逐字未变」**：草案给的是「`git mv` 保历史 + 状态记 `R`」，逐字对拍属证据面，由 `aind-feature-qualify` 取证，本 skill 不跑测试、不写 `test-reports/`。
3. **`check_skill_contracts` 基线 2 处旧名命中**：非本批引入（master 同红），未纳入本批修改范围，已写入通过标准的「已知基线」。
4. **F-155 台账去向名回写**（`align-host-doc-落点` → `align-host-doc-placement`）与 **F-111 关闭**：属 master 侧台账动作，本迭代分支不写台账，未覆盖。

**最后更新**：2026-12-09
**版本**：0.1
