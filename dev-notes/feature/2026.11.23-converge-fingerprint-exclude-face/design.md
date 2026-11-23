# 迭代技术方案：converge-fingerprint-exclude-face

- 分支：feature/converge-fingerprint-exclude-face
- 批次：2026.11.23

## 背景与约束

- 排除面原五段（`test-reports` / `governance` / `archive` / `docs` / `articles`）按路径段匹配，硬编码于 `worktree_merge_check.py`；规范 §3.2 与实现各自手抄清单，两权威漂移（F-93 分叉病灶）。
- F-139 已交付 `fingerprint_scheme` 三态可比 + bootstrap 双指纹通道——改排除面自动换口径、存量证据如实报 `incomparable`；本迭代是第一个消费该通道的 gate-changing change。
- 默认值分离先例：`ledger.py` priority 段（读 `agents-defaults.yaml` + 内置兜底同值）、`volume_report.load_budget` 极简解析（不引入 PyYAML 依赖）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 排除段四增量：`tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md`（文件名路径段） | 命中面已核（全仓无同名误伤）；符合实现侧「无实测失败不扩，出现即扩」既定政策 | 整目录排除 `openspec/changes`——会把被验证对象（proposal / design / specs delta）一并出树，否决 |
| D2 | 单一权威落 `agents-defaults.yaml` `fingerprint.excludes`；实现读取 + 兜底同值 + parity 单测 | 默认值分离（AGENTS.md §六.5）+ 引用化（§六.10）；规范正文只指针不复述 | checker 正则解析规范正文抽清单——措辞变化即红，脆弱，否决 |
| D3 | 规范 §3.2 三句式改写（指针 + 语义判据 + 三件套保持计入） | 消灭第二手抄清单；追认 F-27（docs/articles 出树）为规范明文 | 规范维持旧口径等实现回改——F-27 裁决已在 master 生效，否决 |
| D4 | 存量证据不迁移：`incomparable` 如实报红，重取即愈 | F-139 既定语义；口径留痕可诊断 | 批量重签存量证据——改写历史证据事实源，否决 |
| D5 | 三件套保持计入不动 | faf43de 教训（被验证对象已变而证据照旧即诚实性损失） | 三件套出树——放弃唯一能抓「计划变了证据没跟」的机械面，否决 |

## 关键取舍

- 取「记账面出树」换每轮准出省一轮全量重验（实测 ~49 分钟/轮）；代价：勾任务进度真实性改由 completeness 判定守卫（指纹不再覆盖）——该守卫面本就存在，无净损失。
- 取「scheme 切换」换口径可观测；代价：本迭代收口前按新口径取证一轮（bootstrap 双指纹留痕），一次性成本。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 分发目标项目 | 随分发继承新排除面与 parity 守卫；存量证据按新口径重取 | 否 | 无 |
