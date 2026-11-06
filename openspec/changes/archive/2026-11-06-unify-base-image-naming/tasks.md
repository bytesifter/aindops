# Tasks

## 1. 正文词面统一（`norms/AGENTS-deploy.md`）

- [x] 1.1 替换 §三 两处：`warm` 条「镜像清单全集（构建 base + 运行期镜像）」→「构建基础镜像 + 运行期镜像」；§3.2 保留集条「（构建 base + 运行期，…）」与「`FROM` 引用的 base 镜像」→ 对应「基础镜像」写法。验证：`Select-String -Path norms/AGENTS-deploy.md -Pattern '构建 base|base 镜像'` 在 §三 范围内零命中；两处句子断句与括注结构未变（逐句通读对比）。
- [x] 1.2 替换 §十 三处：:267「构建期 base 拉取」→「构建期基础镜像拉取」；:273 应用半括注「应用镜像 / base 镜像 / 部署清单」→「应用镜像 / 基础镜像 / 部署清单」；:278「构建期 `FROM` 的 base」→「构建期 `FROM` 的基础镜像」（`FROM` 关键字原样保留）。验证：`Select-String -Path norms/AGENTS-deploy.md -Pattern '构建期 base|/ base 镜像 /|的 base [必'` 零命中；`Select-String -Pattern 'FROM'` 显示 `FROM` 未被改写。
- [x] 1.3 本文件正文改完后同批升级尾部元数据：`最后更新` 取改动当日、`版本` 4.2 → 4.3。验证：`Get-Content norms/AGENTS-deploy.md -Tail 4` 显示新日期与 4.3；`python skills/_shared/tests/check_norms.py . --format text` 对 `norm-metadata` 零 finding。

## 2. 术语索引对齐（`norms/AGENTS-glossary.md`）

- [x] 2.1 词条名「应用 base 镜像」改为「应用基础镜像」；该行的一句话辨识与 `./norms/AGENTS-deploy.md` §十 指针**保持原样**（不复述定义、不改指针）。验证：`Select-String -Path norms/AGENTS-glossary.md -Pattern 'base 镜像'` 零命中；`check_norms.py` 的 `norm-anchor-resolves` 对该行零 finding（§十 仍可解析）。
- [x] 2.2 同批升级该文件尾部元数据：`最后更新` 取改动当日、`版本` 0.10 → 0.11。验证：`Get-Content norms/AGENTS-glossary.md -Tail 4` 显示新日期与 0.11；`check_norms.py` 的 `norm-metadata` 零 finding。

## 3. 回潮守卫（`norms/retired-names.yaml`）

- [x] 3.1 在 `retired:` 末尾新增词级旧名条目（沿用文件既有注释分组写法，放在「文件名级旧名」之后另起一组）：`old: base 镜像`、`new: 基础镜像`、`since: 2026-11-05`。验证：`python skills/_shared/tests/check_skill_contracts.py` 输出 0 处命中、退出码 0（旧名扫描面已无该写法）；`python skills/_shared/tests/check_skill_contracts.py --check-allow` 报告 0 处问题。
- [x] 3.2 验证条目真的能拦回潮（不改动任何文件）：以台账同一正则 `(?<![a-z0-9-])base 镜像(?![a-z0-9-])` 对合成串自测——命中「应用 base 镜像」「构建 base 镜像」，不命中「base-definition.md」「base clone」「`FROM` base」。验证：一次性 `python -c` 断言的输出逐项为预期（命中 2 / 不命中 3）。

## 4. 集成校验与门禁回勾

- [x] 4.1 全量跑一遍规范一致性检查器与契约守卫：`python skills/_shared/tests/check_norms.py . --format text` 退出码 0、`errors=0 warnings=0`；`python skills/_shared/tests/check_skill_contracts.py` 0 处命中。验证：两条命令的实际输出与退出码符合上述预期。
- [x] 4.2 重跑 `and-norm-audit` 覆盖本次改动，重点两维：**④ 内部一致性**（`norms/` 内「基础镜像」是否已是唯一写法，判定从 `待确认` 翻 `通过`）与 **③ 边界与重复**（glossary 词条名替换未把定义正文拉回索引）。验证：产出逐维度判定板，④ 与 ③ 均为 `通过` 且 `norms/AGENTS-deploy.md`、`norms/AGENTS-glossary.md` 内「base 镜像」零命中。
- [x] 4.3 回勾 `openspec/changes/align-runner-image-ownership/tasks.md` 的 task 3.2（其审计门禁在等这次统一），并把该条验证文字与本次实际结论对齐。验证：`openspec instructions apply --change "align-runner-image-ownership" --json` 的 progress 为 `complete: 12 / remaining: 0`。

## Workflow follow-up

- 归档次序：本 change 的 4.3 会改写 `align-runner-image-ownership` 的 `tasks.md`，因此**必须**先把 ③ 的 3.2 勾掉、再归档 ③，最后归档本 change；顺序颠倒会让 4.3 落到已归档的副本上。
- 两条 change 同属 `feature/add-runner-go-image` 一分支，收口与准入走 `and-feature-qualify` / `and-feature-admit`。
