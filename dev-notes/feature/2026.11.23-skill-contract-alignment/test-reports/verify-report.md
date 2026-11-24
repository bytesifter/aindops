# 验证报告：dedupe-input-contract-judgments

**change**：`dedupe-input-contract-judgments` · **树**：`feature/skill-contract-alignment` @ `ab5ff933` · **取证时刻**：2026-11-23 20:46

## 一、四条已收口项逐条对照（关闭依据面）

| 编号 | 登记问题（issues.md 证据） | 当前现实 | 证据指针 |
|---|---|---|---|
| F-126 | 形态规则正文落在契约 §二-§三，`norms/AGENTS-skill.md:35` 只剩一句 + 指针 | norms §三 `:35-43` 本地完整承载八条形态判据（六列 / 必填闭集 / 默认列 / 缺席闭集 / 引擎绑定 / 路径基准 / 解析段 / 两形态）；契约 `:3` 自述操作面 + 判据指针 | `e9b825a6`（norms/AGENTS-skill.md +16）；`norms/AGENTS-skill.md:35-43` |
| F-124 | 契约 `:42` 同句两基准互斥，示例把 `../_shared/...` 说成解析到仓库根下，照写必判红 | `:37` 已改反例（`../` → `[失败]` + 越根原因）；norms `:41` 明令 [禁止] `../`；守卫 `_binding_ok` 按 `ROOT / tokens[0]` 拼接，与全仓 28 份 `skills/...` 写法一致 | `e9b825a6`；`skill-input-contract.md:37`；`check_skill_contracts.py:484`（`_binding_ok`） |
| F-127 | 「入参表上方一行说明」无守卫断言（I6d 不存在） | I6d 已实现：`input_note_issues()` 全量校验 28 份，本轮取证 0 命中 | `e9b825a6`；`check_skill_contracts.py:438-476` + 文件头 `:21` |
| F-122 | `and-article-validate/SKILL.md:64` 复述「判定只作提示，改稿终审在人」且无指针 | 复述句已删；`:64` 带 `AGENTS-article.md §3.5` 指针；norms `:147` 规则正文健在（grep「只作提示/终审」SKILL.md 零命中） | `e9b825a6`；`skills/and-article-validate/SKILL.md:64`；`norms/AGENTS-article.md:147` |

**结论**：四条登记的实施面均由 `e9b825a6`（2026-11-22，change `align-skill-capability-surface`）收口，登记证据过时；admit 归档时以本报告为关闭依据。

## 二、F-145 实施面（本 change diff）

| 落点 | 处置 | 验证 |
|---|---|---|
| 契约 `:42` | 判据正文（解析段三分 + 注释不算命中）删除，并入 `:41` 指针句（补「判定结论以该节判据为准」） | 文件内 `add_argument(` / `case "$1"` 判据正文零残留；norms §三 指针在位（`:3` / `:12` / `:41` / `:58`） |
| 契约 `:32` 表头 | 「判定」→「预期判定（由 norms §三派生）」，6 行样例不动 | 表头已改，样例文本未动 |
| 守卫 `:356` | 「形态权威：契约（唯一实现面）」→「判据权威：norms §三「入参表」；样例：契约；本守卫是其实现面之一」（按 `:79` 模板） | grep 全文件：契约仅以「样例」身份出现，不再称「权威」 |
| 守卫 `:400` | I6c docstring 判据指针改指 norms §三「参数解析段判据」，删同义正文半句 | I6c docstring 无契约判据指针 |
| 副本面 | `local_copy_sync.py` 同步 `.dsh/skills/`（mirrored 2） | 副本与源一致 |

## 三、机械取证（全绿留痕）

- `check_skill_contracts.py`：**rc=0**（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / 引擎绑定 0 / 入口锚点 0 / frontmatter 0 / 模板声明 0 / 模式 0 / 收口链 0）——28 份 `SKILL.md` I6a-I6d 全绿，守卫行为未变
- `check_norms.py .`：**rc=0**
- `check_issue_ledger.py dev-notes/issues.md`：**rc=0**
- `check_demand_backlog.py dev-notes/backlog.md`：**rc=0**
- 原始输出：`checker-evidence.txt`（同目录）

**最后更新**：2026-11-23
**版本**：0.1
