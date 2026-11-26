# Design

## Context

- `norms/core/AGENTS-project.md` §5.2 已规定临时资源统一 `temp/`、提交前清理、禁止根目录散落；`.gitignore:24` 有 `temp/`。
- 该规则零消费方：无 checker、tidy 只记「入口自保护」、qualify 的 `git add -A` 可能夹带未跟踪件。
- `skills/_shared/templates/governance-report.md` 已有「声明落点之外的游离物（物主清理 · 验收）」节——审计面存在，缺判据引用。
- 本迭代已定：**不新增生命周期对象类型**（`temp/` 即落点声明），只补执行面。

## Goals / Non-Goals

**Goals:**

- 散落件在准出前被机械发现（可判、可列、可复核），而不是靠人眼扫 `git status`。
- 提交不再夹带未跟踪件（尤其 `git add -A` 的整树暂存）。
- 报告的游离物节把「违规落点」与「临时件」两件事分开记。

**Non-Goals:**

- 不增 `scratch` 对象类型（模型不动）。
- 不自动删除任何散落件（处置归物主，人确认）。
- 不改 §5.2 正文（判据已在，只补引用）。

## Decisions

### D1 新增独立只读守卫，而非扩 `check_docs.py`

`check_docs.py` 的职责是文档结构与落点；把「工作区散落件」塞进去会让两条判据耦合。新脚本 `skills/_shared/tests/check_stray_files.py` 只做一件事：列出违规未跟踪件并 rc=1；由收口套件按需调用。

### D2 判定口径：`git status --porcelain -uall` 的 `??` 项做差集

排除面 = `temp/`、被忽略（`git check-ignore` 成立）、受管声明面（`.agents/`、`.dsh/`、`.opencode/`）、工作台自身（`openspec/changes/`）；`dev-notes/feature/` **保留**（迭代产物随分支）。口径与「并行判据」的排除面保持一致，避免两套排除清单。

### D3 准出改白名单提交，而非 `git add -u`

`git add -u` 漏掉新增文件；`git add -A` 又夹带全部未跟踪件。正确形态是**按本次改动路径**提交：路径集来自 change 工件的 `## 触碰路径` 与 tasks 的上限集合，命令写成 `git add -A -- <路径…>`。

## Risks / Trade-offs

- [Risk] 受管面清单随宿主演进漂移 → Mitigation：清单作为脚本单一常量并带注释；新增宿主面须同轮改脚本，`check_stray_files.py` 自测含清单断言。
- [Risk] 准出时存在「故意留着的未跟踪件」（如新 skill 未 add）被误报 → Mitigation：报出后先 `git add` 该件再跑；脚本只报不删。
- [Trade-off] 白名单提交比 `git add -A` 多一步路径推导 → 换来「提交内容可预期」，且与 `## 触碰路径` 声明同源，顺带验证声明准确性。
