# 迭代需求：norm-tier-and-authority

- 分支：feature/norm-tier-and-authority
- 批次：2026.11.25

## 需求清单

- R-1 根 `AGENTS.md` §二 建立四层归属模型（核心层 `core` / 流程层 `flow` / 默认值层 `defaults` / 项目扩展层 `project`），并写明覆盖公式：项目扩展 > 默认值 > 流程层 > 核心层，核心层不可覆盖。
- R-2 核心层新根 `norms/core/`：`base-definition.md`、`safety-redlines.md` 与 17 份 `*-contract.md` 迁入并成为唯一手改面；`skills/_shared/references/` 保留同名生成快照（头部带源哈希），skill 内引用路径不变。
- R-3 `norms/AGENTS-*.md` 按层归位：核心规则入 `norms/core/`、流程规则入 `norms/flow/`、`AGENTS-code.md` §三 六节拆为 `norms/defaults/code-*.md` 默认、`AGENTS-test.md` / `AGENTS-docs.md` 的流程段落拆为 `norms/flow/AGENTS-{test,doc}-flow.md`。
- R-4 全仓引用跟随新布局：`norms/AGENTS-*`、`agents-defaults.yaml`、`retired-names.yaml` 的路径与 §锚批量重写，并留「旧 § → 新文件 + §」迁移映射。
- R-5 流程层去重：`readiness-standards.md` 3 → 1（诊断 / 修复 / 整备共用一份正文 + 薄指针）、`inspection-standards.md` 2 → 1（看管 / 废弃各归其位）；看管、废弃、就绪正文统一落 `norms/flow/`。
- R-6 默认值分发泛化：`deployBusinessNorms` → `deployDefaultNorms`（business 与默认值共用「模板 → 复制 → 哈希基线 → blocked / `--force-norms`」链路），`cli/templates/norms/defaults/` 入模板根，`.andops-norms.json` 定义为 [必须] 入库。
- R-7 目标机三域分工单一正文：`norms/flow/AGENTS-deploy.md` §二 为唯一正文，`safety-redlines.md` §二 只留不可放宽的红线句 + 指针。
- R-8 `SKILL.md` 入参说明义务升格为规则正文：`norms/core/AGENTS-skill.md` §三 增「入参表上方一行说明（含『加载面零参数』）」，`skill-input-contract.md` 降为指针，I6d 文案对齐。
- R-9 宿主信息权威互指：`norms/defaults/agents-defaults.yaml` `hosts` 段注释只声明真实读者（`declaration_root.py` / `.sh`），`cli/src/hosts.ts` 与 `cli/README.md` 声明装配面 profile 权威，两处互指。
- R-10 机制层缺口补台账锚：`docs/reference/skill-map.md` §6.3「废弃（意图入口）」行补 `D-22` 承接指针。
- R-11 旧名扫描面扩面并清零：扫描面增 `.dsh/andops.yaml`、`.dsh/machines/*.env`、`deploy/**`、`cli/templates/**`、`cli/src/**`；旧名（`and-machine-manage` / `and-env-ready` / `and-localenv-govern`）在活跃面 0 命中。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 本次必达：四层模型是后续全部归位与断言的前提，缺则其余需求无判据 |
| R-2 | P0 | 本次必达：核心层权威位置 + 快照机制是「核心不可改」的唯一机械保证 |
| R-3 | P0 | 本次必达：分层归位是 R-1 的物理落地，缺则层模型只停留在文档 |
| R-4 | P0 | 本次必达：与 R-3 同批，引用不跟随则全仓断链（checker 直接红） |
| R-5 | P1 | 去重降低漂移风险；单份正文丢失才会影响收口链，验证成本中等 |
| R-6 | P1 | 默认值分发使语言栈规范可被项目覆盖；CLI 行为面改动需回归用例兜底 |
| R-7 | P1 | 双正文是规范冲突源；收敛后可机械复核（正文表述唯一性） |
| R-8 | P1 | 「有守卫、无规则」会让作者照 §三 写即被判红；属正确性面 |
| R-9 | P2 | 注释失实只误导读者，不改行为；一行修正 + 互指 |
| R-10 | P2 | 机制层清单缺台账锚，读者无法追溯承接；一行补齐 |
| R-11 | P1 | 旧名残留指向已退役 skill（用户可见文案）；扫描面不扩则同类问题复发 |

## 判据摘要

- R-1：根 `AGENTS.md` §二 出现四层归属表与覆盖公式；`check_norms.py` 的 `norm-layer-membership` 双向一致（0 error）。
- R-2：`norms/core/` 下 19 件契约存在；`python skills/_shared/sync_core_snapshot.py && python skills/_shared/tests/check_core_snapshot.py` rc=0（权威对拍 19 件）；手改快照即红。
- R-3：`norms/` 顶层 0 份 `AGENTS-*.md`；`norms/core` / `norms/flow` / `norms/defaults` 三目录各自有明确成员；`check_norms.py` `norm-layer-membership` 与章号连续性 0 error。
- R-4：全仓 `norms/AGENTS-` 旧路径引用 0 命中（除 history / mirror 副本）；`check_norms.py` 的 `norm-ref-exists` 与 `norm-anchor-resolves` 0 error；迁移映射表落 `openspec/changes/align-norm-tiers/notes/norm-section-map.md`。
- R-5：`readiness-standards` 正文仅一处（`norms/flow/readiness-standards.md`），其余为薄指针；`inspection-standards` 原两份拷贝不存在；`check_skill_contracts.py` rc=0。
- R-6：`cli` 测试全绿（含新增「基线丢失 → blocked / 未改 → refresh」用例）；`cli/templates/norms/defaults/` 存在 6 份模板；`cli/README.md` 与 `norms/defaults/README.md` 写明基线入库口径。
- R-7：两文件对「git 归 skill / runtime 归入口 / 机器供给归 skill」的正文表述只出现一次（另一处为指针）；`check_norms.py` rc=0。
- R-8：`norms/core/AGENTS-skill.md` §三 含「加载面零参数」义务；`skill-input-contract.md` 不再复述；`check_skill_contracts.py` rc=0（I6d 不新红）。
- R-9：`agents-defaults.yaml` 中「`cli/src/hosts.ts` 读此段」断言 0 命中；`cli/src/hosts.ts` 与 `cli/README.md` 各含一句权威互指。
- R-10：`docs/reference/skill-map.md` §6.3 出现 `D-22` 且与台账编号一致；`check_docs.py` rc=0。
- R-11：`check_skill_contracts.py` 旧名面 0 命中（含新增扫描面）；`.dsh/andops.yaml` / `.dsh/machines/*.env` / `deploy/**` 中三个旧名 0 出现。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已安装 AndOps 的目标项目 | `and update` 新增 `norms/defaults/` 分发（含 `.andops-norms.json` 基线）；不改变既有 business 链路 | 否（新增面） | 无 |
| 目标项目与跨机环境 | 流程层正文（`norms/flow/`）与核心层契约经项目根 `AGENTS.md` 指针回读；跨机不可达时核心层有 `snapshot-only` 降级，流程层降级口径未定 | 否 | 待登记（见报告残余风险 1） |
