# Design

## Context

见 `proposal.md`「Why」。当前状态要点（均在本 worktree 实测）：

- `norms/AGENTS-skill.md` §三「入参表」只有一句规则 + 指针；真正的形态规则（六列、取值闭集、绑定写法）在 `skills/_shared/references/skill-input-contract.md` §二–§三。
- 该契约文件 §3.1 同时给出「脚本路径相对仓库根」与 `../_shared/...` 示例；守卫 `check_skill_contracts.py` 以 `ROOT / tokens[0]` 拼接，`../` 会越出仓库根，而 28 份入参表实际统一写 `skills/...`。
- 契约文件 §一 的缓解条款（入参表上方一行说明）无断言；`check_skill_contracts.py` 现有 I6a / I6b / I6c，无 I6d。28 份 `SKILL.md` 均已写该说明行，故缺的是守卫而非内容。
- `docs/reference/mode-matrix.md` 导语称 17 个 skill，矩阵实为 28 行；`norms/AGENTS-skill.md` §二 命名示例把 `and-machine-provision` 的动作段写作 `manage`（其 mode 为 `provision`）。
- `skills/and-article-validate/SKILL.md` 有一句复述 `norms/AGENTS-article.md` §3.5「判定只作提示，不作终审」，且同文件安全红线已有同义。
- `check_skill_contracts.py` 在 **master 上即因 `docs/reference/skill-map.md:157` 的退役术语「两件套」报红**（`norms/retired-names.yaml:112` 已登记替代名）；该问题台账未登记，但 5.1 要求三守卫全绿，故本 change 一并收口。

约束：`AGENTS.md` §六.4（A 加载 ⇒ B 加载 不成立时义务须本地完整表述）、§六.7（主题单一权威）、§六.8 Q1（作者集判定：`SKILL.md` 由 28 个 skill 跨能力产出 → 规则归 norms）；`AGENTS-skill.md` §三（正文必须含章）、§五（版本唯一锚 = frontmatter `version`）。

## Goals / Non-Goals

**Goals:**

- 入参表形态规则只有一处权威（`norms/AGENTS-skill.md` §三），且该处本地完整可判定。
- 引擎绑定路径基准唯一：仓库根 + `skills/...` 全路径，与守卫实现同基准。
- 两条既有 `[必须]` 声明各配一条确定性校验（I6d + 计数一致）。
- 文档声明的计数与示例与目录事实一致。

**Non-Goals:**

- 不改任何 skill 的运行行为、入参语义、mode 表与目录集。
- 不改 `worktree_merge_check.py`、`verify-standards.md`、`ledger.py`（属门禁/证据层，另一树并行）。
- 不处理 skill 文件版本格式口径（F-112 / F-123，需先裁方向）与上下文计量（F-118 归 D-25）。
- 不把开源的 `openspec-*` 宿主 skill 纳入能力面或计数；它们属域外，`and update` 的 `planStale()` 受管子树边界（`and-*` / `_shared`）本就不碰它们。

## Decisions

### D1 入参表形态规则上移到 norms，契约文件只留操作面

- `norms/AGENTS-skill.md` §三 新增「入参表形态」子条，本地完整表述：六列清单与顺序、每列取值闭集、两种引擎绑定形态（开关参数 / 动词族）、「参数解析段」判据（`add_argument` / `case "$1"` / `getopts`；注释与文档串里的 `--x` 不算）、路径基准。
- `skill-input-contract.md` 删除 §二–§三 规则正文，保留 §一（为什么要有表）、§四（与加载面零参数的关系）、§五（F-118 口径草案）、§六（迁移维护），首段加指针回 norms §三。
- 替代方案：把契约文件纳入 `AGENTS.md` §二 路由表，使「A 加载 ⇒ B 加载」成立。否决理由：§二 是层归属唯一权威，为一份 skill 参考文件新增层会扩大横切加载面，且与「规则归 norms / 操作面归 skill」的既有分工冲突。

### D2 路径基准统一为仓库根 + `skills/...` 全路径

- 契约 §3.1 改写为单一基准，并显式禁止 `../` 形式（附守卫拼接方式作为理由）。
- 替代方案：改守卫为「先试 `ROOT/token`，再试 `skills/token`」。否决理由：引入第二套路径规则，且 28 份入参表已全部一致使用 `skills/...`，改文档一处成本远低于改守卫并回归。

### D3 I6d 判定「表上方最近非空行含『加载面零参数』」

- 定位「入参」二级标题 → 该章第一张 Markdown 表 → 向上回溯至最近非空行，必须含 `加载面零参数`。
- 替代方案：全文搜索该字样。否决理由：会放行「写了但放在章首 / 别的章」的位置错误，形成假绿。
- 实现前置：先扫 28 份确认说明行当前位置，避免断言上线即误报。

### D4 计数一致断言落在 `check_norms.py`

- 读取 `docs/reference/mode-matrix.md` 导语声明的数字，与 `skills/and-*/` 目录数比对，不等即红。
- 替代方案：不加上限，靠评审。否决理由：本 change 的来源就是一次复审发现的同款残留（17 vs 28），无断言必然复发。
- 落点选择理由：`check_norms.py` 是规范/文档面 checker，计数声明属文档面；不放进 `check_skill_contracts.py`（后者扫描面是 skill 产物，不读 docs）。

### D5 F-122 删除复述、只留指针

- 删除 `and-article-validate/SKILL.md` 的「判定只作提示，改稿终审在人」，同句末改为 `（判据见 ../../norms/AGENTS-article.md §3.5）`。
- 替代方案：保留改写句。否决理由：§六.7 同主题单一权威；且同文件安全红线已有同义表述，无需第二处。
- 指针深度一层（§3.5 锚），符合 `AGENTS-skill.md` §四「引用 [推荐] 一层深」。

### D6 旧名措辞：保留「检查器」主体，新名作括号说明

- 改写为 `规范 / skill 契约检查器（机器读面 + 人读面，双文件实现）`。
- 理由：`retired-names.yaml:112` 只规定替代**名**，不规定句式；保留「检查器」主体可保住该行「审计门由两个 checker 承载」的原意，新名退为括号说明，读者与旧名终检一次满足。
- 替代方案：整句替换为 `机器读面 + 人读面（双文件实现）`。否决理由：丢掉「检查器」这个承载主体，审计门一栏变成抽象术语，读者需回查 retired-names 才知道指什么。

## Risks / Trade-offs

- [norms §三 变长（约 +22 行，98 → 120 行）] → 可接受：`SKILL.md` 的 ≤500 行上限不约束 norms；变长换来的是契约文件减重，横切加载面净变化接近零。
- [I6d 上线即误报] → 实现前先扫 28 份说明行位置；若个别 skill 位置不合规，同轮调整该 skill 的章内位置（不改语义）。
- [计数断言依赖 docs 路径] → `mode-matrix.md` 是 `AGENTS-skill.md` §7.2 明确指定的「唯一投影」，移动需同轮改规范；断言失败信息写明两侧实测值，便于定位。
- [F-122 删句后提示只靠指针] → 读者需点进 norms；这是 skills→norms 指针消费的既有模式（白名单允许），并已在同文件红线处保留行为约束。
- [副本面滞后] → 改完须 `and update` 再生 `.dsh/skills` 副本，再由 `check_skill_copy_sync.py` 复核；否则 git 侧会静默落后（F-92 同源风险）。

## 迭代层产物

- 目录：`dev-notes/feature/2026.11.22-align-skill-capability-surface/`（命名 = `<批次日期>-<feat_dir>`，权威 `AGENTS-docs.md` §1.8）。
- `requirements.md`：本轮 6 项改动（F-106 / F-124 / F-126 / F-127 / F-122 / skill-map 旧名）各写成迭代级需求条目，保留台账编号作为溯源锚。
- `design.md`：只做「决策索引」——指向本 change `design.md` 的 D1–D6，**不复制**规则正文（避免与 norms / 本 change 双写）。
- `test-plan.md`：unit / systest / e2e 三层各一行表态（`needed` / `waived` + 理由），表态值交人填；守卫按表态与证据核对。
- `README.md`：页脚身份锚 `**批次**` + `**change 清单**`——本 change 必须在清单内，否则准出时「孤儿 change」fail-closed（`worktree_merge_check.py` 的 `iteration_binding`）。
- 归属：这些是**迭代层文档**（`AGENTS-docs.md` §1.8），由准出流程消费，不由本 change 的代码面改写。

## Migration Plan

1. 先改 norms §三（规则正文）与 §二 示例，再改契约文件（降操作面 + 基准统一），最后加两个断言——顺序保证「规则先于守卫」。
2. 复跑 `check_skill_contracts.py` / `check_norms.py` / `check_docs.py`，三者须绿。
3. `and update` 再生副本 → `check_skill_copy_sync.py` 绿。
4. 回滚：全部为文本与断言改动，逐文件 `git revert` 即可，无数据迁移。

## Open Questions

无（F-112 / F-123 的版本格式方向与本 change 无关，未纳入）。
