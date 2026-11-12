# Design：issue-ledger

## Context

见 `proposal.md`「Why」。这里只记影响方案取向的现状与约束：

- `docs/roadmap.md` §7.1 现有 28 条（待修 19 / 已派发 2 / 暂缓 4 / 已关闭 3），`F-xx` 为稳定引用键。
- `norms/AGENTS-docs.md` §1.8 规定 `dev-notes/` 顶层只允许**动作类目录**（`feature/` `analysis/` `governance/` `host/` `test-reports/`）+ 静态页 `README.md`；单文件常驻台账需要一条显式例外。
- 本仓不设 `openspec/specs/`（根 `AGENTS.md` §六.9）；本 change 无 spec 级行为变更，`skip_specs: true`。
- `and-feature-qualify` 在 feature worktree 运行；若它直接写台账，多分支并发编辑同一文件必然冲突。
- roadmap §十 要求修订经 change 驱动并版本化；roadmap 版本随台账改动走会持续膨胀。

## Goals / Non-Goals

**Goals：**

- 问题台账成为**单一、对内、可关闭、可归档**的常驻文件，不再寄生 roadmap。
- 登记 / 派发 / 暂缓 / 关闭有明确流转与单写者，关闭在准入归档时复核。
- 存量 28 条无损迁移，`F-xx` 键保持稳定。
- 增长有上限感：关闭项压缩为索引，开放项按领域/优先级收敛。

**Non-Goals：**

- 不做机器账本 / 生成视图 / 外部 tracker（第二事实源与工具成本，本 change 不引入）。
- 不引入门禁联动：台账仍不参与准出/准入阻断。
- 不拆成目录（用户明确选择单文件）。
- 不修 28 条问题本身。

## Decisions

### D1 落点 = `dev-notes/issues.md` 单文件，而不是 `docs/issues/` 或外部 tracker

| 候选 | 否决理由 |
|---|---|
| `docs/issues/` 新文档类型 | `docs/` 是对外规划层；问题多为对内过程状态；且需新增文档类型枚举 |
| 外部 tracker（Gitee Issues） | 不在 git、AI 读写不可靠、报告引用断链、离线不可用 |
| 机器账本 + 生成视图 | 双事实源 / 生成器 / 守卫成本；本 change 不引入 |
| `dev-notes/issues/` 目录 | 用户明确要单文件；目录还会把「每次动作一个子目录」的规则搅浑 |
| **`dev-notes/issues.md`（选）** | 过程层、对内、单文件；与治理报告同层；单文件降低拆目录成本 |

### D2 单写者：master 侧写，feature 侧只交「待登记清单」

- **写者**：`and-feature-admit`（T2 汇总登记）、`and-env-tidy`、`and-feature-discard`、人。
- **非写者**：`and-feature-qualify` 在验证报告写「实施中发现 + 去向 / 待登记清单」，**不改台账**；由 admit 在准入时汇总登记。
- 理由：单文件放在 `dev-notes/`，feature 分支并发改同一文件必冲突；master 侧单一写者天然串行。
- 备选：`merge=union` 允许双写——状态行与追加行混在一处时会产生重复行，且状态改写的语义不可靠，否决。
- 代价：从未进入 admit 就被废弃的分支，其发现不会入台账（报告随分支消亡）；接受。

### D3 文件结构：开放表 + 已关闭索引，领域与优先级闭集

```
# 问题台账
- 定位 / 登记纪律 / 生命周期（本文件头，单一权威）
## 开放问题
| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 优先级 | 状态 | 去向 |
## 已关闭（索引）
| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |
```

- 领域闭集：`入口` / `skill` / `规范` / `环境` / `回收`。
- 优先级闭集：`P0`（阻塞主链路或安全）/ `P1`（影响收口质量）/ `P2`（卫生与债务）。
- 状态闭集：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(<change 或 commit>)`；`暂缓` 必须写可判定复议触发点。
- 开放表按 `优先级 → 编号` 排序；空节整节省略（[禁止] 写「空」加解释）。
- 已关闭索引一行一条，完整证据/决策留在关闭它的 change 与报告里，不在台账重复。

### D4 生命周期与关闭复核

- 登记：master 侧 skill 或人；先查重（同证据/同影响面合并），只登记「有证据 + 有去向」的条目。
- 派发：change 立项时更新状态与去向（`已派发(<change>)`）。
- 关闭：`and-feature-admit` 归档该 change 时，把其派发项移入已关闭索引并写关闭依据；`and-env-tidy` / `and-feature-discard` 可关闭其治理范围内已解决项。
- 暂缓：必须带复议触发点；触发点出现时复评。
- 台账不参与门禁：登记/未关闭不阻断准出与准入；但「发现即登记」义务不变（qualify 报告必须给去向）。

### D5 规则承载：文档类型进 norms，台账 schema/纪律进文件头

- `norms/AGENTS-docs.md` §1.8：dev-notes 顶层增加**常驻台账页** `issues.md`（非动作目录/实例；单文件；活台账；可被 master 侧 skill 直接更新；closed 索引；不参与门禁）。这是文档体系的**位置/类型规则**，放 norms。
- `norms/agents-defaults.yaml` 的 `layout.dev_notes` 同步一行。
- 台账的列、状态闭集、领域/优先级、生命周期写在 `dev-notes/issues.md` 文件头（单一权威）；skill 标准只指针引用该文件 + 写明自己的登记/关闭义务（跟随 `AGENTS.md` §六.7 主题单一权威）。
- `dev-notes/README.md` 总账增「常驻页」说明，不复制台账正文。

### D6 roadmap 只留指针

- `docs/roadmap.md` §7.1 删表，保留一句指针「问题台账见 `dev-notes/issues.md`」；§十治理约定同步；版本递增。
- roadmap 恢复为纯方向文档，后续修问题不再牵动 roadmap 版本。

### D7 守卫：最小 checker + 归入既有守卫套件

- 新增 `skills/_shared/tests/check_issue_ledger.py`：ID 唯一、状态闭集、`已派发` 必须有 change 名、开放表不含已关闭项、已关闭索引含关闭依据、领域/优先级取值闭集。
- 独立可调用：由人工 / 收口复核按需运行（`python skills/_shared/tests/check_issue_ledger.py .`）；本 change **不接入** `and-norm-audit`（其边界只审 `AGENTS-*.md`、明确不编排守卫套件）与门禁阻断。
- 备选：不做 checker，只靠人工——28 条迁移后没有低成本校验，否决。

## Risks / Trade-offs

- [单文件继续增长] → 已关闭索引压缩为一行；开放表按领域/优先级收敛；超过约 80 条开放再评「拆节 / 拆归档」（本 change 不预设）。
- [单写者遗漏] → `and-feature-admit` 的 T2 报告与任务清单显式列出「待登记清单 → 台账」；qualify 报告固定小节承载来源。
- [关闭证据丢失] → 关闭依据必须指向 change/commit，完整叙述留在关闭它的报告；台账不承载长文。
- [F 编号冲突] → 单写者串行分配，取当前最大号 +1；checker 校验唯一。
- [规则分散] → 位置规则在 norms、schema/纪律在文件头、义务在 skill 标准，均用指针互指，不复制正文。

## Migration Plan

1. 建 `dev-notes/issues.md`：28 条按领域/优先级迁入；3 条已关闭入索引；`F-xx` 原号保留。
2. 改 `norms/AGENTS-docs.md` §1.8、`norms/agents-defaults.yaml` `layout.dev_notes`、`dev-notes/README.md`、`openspec/config.yaml` 的 `context`。
3. 改 `docs/roadmap.md` §7.1 / §十，版本递增。
4. 改 `and-feature-qualify/references/verify-standards.md` §八 与 `and-feature-admit/references/integration-standards.md` §八（单写者口径），同步 `.dsh` 镜像副本。
5. 加 `check_issue_ledger.py` + 测试；跑 `check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_verification_pipeline`。
6. 回滚：本 change 均为文档/规范/检查器改动；回滚 = revert 单提交，台账内容保留在 git 历史。

## Open Questions

无——单文件、单写者、单目录不拆、checker 最小化均已定；拆归档阈值留待规模触发时另议。
