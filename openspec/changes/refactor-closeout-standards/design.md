# Design

## Context

见 `proposal.md - Why`。当前约束：

- `verify-standards.md`（201 行）与 `integration-standards.md`（185 行）各自复述三件套、G3、计划表态、部署、证据、回收；共享契约已存在（`gate-rubric.md` / `verification-pipeline.md` / `reclaim-contract.md` / `safety-redlines.md`）。
- `and-feature-assess` 已把语义判定收敛为单 rubric；qualify / admit 仍各自计算 `allowed`。
- 会话交接（5 件回收 + 1 件交接）已由 master 落盘（`lifecycle-object-contract.md` §三 / `reclaim-contract.md` §一）；`duplicate` mode 与 `code` 内容面仍在独立迭代，本 change 不消费。
- docs `delivery.md` §4 声明「同一评估器、同一 rubric；两次输入不同」；§6 声明「交付线不做环境回收」；但 admit 实际回收分支生命终点，docs 未显式写 S3 例外。
- 本仓 `openspec/` 不设 specs，本 change `.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 两份标准只留**编排**（入口 / 步骤 / 停止 / 报告角色 / profile 映射），规则正文全部指针化。
- 豁免只有一个通道：计划表态；T2 覆盖与 waiver 分离，不再出现两套语义。
- admit 门禁读 feature worktree；T2 隔离；T2 证据入库前复跑门禁。
- 报告模板的 F-6 缺口与 F-7「内容面审计」节均由本 change 补齐。
- docs / 规范投影与实现一致。

**Non-Goals:**

- 不合并 qualify / admit（入口与写权限是安全边界）。
- 不改 `worktree_merge_check.py` 的机械判据；只改读取目录与标准编排。
- 不改部署入口动词 / 安全红线。
- 不重写会话交接契约，不实现 `duplicate` mode。

## Decisions

### D1 指针化边界：什么留、什么移

**选择**：每份标准保留——执行入口、操作对象、步骤序列（qualify 11 步 / admit 5 段 + T2）、每步三态结局、停止 / 记账纪律、报告角色、profile 映射、skill 私有例外（如纯文档豁免的消费方式）。移出——三件套字段清单、`iteration_binding` 判据正文、G3 逐层表、计划表态三态语义、供应 / 部署 / 证据字段、回收四态账、安全红线正文；改为 `文件 §锚` 指针。

**理由**：`AGENTS-skill.md` §四 禁止复述 norms 正文；共享契约已存在，重复是漂移源。编排顺序与停止点是 skill 私有，必须留。

**备选**：只删明显重复段（否决：半截去重会留下两套读法）；全部移入共享契约（否决：qualify/admit 的步骤顺序是流程私有，移走会让契约承担编排）。

### D2 单评估器、单 rubric

**选择**：两份标准都只调 `and-feature-assess`，读 `findings + recommended_disposition`；`allowed` 由各自流程按安全红线计算并留痕，标准不另写语义判据表。

**理由**：docs `delivery.md` §4 已声明；F-42 的误判来自两套判据；单源后只改 `gate-rubric`。

**备选**：保留各自判据（否决：F-30/F-42 复发）；把 `allowed` 也交给评估器（否决：评估器不做 gate）。

### D3 豁免通道：计划表态只豁免证据义务，T2 是集成覆盖

**选择**：

- **T1 / G3**：只读迭代 `test-plan.md` 的 `test-stances` 段；`needed` 有证据义务，`not_needed` + 非空 reason 豁免；缺失 / 空 reason 从严。无独立 profile waiver。
- **T2**：master 集成验证按 profile 覆盖（`delivery` 全层 / `unit-only` 仅 unit），**不继承** feature 计划的 `not_needed`。若 T2 要跳层，必须有独立的人工确认记录（收口报告「T2 豁免」行：层 / 理由 / 确认人 / 时间），且不得与计划 waiver 混用。
- 同一轮 T1 跳层、T2 跑层不构成矛盾：前者是证据义务，后者是集成覆盖；报告分别记。

**理由**：F-30 的根因是「同一轮两套豁免语义」；把两种语义显式命名并分栏记录，比强行让 T2 读计划更安全（master 侧没有单一迭代计划可读）。

**备选**：T2 也读计划 waiver（否决：master 可能合并多个迭代，计划不唯一）；T2 永远全跑且不记录（否决：F-30 的「欠账」与人工确认点仍缺）。

### D4 admit 门禁读 feature worktree（F-31）

**选择**：`worktree_merge_check.py` 的 `--dir` 显式指向 feature worktree；`--branch` / `--iteration` 显式；master 侧只做合并 / 归档 / 收口。标准写明「[禁止] 以 `--dir master` 读未合并分支的计划与证据」。

**理由**：engine 的 `resolve_iteration` / `plan_text_of` / 证据 glob 绑目录；`--ref` 只影响指纹。用 feature worktree 是现有能力内的正确读面。

**备选**：改 engine 读 ref（否决：超出本 change 的机械判据范围；本 change 只改编排）；继续 `--dir master` + 人工解释（否决：F-31 已实测全 missing）。

### D5 T2 隔离 worktree（F-43）

**选择**：每轮 admit 建 `master-t2-<YYYYmmdd-HHMMSS>` detached worktree @ `origin/master`，在该 worktree 内供给 / 部署 / 测试；结束后按 `safety-redlines.md` §三 判可删后移除；不再复用共享 master worktree。

**理由**：F-43 的失败特征是共享树被并行 admit / ff 干扰；隔离 detached 树使每轮证据指纹与 `origin/master` 一致。现有 20261114 报告已用该形态，本 change 把它写进标准。

**备选**：会话互斥锁（否决：跨会话协调不可靠）；继续共享 + 事后分辨（否决：F-43 复发）。

### D6 T2 证据入库前复跑门禁（F-44）

**选择**：T2 证据提交前，至少在 master worktree 复跑 `check_issue_ledger.py` / `check_norms.py`；任一红 → 先修正再提交；[禁止] 把红树证据入库。复跑结果写收口报告「T2 证据门禁」行。

**理由**：F-44 实测「证据提交后 master unit 红」；证据入库前复跑是最小成本闭环。

**备选**：入库后由下一轮修（否决：master 已红）；只跑 unit（否决：台账 / 规范漂移是本次红因）。

### D7 模板：F-6 与 F-7 由本 change 一并补齐

**选择**：本 change 补 `qualify-report.md` 的 F-6 字段：`consistency-report.md` 引用、单 `profile` 字段、可复核 CRITICAL 数、去除重复 `## 5.` 编号；「内容面审计」节由本 change 落（原计划的 W2 前序不成立），并断言模板含该节。

**理由**：`duplicate` mode 已不在本迭代，内容面节无第二写者；本 change 直接落以消除空洞引用。

**备选**：本 change 重写整份模板（否决：改动面过大）。

### D8 docs / 规范投影

**选择**：

- `docs/architecture/lines/delivery.md`：S3 缝补「门禁读 feature worktree / T2 隔离 / 计划 waiver 与 T2 覆盖分离」；§6 补「admit 分支生命终点回收是 S3 既有例外」。
- `docs/technical/assessment.md`：补 content face（含 `code` / duplicate）与 profile / waiver 消费。
- `docs/architecture/contracts/reclaim.md`：与 master 的 `reclaim-contract.md` 5+1 一致（只引用，不复制）。
- `docs/user-guide/operator.md`：闭环补 T1/T2 分栏与 T2 隔离。
- `norms/AGENTS-skill.md`：`and-*` 归类清单按现值核对并补 `and-feature-assess` / `and-workitem-ledger`（[禁止] 写死计数）。

**理由**：docs 是投影；本 change 的「门禁读面 / T2 隔离」是 S3 缝行为，必须写进线契约；`AGENTS-skill.md` 的计数漂移与 skill 重构同批修。

### D9 不改机械判据 / 入口

**选择**：不改 `worktree_merge_check.py`、`deploy/deploy.sh`、安全红线；本 change 只改标准、模板、docs、检查器断言。

**理由**：F-46 / F-38 的入口侧修复不在本 change；本 change 的「读面 / 隔离 / 复跑」都是编排层可执行的。

### D10 跨 change 引用

**选择**：本 change 对会话交接契约只写指针（不通过相邻 change 目录互引——归档后路径会变；改为契约 / skill 锚），不复制判据；tasks 不含 `duplicate` mode 的实现。

**理由**：本迭代多 change 并行交付，本 change 是消费方；避免二次 drift。

## Risks / Trade-offs

- [去重删掉读者需要的细节] → 每条指针必须可达（`check_contracts.py` / 新断言），关键义务保留一句「本文件仍负责什么」。
- [T2 隔离增加建删成本] → 只 per admit 一轮，复用 base clone；换来 F-43 隔离。
- [T2 waiver 语义变化影响下游] → 标 BREAKING；收口报告显式记「T2 豁免」行；下游按新标准调整。
- [F-31 读面切换漏掉 master 已归档对象] → `--dir feature worktree` 只用于未合并分支；已合并对象的归档资格仍在 master 侧复判。
- [内容面节与原计划 W2 冲突] → 已消除：`duplicate` mode 不在本迭代，内容面节由本 change 独占。
- [AGENTS-skill 计数改动牵动其他计数] → 只改 `and-*` 清单与总数；用 `check_norms.py` 复跑。

## Migration Plan

1. 先改 `gate-rubric.md` 的指针 / profile / waiver 映射（无行为）。
2. 再重写两份标准（保留编排，替换重复段）。
3. 改 templates F-6；docs / norms 投影。
4. 新增 standards 一致性断言 + 全量 checker / pytest。
5. 回滚：revert 本 change 提交；会话交接契约不受影响，但 `code` 路由与 5+1 引用会回退到旧标准，需同批回滚。

## Open Questions

- T2 豁免的人工确认记录是否需要在 `integration-report.md` 增固定列？本 change 先按「T2 豁免」表行落（层 / 理由 / 确认人 / 时间），后续若报告契约统一再加字段；不改判定。
- `AGENTS-skill.md` 的归类清单核对是否应独立 change？本 change 顺带修，若评审认为越界可拆出。
