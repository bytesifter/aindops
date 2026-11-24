# 迭代技术方案：ledger-reliability-norm-surface

- 批次：2026.11.23

## 背景与约束

- 台账事件流架构已落地：事实面 = `dev-notes/ledger/events/` append-only JSONL，两本 md 为 `ledger.py render` 只读投影，唯一写入口 = `append`（committer = ledger CLI），checker 以「投影 ≡ render」对拍守卫。
- 约束：不改台账数据面（events / 投影一字不动）、不动 `AGENTS-deploy.md:264` 红线正文、不改守卫脚本逻辑；规范侧措辞改动不得破坏 `check_norms.py` / `check_docs.py` 现有断言。
- 四个 change（`align-norm-surface-with-ledger-projection` / `converge-ledger-close-owner-wording` / `dedupe-ledger-participation-restatement` / `fix-ledger-append-render`）同一树实施，人工确认已裁决四个对齐点。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | §1.8 台账页条一次编辑承载投影口径与 close 归口两个维度（裁决 1-a），主 change 与 `converge-ledger-close-owner-wording` 的 tasks 指向同一 diff | 同句两改必然互相覆盖 | 分两次编辑被否：措辞互相覆盖 + 合并冲突 |
| D2 | 列语义 / 闭集 / 生命周期权威 = 事件流引擎 + `ledger-contract.md`，投影头仅呈现（裁决 2-a） | 「文件自身作为单一权威」与「只读投影」语义冲突，不能只加注 | 保留「写在文件自身 + 注投影性质」被否：双权威未消除 |
| D3 | `dev-notes/` 顶层新增「机器维护固定面」类别承载 `ledger/`、`raw/`（裁决 3-b） | 台账页（人工单文件）与事件流目录（机器目录树）性质不同 | 白名单扩四处被否：稀释「每次动作一个子目录」例外语义 |
| D4 | 三处随包复述按「规范口径降指针、私有执行面保留」拆分降级（裁决 4） | 整段删除会丢失承接反查 / 单写者禁令等 skill 私有义务 | 整段删除被否：动作义务无承载 |
| D5 | 实施顺序：主 change → close-owner（同 diff）→ 三处降指针（指针目标措辞定稿后）→ F-140 验证（独立） | 指针必须指向定稿后的权威措辞 | 并行实施被否：指针目标漂移 |
| D6 | F-140 走验证型：证据 = 代码指针 + 5 笔 dispatch 公共链提交 + 现场三 checker 复跑 | 修复已由 `16202766` 落地，缺的是显式闭环而非实施 | 重复实施被否：改动已存在，重写无意义 |

## 关键取舍

- 放弃「本迭代顺带修 `check_norms.py` 模态闭集断言」：模态校验缺口（`[可]` 不被拦）属守卫扩展，另行走台账登记；本迭代只修文本残留，收窄触碰面。
- 放弃「`ledger-contract.md` 三段承接细节保留在契约内便于读者」：契约自述「不复述格式判据」，保留即自相矛盾；代价 = 读者多跳一层指针，符合引用纪律一层深。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（经 `and update` 机械继承） | 否 | 无 |
