# Tasks

## 1. 身份节改写

- [ ] 1.1 改写 `dev-notes/README.md:29-40`：标题改「身份权威是页脚声明」；正文给声明制最小集（`**批次**` + `**change 清单**`）与可选行（`**形态**` / `**内容面**`）；删除「`**分支**` 是迭代身份的唯一权威」句；页脚示例同步改写；判据以指针指 `norms/core/AGENTS-docs.md` §1.8。验证：`Select-String -Path dev-notes/README.md -Pattern "唯一权威"` 无「分支」相关命中，且文件内含 `**批次**` 与 `**change 清单**` 示例各一行。
- [ ] 1.2 在身份节补一句「存量页脚的旧 `**分支**` 行读入忽略、不回改」，与规范 §1.8 口径一致。验证：该句可在文件中检出，且与 `norms/core/AGENTS-docs.md:144` 表述无冲突（人工比对一次）。

## 2. 布局注释与恒等式句

- [ ] 2.1 刷新 `dev-notes/README.md:47` 布局树注释：页脚字段列表改为 `**批次**` / `**change 清单**` / 可选 `**形态**` / `**内容面**`，不再列 `**分支**`。验证：该行不含 `**分支**`，含 `**批次**` 与 `**change 清单**`。
- [ ] 2.2 改写 `dev-notes/README.md:20` 的「worktree = 分支 = feature」恒等式为「迭代与 worktree / 分支无绑定、多对多」。验证：`Select-String -Path dev-notes/README.md -Pattern "worktree = 分支"` 零命中；改写句可在文件中检出。

## 3. 复核

- [ ] 3.1 全文复核：`Select-String -Path dev-notes/README.md -Pattern "分支"` 逐条确认——每处要么是「旧行读入忽略」的说明，要么是目录名派生（`<feat_dir>` 由分支派生）的既有说明，无一处把分支当身份权威。验证：逐条列于验证报告，无遗留权威表述。
- [ ] 3.2 规范面回归：`python skills/_shared/tests/check_norms.py .` rc=0（确认本次未触碰 `norms/`），`git diff --stat` 只含 `dev-notes/README.md` 与 change 工件。验证：两命令输出入验证报告。

## Workflow follow-up

- 关闭归口：本 change 完成后 F-10 可关闭；F-153 的关闭须在验证报告中注明「`dev-notes/README.md` 一处由 `refresh-dev-notes-ledger` 完成，`norms/` 三处仍归其承接批」，由 master 侧按该口径处置，[禁止] 本 change 代为关闭 F-153。
