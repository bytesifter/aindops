# 迭代需求：skill-independence

本文件按 `skills/_shared/templates/dev-notes/requirements.md` 模板结构填写（三段契约：fence 外说明不参与判据；fence 内为骨架）。受众三面：机器读面 = 骨架 fence（`docs_triad` 门禁机械读取）；人读面 = 正文；交接面 = 无。

```markdown
# 迭代需求：skill-independence

- 分支：feature/split-skills-single-mode
- 批次：2026.11.19

## 需求清单

- R-1 一 mode 一 skill：6 个多 mode 包拆为 17 个单 mode skill，skill 总数 17 → 28；mode 长期保留（每 skill 恰好一行，类型由唯一 mode 派生）
- R-2 `act` 下沉：机器域机制闭集执行改为内部方法，由 provision / repair / retire 携带，[禁止] 新建 `and-machine-act`
- R-3 命名与旧名：动作段 [必须] 为动词；只报类用 `inspect`；4 个旧名登记 `norms/retired-names.yaml`
- R-4 规范改写：`AGENTS-skill.md` §16（动作段动词）与 §88（一 skill 一 mode），`mode-system.md` §2 声明 mode 长期保留
- R-5 harvest 收口：不消费他轮审计报告；三层对账定名「规划层 / 迭代层 / 实现层」；D/F 最终判型与查重归 `and-workitem-ledger`
- R-6 定义环补齐：新增 `and-iteration-draft`（迭代三件套起草，D-13）
- R-7 占位只留文档：删除 `and-version-release` 占位桩目录，「发布」作为占位记录进 `docs/reference/skill-map.md`
- R-8 规划材料：`docs/reference/skill-map.md` 写入 28 个可调用 skill + 远期占位（占位不写命令形态、不建目录），五环图同文档固化

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 结构根因：命令面按目录生成，多 mode 包导致子能力不可发现（本轮实证 `/and-workitem-dispatch` 不存在） |
| R-2 | P1 | 万能口 `act` 任意对象可执行，安全面最宽；下沉后可收敛到流程巡检 |
| R-3 | P1 | 命名是 skill 可检索与旧名终检的前提，错一次要全仓回改 |
| R-4 | P1 | 规范是判据来源，不同步则拆完即违规 |
| R-5 | P1 | harvest 当前「可读他轮报告」削弱独立性，且与 ledger 判型 / 查重两份 |
| R-6 | P2 | 定义环缺生产者，影响每迭代立项体例；本轮可后置但需占位 |
| R-7 | P2 | 占位桩会产出不可用命令，属噪声，不阻断主链 |
| R-8 | P1 | 规划材料缺失会让「拆完长什么样」再次靠口述 |

## 判据摘要

- R-1：`skills/` 与 `.dsh/skills/` 各 28 个 `and-*` 目录；每目录 `SKILL.md` mode 表恰好一行；`check_skill_contracts.py` rc=0
- R-2：全仓无 `and-machine-act` 目录、无 `act` mode 行；provision / repair / retire 的 `references/` 含机制闭集执行方法
- R-3：`norms/retired-names.yaml` 含 4 条旧名；`check_skill_contracts.py` 旧名扫描 0 命中
- R-4：`AGENTS-skill.md` §16/§88 与 `mode-system.md` §2 正文改写；`check_norms.py <仓库根>` rc=0
- R-5：`harvest-standards.md` 无「消费他轮报告」义务；三层小节名为 规划层 / 迭代层 / 实现层；ledger 标准含「最终判型 + 查重」
- R-6：`and-iteration-draft` 目录 + `SKILL.md` + 单行 mode 齐备，`check_skill_contracts.py` 通过
- R-7：无 `and-version-release` 目录与命令；`skill-map` 含发布占位行；`mode-matrix.md` 无该行
- R-8：`docs/reference/skill-map.md` 与 28 目录逐名一致；占位区无 `and-` 目录名、无 `/` 命令形态；`check_docs.py` rc=0

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已装 and-* 的宿主项目（如 myagent） | 执行 `and update` 刷新 28 个 skill 副本；清理对 4 个旧名（env-ready / localenv-govern / machine-manage / workitem-ledger）的引用 | 是 | 无（分发面承接，非 change） |
```
