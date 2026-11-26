# Tasks

## 1. 只读守卫

- [x] 1.1 新增 `skills/_shared/tests/check_stray_files.py`：读 `git status --porcelain -uall` 的 `??` 项，按排除面取差集，逐条输出 path，rc=1。验收：自测 `skills/_shared/tests/test_check_stray_files.py` 5 例全绿（`temp/` 放过 / 树根件报红 / 受管面放过 / 忽略与已暂存不误报 / 反斜杠归一）。
- [x] 1.2 排除面写成脚本单一常量 `EXCLUDED_PREFIXES` 并加注释。验收：自测含「常量与期望集合一致」断言（已过）。
- [x] 1.3 用法写进脚本 docstring。验收：`python skills/_shared/tests/check_stray_files.py .` 在暂存后工作树上 rc=0（实测输出 `[stray-files] OK（无散落未跟踪件）`）。

## 2. 审计与报告

- [x] 2.1 `norms/flow/governance-standards.md` 游离物节增一句：本地执行侧未跟踪散落件按 `norms/core/AGENTS-project.md` §5.2 判「违规落点」、入本节只读清单、处置归物主。验收：`check_norms.py` 0 error（已过），且该句为指针 + 一句口径（不复述 §5.2 正文）。
- [x] 2.2 `skills/_shared/templates/governance-report.md` 游离物节加「本地执行侧 … 判违规落点、本 skill [禁止] 删除」一行。验收：`check_report_schema.py --type governance` 为**既有 red**（11 条 schema↔模板表头漂移，pre-existing）；本任务验收为「findings 数与基线相同（11）」，不新增 findings（实测 11=11）。

## 3. 准出提交纪律

- [x] 3.1 `skills/and-feature-qualify/references/verify-standards.md` 的固化步改为白名单提交（`git add -A -- <本次改动路径…>`），[禁止] 裸 `git add -A`，并引 §5.2 判据。验收：该行已改；文件内不再出现裸 `git add -A`。
- [x] 3.2 实测两态：树根放 `stray_probe.txt` → `check_stray_files.py .` rc=1 且列出该件；暂存 / 移除后 rc=0。验收：两态输出与描述一致（实测已过）。

## 4. 集成

- [x] 4.1 收口套件调用点：全仓无「收口套件」脚本（grep `收口套件` 零命中），本轮**记「调用点待接」**，在准出报告注明（任务文本允许该分支）。验收：准出报告含该记录。

## Workflow follow-up

- 待接：把 `check_stray_files.py` 接进准出 / 准入的检查序列（哪一个套件先落地就在那里接入；接入前该守卫只能手工调用）。
- 下一轮环境看管的游离物节用新判据实跑一次，确认「违规落点」与「临时件」两类分开记。
