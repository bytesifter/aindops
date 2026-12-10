# 迭代需求：docs-norms-conformance

- 分支：feature/docs-norms-conformance
- 批次：2026.12.09

## 需求清单

- R-1 内容面路由闭集纳入 `implementation` 与 `upstream` 两面，各绑定既有审计能力（对应 change `complete-content-face-routing`）
- R-2 内容面路由增「排除留痕」义务：任一取值不纳入时须写理由与可判定的复议触发点
- R-3 内容面取值闭集收为单一权威：迭代页脚取值与无审计面口径只指针路由表，不再各自维护列表
- R-4 `docs/technical/` 五篇 README 各含「决策摘要」组成（结论 / 理由 / 被否替代）
- R-5 五篇各以上游架构**章节锚**引用 `docs/architecture/system-model.md` §N
- R-6 「决策摘要组成」与「上游章节锚」成为可复核断言（目录不存在即跳过，不报错）
- R-7 `dev-notes/host/<hostname>/` 内部结构成文为四类落点（`runs/` / `rollback/` / 主题 md / 台账副产物）
- R-8 主机专属文档按主机名寻址：原 `windows-frontdoor/` 主题目录消除，文档归位至主机目录
- R-9 存量归位不损内容：迁位用 `git mv` 保历史，旧路径引用有映射与记因
- R-10 `pick_n` 语义在规范内统一为「取数提示位」（`norms/` 域不再出现「取数上限」）
- R-11 产品 tag 命名口径统一为无前缀，规范 §5.3 与兼容表 §7 同词，历史映射表不动
- R-12 tag 命名守卫：存在产品形态 tag 才校验命名，无 tag 的项目跳过
- R-13 F-111 判据脱管结论留档（原对象已迁出 `docs/**`，不回改文件）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P2 | 台账 F-14（36/P2）；闭集缺项导致的审计落空是长期面，非当轮阻断 |
| R-2 | P2 | 与 R-1 同笔；把「沉默缺项」变成留痕判据，属判据补全 |
| R-3 | P2 | 与 R-1 同笔；三处闭集分叉是「加一个面要改三处」的扩散源 |
| R-4 | P2 | 台账 F-154（38/P2）；读者取决策须通读正文 |
| R-5 | P2 | 与 R-4 同笔；技术方案层是文档体系唯一无锚层 |
| R-6 | P1 | 无断言则 R-4/R-5 只修存量、下一篇照缺（治根要求，见迭代 design D2） |
| R-7 | P1 | 台账 F-155（38/P2）；涉及 32 份证据面文件的位置，定义缺失会让后续文档继续落非标目录 |
| R-8 | P1 | 与 R-7 同笔；主题目录存在即主指引失效口径不可执行 |
| R-9 | P1 | 与 R-7 同笔；证据面迁位的断裂风险是本次最高代价项 |
| R-10 | P2 | 台账 F-113（37/P2）；单处措辞矛盾，修复面一行 |
| R-11 | P2 | 台账 F-110（35/P2）；三方口径不一致，改文本成本最低 |
| R-12 | P1 | 无守卫则 R-11 只让本次一致，下次手工打 tag 仍漂（治根要求） |
| R-13 | P2 | 台账 F-111（32/P2）；只留档不改文件，供 master 侧关闭 |

## 判据摘要

- R-1：`norms/core/closeout-orchestration.md` §三 表中含 `implementation` / `upstream` 两行，各绑定 `aind-implementation-audit` / `aind-upstream-audit`；快照与源 SHA 对拍 rc=0
- R-2：该节含「排除留痕」义务句（可判定句式、无条数判据）
- R-3：`AGENTS-docs.md` §1.8 与 `gate-rubric.md` 均改为指针 §三；两处不再出现取值闭集字面量（grep 命中 0）
- R-4：五篇 README 各含 `## 决策摘要`，每条决策三要素齐备；`check_docs` 通过
- R-5：五篇各含 `system-model.md` §N 锚；`check_docs` 通过
- R-6：夹具三态——无 `docs/technical/` 目录 → `skipped`；有目录但缺组成/锚 → 报两条 finding；合规 → 通过
- R-7：`dev-notes/host/LAPTOP-54A5IK37/` 下 `runs/` 23 份、`rollback/` 2 份、根下 3 份 `review-*.md` + `windows-frontdoor.md` + 3 份台账副产物
- R-8：`dev-notes/host/` 顶层只有 `LAPTOP-54A5IK37` 一个目录；`windows-frontdoor.md` 在位
- R-9：改动面含 24 项 `git mv`（status 记 `R`）；迁位文件内容逐字未变
- R-10：`norms/` 全域 grep「取数上限」0 命中
- R-11：§5.3 与 `compatibility.md` §7 载体列同词（无 `v` 前缀）；历史映射表三行未改；`git tag -l` 仍为 `1.0.0` / `1.1.0` / `1.2.0`
- R-12：夹具三态——无 tag → `skipped`；`v1.0.0` → 报红；`1.2.3` → 通过
- R-13：迭代 README 与 `align-product-tag-naming` design 均含判据脱管结论与三处实测

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已装 AINDops 的项目（经 `aind update` 分发） | 规范与默认布局口径更新：`host/<hostname>/` 内部结构（四类落点）、产品 tag 无前缀口径、内容面闭集扩两项；新增两项文档断言的检查器行为（无 `docs/technical/` 或无 tag 时跳过） | 否 | 无（随 `aind update` 分发，不需要下游自建 change） |
| 本仓自身 | 无新增契约义务 | 否 | 无 |
