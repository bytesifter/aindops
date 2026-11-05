# Design

## Context

门禁引擎 `_shared/worktree_merge_check.py` 已实现完整的 G3 判定：内嵌 ` ```test-stances ` 受限解析（畸形 fail-closed、三态语义与 `norms/AGENTS-test.md` §1.3 一致）、指纹对账、义务单位份数对账。qualify 侧（`and-feature-qualify`）是 AI 执行的 skill，行为标准在 `references/verify-standards.md`（版本 2.2），当前前置门禁只查任务完整性，不读计划。指纹语义唯一权威在 `norms/AGENTS-test.md` §3.2（「排除证据目录自身」），`integration-standards.md`（版本 2.5）只引用不复制。两轮收口实证见 proposal.md。

## Goals / Non-Goals

**Goals:**

- 指纹排除面扩为三目录（test-reports / test-plans / governance），机制沿用现有前缀过滤常量，只动数据不动算法骨架。
- qualify 前置门禁获得计划读面，表态驱动层装配，优先级链「显式输入 > 计划表态 > skill 默认」落地进 verify-standards §二/§三。
- 规范与 skill 标准同步（AGENTS-test §3.2 一句扩展 + 两份标准版本递增），docs-consistency 断言保持通过。

**Non-Goals:**

- 不在 merge_check 新增 qualify 专用 CLI 模式（见决策 2）。
- 入口空 `--env` fail-fast、run 目录派生非确定性（另立 change）。
- 为已归档 change 补计划（归档冻结）。
- 不改 ` ```test-stances ` 格式本身（§1.3 唯一权威不动）。

## Decisions

### 1. 排除面 = 恰好三个非被测产物目录

`FINGERPRINT_EXCLUDES = ("dev-notes/test-reports/", "dev-notes/test-plans/", "dev-notes/governance/")`。

依据：三者的共同语义是**收口过程的记录物**，不是被测对象——证据自身入库不使证据失效（既有语义）、补计划不使证据失效（本 change 解除死结）、收口报告入库同理（消除「报告入库 → 全库证据过期」自指循环）。备选「排除整个 dev-notes/」被拒：dev-notes 下若出现被测代码或 docs-consistency 断言对象会逃过指纹；「逐 change 白名单」被拒：确定性差、维护成本高。

`skills/`、`docs/`、`norms/` 保持计入：它们是被测对象（单元套件直接测）与一致性断言对象（docs-consistency 套件断言其内容），排除即掏空测试有效性。

### 2. qualify 计划读面 = AI 读面，不加脚本模式

qualify 由 AI 执行，前置门禁的计划读面用 AI 读 README 表态段实现，受限解析语义（三态、畸形 fail-closed、理由空即未豁免）由 verify-standards §二写死，与 AGENTS-test §1.3 / merge_check 内嵌解析逐字对齐。备选「merge_check 加 `--plan-only` 输出表态供 qualify 调用」被拒：门禁脚本职责单一（合并判定），qualify 的读面是装配依据而非门禁判定，加模式会让两个 skill 经由一个脚本的输出格式耦合。语义漂移风险由「G3 是最终权威」兜底（qualify 装配错层 → G3 对账拦截）。

### 3. 计划缺失两侧不对称：qualify 提示留痕不阻断，admit G3 保持硬闸

qualify 是补救成本最低点（证据还没跑，补完再跑即可），且 B1 解除死结后晚补计划不产生重跑代价，阻断收益低；admit 的 G3 是唯一强制闸门，缺失即阻断不变。备选「qualify 也阻断」被拒：会把「忘写计划」升级为「准出中断」，而计划可在证据产出后无损补写，阻断不增加正确性。

### 4. 层装配优先级链落点在 verify-standards §三

显式输入 > 计划表态 > skill 默认。计划表态作为中间层的价值：无显式输入时装配依据从「AI 临场判断」变为机器读事实。偏离计划表态的显式输入 [必须] 留痕（一致性报告标注），使 G3 对账时偏离可解释。

### 5. 指纹算法变更按一次性迁移处理

排除面变更 = 指纹计算结果变更：既有 `summary.json` 的 `code_fingerprint` 是旧算法值，新算法下全部不等。接受一次性重取证（备选「新旧算法双读兼容」被拒：违背确定性单一权威，永久复杂度换一次性成本）。实际影响面可控：master latest 证据每轮 admit 集成验证即刷新；当前滞留的两个 feature 分支本就因缺计划要补课过闸，重取证与原死结路径等价成本，此后不再复发。

## Risks / Trade-offs

- [误将代码放入 test-plans/ 或 governance/ 逃过指纹] → 目录语义即非代码，误放概率低；G3 任务完整性对账与代码评审兜底。
- [qualify AI 读面与 merge_check 解析器语义漂移] → verify-standards 逐字对齐 §1.3 三态语义；G3 最终权威拦截装配错误。
- [一次性迁移使滞留分支证据失效] → 见决策 5，与原死结路径成本等价，tasks 显式列入两分支重取证。
- [排除面扩大被滥用为「改报告不改指纹」的作弊通道] → 指纹绑的是被测代码，改记录物本就不该使证据过期；作弊面在于篡改**代码**仍会变指纹，无新增风险。

## Migration Plan

1. 引擎与测试先行：常量 + 注释 + 断言扩展，单元套件全绿。
2. 规范与标准同步：AGENTS-test §3.2 一句扩展、verify-standards §二/§三 + 版本 2.3、integration-standards 版本注记 2.6（G3 行为变化一行说明）、SKILL.md 执行步骤。
3. 镜像同步：`local_copy_sync.py`（改动命中 `skills/` 必跑）。
4. 全套件回归（12 套件）。
5. 落地后的下一轮 qualify/admit 按新语义执行；两个滞留分支补计划 + 新算法重取证过闸。

回滚：单 revert 即回旧语义（无数据迁移、无格式变更）。

## Open Questions

（无——排除面清单、读面实现、缺失处置、迁移策略均已在探索与本设计中裁定。）
