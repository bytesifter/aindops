# Design

## Context

动机与范围见 `proposal.md`。本设计只解「怎么落地」。

- 规范体系结构：根 `AGENTS.md`（路由表 + §六 元规则）+ `norms/AGENTS-*.md`（11 个）+ `norms/agents-defaults.yaml`。
- `and-norm-audit` 契约（`openspec/specs/and-norm-audit/spec.md`）已要求「运行时发现规范体系自带的一致性校验脚本——不写死其路径——或使用等价 lint」。**R1 即兑现该条**，不改契约。
- 既有可复用先例：
  - `skills/and-openspec-upstream-audit/lint.py`——skill 侧确定性检查器，JSON 输出 + exit code，SKILL Step 1 用绝对路径调用，frontmatter `metadata.cliHelp` 声明。
  - `skills/_shared/tests/check_*.py`——独立守卫脚本，收口时手跑，结果记测试报告。
- 部署事实：`and update` 将 `skills/` 下 `and-*` 与 `_shared/` 拷贝到目标项目 `.opencode/skills/`；下游根 `AGENTS.md` 为**指向 AndOps 仓库**的指针（`cli/templates/AGENTS.md.template`）。故「声明 + 脚本」只要都落在 AndOps 仓库，自审与下游审计均可达。

## Goals / Non-Goals

**Goals:**

- 给规范文件层补回一个**单一权威、可被运行时发现、可被收口跑到**的确定性一致性检查器。
- 检查项全部可追溯到规范条款（§六 家族 / 语言政策），不制造隐性规则。
- 让 `and-norm-audit` Step 1 从「AI 兜底」回到「脚本判定」。

**Non-Goals:**

- 不修正 `norms/` 现有漂移（旧 skill 名、边界待裁决项）——留 S2。
- 不改 `and-norm-audit` 行为契约、不改任何 spec（`skip_specs`）。
- 不引入**尚无规范条款**的检查（如旧脚本 #15、skill 名解析检查）——见 Decisions 5/6。
- 不重建被删的 git hooks / pre-commit 机制（仓库已全局弃用 `.githooks/`）。

## Decisions

**1. 拓扑取 R1（规范体系自带 + 规范内声明），而非 R2（skill 自带 lint）。**

- 理由：spec 原文「运行时发现**规范体系自带**的一致性校验脚本」描述的就是 R1；选 R1 = 兑现既有契约、**零 spec 改动**。脚本置于规范体系内可**同时**服务审计与收口闸门（R2 的 skill 私有 lint 只能被审计触发，做不成收口闸门）。
- 备选 R2：与 `and-openspec-upstream-audit` 完全同构、随 skill 分发，但需改 spec 措辞，且检查器无法自然接入收口套件。
- 备选旧路径 `.githooks/`：仓库已删 hooks、`core.hooksPath` 为空，不复建。

**2. 检查器物理落点：`skills/_shared/tests/check_norms.py`。**

- 理由：与现有守卫 `check_*.py` 同形（独立脚本、收口可跑、结果可记报告）；位于 `_shared/` 随 `and update` 分发。
- 备选 `skills/_shared/check_norms.py`（AGENTS-skill.md §六「共享机制 → `skills/_shared/*.py`」的字面落点）：语义上它是「机制」而非「测试」。取舍：`tests/` 更能表达「守卫」，且与同类脚本同居一处；**已在文件头注释声明其落点归属**，避免与 §六 落点表冲突（若评审倾向 `_shared/` 顶层，本决定可平移，不影响其他决定）。

**3. 声明落点：根 `AGENTS.md` §六（元规则旁），一行。**

- 理由：§六 是「规则的规则」，检查器是 §六 的机器守卫；`and-norm-audit` Step 0 必读根 `AGENTS.md`；§二 是「层归属」权威，检查器非层成员，不宜入 §二 表。
- 声明形态：固定锚短语（供机器匹配）+ 路径 + 一句用途，例如：

  ```
  > 本节规则的机器可判定部分由规范体系自带检查器 `skills/_shared/tests/check_norms.py` 守护
  > （供 and-norm-audit Step1 与收口套件按绝对路径调用；检查项与其规范依据见脚本内）。
  ```

- 单一权威：脚本路径**只在此声明一处**，SKILL 与收口套件均不复制该路径（经声明间接）。
- 合规性：§六.8「脚本不进规范」指脚本**正文**不入规范文档；此处仅一行**指针**，与 §二 尾注（指向 skill 私有标准）同类，不违规。

**4. 发现协议（Step 1 落法）。**

```
读规范体系根 AGENTS.md
  → 匹配「规范一致性检查器」声明
  → 取声明中的相对路径，相对规范体系根解析为绝对路径
  → 运行（传入规范体系根）→ 消费 JSON（findings[] + summary）
找不到声明：声明缺位并提示，不用 AI 假判确定性项（对齐 and-openspec-upstream-audit「不退回内置定义」）
```

**5. 检查清单（旧 15 项处置 + 新增），每条附规范依据。**

| 新检查 | 维度 | 规范依据 | 处置来源 |
|--------|------|----------|----------|
| 层归属双向一致（读 §二 枚举成员） | ① | §六.1 | 旧 #5/#7 泛化 |
| 引用目标存在 + `§x.y` 锚可解析 | ② | §六.4 | 旧 #13 强化 |
| 章号连续性 | ④ | ④ 通用项口径（`references/audit-dimensions.md` 已声明） | 旧 #9 |
| 元数据齐全且不重复 | ⑥ | §六.2 | 旧 #12 |
| 无加粗承担模态 | ⑦ | §六.3 | 旧 #11 |
| 无散文 `SHALL`/`MUST`（豁免：语言 §七 RFC2119 表 / 反引号 token / 代码块） | ⑦ | §六.3 | 旧 #14 |
| 无 `CRITICAL`/`IMPORTANT`/`WARNING` 类强调英文词 | ⑦ | 语言政策 §四（禁止中英文夹杂） | 旧 #8 |

- **删除**旧 #1（一次性遗留守卫）、#2/#3/#4（grep 字面小节标题，脆）、#6（一次性改名守卫）——均非稳定不变量。
- **保留为 advisory（非阻断）**：旧 #10 heredoc/环境示例平台提示（依据 §六.6「环境相关示例标平台」），可靠判定难度高，只提示。
- **检查器自配置**：不写死 `norms/`，读 §二 得成员集——同时即 ① 判定，且满足「不写死规范路径」。
- **豁免实现**：跳过 fenced code block 内的 `#`/模态词/`SHALL`，避免误报（旧脚本 #9/#14 已用此法）。

**6. 不纳入本变更的检查（延迟）。**

- 旧脚本 **#15**「skills 不得硬编码 `AGENTS-*.md` 文件名」：该规则在现有 `norms/` **无对应条款**，纳入即制造隐性规则（违 P1）。先裁决规则归属，再加检查。
- **skill 名引用解析**（如 `validate-article` 须存在）：技术可判，但**无规范条款**直接覆盖（旧审计把它归 ⑧ 语义项，非确定性项）；同理延迟。→ 即「每条检查必引条款」这一治理约束的**具体体现**。

**7. 输出契约：JSON + exit code，对齐 `lint.py`。**

- JSON：`{ "normRoot", "findings": [{ "dim", "rule", "file", "line", "issue", "severity" }], "summary": { "errors", "warnings" } }`。
- exit：有 `error` → 非零；仅 `warning`/advisory → 零。便于收口套件与 Step 1 直接消费。

**8. 闸门接线：独立脚本 + 薄 pytest 封装。**

- 新增 `skills/_shared/tests/test_check_norms.py`（薄封装：调 `check_norms.py` 并断言 exit 0），使现有收口命令 `python -m pytest skills/_shared/tests …` **自动覆盖**检查器——比旧 `check_*.py`「仅手跑」的范式**更强**（真闸门）。
- 备选：仅手跑并记报告（等同旧范式，弱）。取舍：本变更目的是「闸门」，取强式。

**9. 无 spec 改动（`skip_specs`）。**

- 变更触碰根 `AGENTS.md`（规范内容）→ 按 §六.9 走 `skip_specs`；`and-norm-audit` 行为契约不变，`specs` 产物置 `skipped`。

## Risks / Trade-offs

- **声明是散文行，机器匹配脆弱** → 用固定锚短语 + 单行；`check_norms.py` 自身的 #① 可顺带校验声明存在（自举）。
- **检查器与 §六 漂移（新增规则无检查 / 新增检查无规则）** → 「每条检查必引条款」写入脚本内映射表；由 `and-norm-audit` 审计（② 可达 + 治理约束）周期性兜底。
- **下游路径解析失败**（指针指向 AndOps 仓库） → 声明与脚本同在 AndOps 仓库，解析基准 = 规范体系根；同时 `_shared/` 经 `and update` 下发为第二可达路径。
- **章号检查误报**（代码块内 `#` 注释） → 跳过 fenced block。
- **中英夹杂词表误伤**（合法技术术语） → 词表只收明确强调词（CRITICAL/IMPORTANT/WARNING），不泛化。
- **`.opencode/skills/_shared/` 副本过期** → 既有 `check_skill_copy_sync.py` 已覆盖；落地后跑 `and update`。

## Migration Plan

1. 新增 `skills/_shared/tests/check_norms.py`（含条款映射表、JSON 输出、exit code）。
2. 根 `AGENTS.md` §六 加一行检查器声明。
3. `skills/and-norm-audit/SKILL.md` Step 1 改写为「读声明 → 绝对路径运行 → 消费 JSON」。
4. 新增 `skills/_shared/tests/test_check_norms.py` 薄封装。
5. 跑收口套件（`python -m pytest skills/_shared/tests`）确认检查器通过；`and update` 刷新 `.opencode/skills/_shared/` 副本。
6. 回滚：整体 revert 本变更提交即可（无数据/迁移状态）。

## Open Questions

- 检查器落 `tests/` 还是 `_shared/` 顶层（决定 2 的取舍）——不影响其他决定与任务分解，可评审时定。
- 是否把「规范体系 SHALL 自带并声明检查器」升格为 §六 的**新元规则**（当前只落一行声明，非元规则）——属可选强化，可在本次或后续定，不阻塞 S1。
