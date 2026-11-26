# Proposal

## Why

`norms/core/AGENTS-project.md` §5.2 已经规定「项目所有临时资源统一存放于 `temp/`；任务收尾、提交前 [必须] 清理；[禁止] 在项目根目录创建或散落临时文件」，`.gitignore` 也已含 `temp/`。但这条规则**没有任何消费方**：全仓 grep `§5.2` 只命中定义处；没有 checker 断言树根散落件；tidy 的游离物节只记「入口自保护」；qualify 的 `git add -A` 还可能把未跟踪件带进分支。

结果就是 2026-11-16 的实测：`temp_norms_master.txt` 16:15 落在仓库根，admit 记异常、tidy 记异常、discard 不作候选，最后由人手动删除；三个 skill 互推三轮无人负责。这不是「无主对象」，是**有主（§5.2）但无牙**。

## What Changes

- 新增只读守卫 `skills/_shared/tests/check_stray_files.py`：扫工作树内**未跟踪件**（`git status --porcelain -uall`），把不在 `temp/`、不在忽略面、不在受管声明面（`.agents/`、`.dsh/`、`.opencode/`、`manifests` 等）的件判为「散落违规」，rc=1 并逐条输出 path；供准出 / 收口套件调用。
- `norms/flow/governance-standards.md` 的游离物节增一句：只读清点按 §5.2 口径判定「违规落点」，不再以「入口自保护」放行；处置仍交物主（人不代删）。
- `skills/and-feature-qualify/references/verify-standards.md` 的提交前置改为**白名单提交**：`git add -A -- <本次改动路径>`（来自 change 工件 / tasks 的触碰面），[禁止] 无路径的 `git add -A`；并在准出报告里列「被排除的未跟踪件」。
- `skills/_shared/templates/governance-report.md` 的游离物节补「判据引用 §5.2」一行指针（不复述正文）。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9）；本 change 新增只读守卫、改看管审计口径与准出提交纪律，无 spec 级行为声明。`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 新增：`skills/_shared/tests/check_stray_files.py`（只读守卫，纯标准库）。
- 规范：`norms/flow/governance-standards.md`（游离物判据指针）、`skills/_shared/templates/governance-report.md`（报告节脚注）。
- skill：`skills/and-feature-qualify/references/verify-standards.md`（提交前置白名单）。
- 不涉及模型（不增生命周期对象类型），不改 `.gitignore`（`temp/` 已在）。

## 触碰路径

```text
skills/_shared/tests/check_stray_files.py
norms/flow/governance-standards.md
skills/and-feature-qualify/references/verify-standards.md
skills/_shared/templates/governance-report.md
```
