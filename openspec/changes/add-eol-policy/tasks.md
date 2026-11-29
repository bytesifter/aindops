# Tasks

文档影响：豁免文档任务——`.gitattributes` 逐条自带理由注释，它本身就是策略的声明面；`docs/` 与 `norms/` 无承载行尾策略的条文（实测检索「行尾」「autocrlf」「gitattributes」零命中），不为一条工程配置新造规范条。

## 1. 策略声明

- [x] 1.1 新建仓库根 `.gitattributes`：`* text=auto eol=lf` + 二进制后缀 `binary`（`*.png` / `*.jpg` / `*.jpeg` / `*.gif` / `*.ico` / `*.zip` / `*.gz` / `*.pdf`）+ 逐条理由注释；验证：`git check-attr text eol -- skills/_shared/data_plane.py` 输出 `text: auto` 与 `eol: lf`，`git check-attr text -- <任一匹配后缀文件>` 输出 `text: unset`
- [x] 1.2 复核二进制名单：逐条统计仓内实际匹配文件数；验证：每条给出计数，计数为 0 的后缀在文件内注释标「预置（当前无实例）」，不留无注释条目

## 2. 索引归一

- [x] 2.1 跑 `git add --renormalize .` 让索引按新属性重算；验证：`git diff --cached --ignore-cr-at-eol --stat` 为空（纯行尾差为零内容差）
- [x] 2.2 归一后逐条核对差异性质；验证：若 `git diff --cached --ignore-cr-at-eol` 仍有输出，立刻停下报告（说明有文件被 `text=auto` 误判为文本），不得带着内容级差异继续
- [x] 2.3 索引面终态复核；验证：`git status --porcelain` 为空（含工作区），`git ls-files --eol` 中 `i/crlf` 计数 = 0

## 3. 验收与迁移说明

- [x] 3.1 三列读面留痕：`git ls-files --eol` 的「索引 / 工作区 / 属性」三列抽样（文本类 20 份；二进制因仓内 0 实例改以 `git check-attr` 对后缀路径取证并记 N/A）；验证：索引面 `i/crlf` = 0、属性列全 `text=auto eol=lf`，并以「删除 + 重新检出」实证单文件转 `w/lf`（存量检出仍 `w/crlf` 属预期——策略在下次检出时生效）；结论写入本迭代 `test-reports/consistency-report.md`
- [x] 3.2 工作区形态变更但内容不变；验证：`git diff --ignore-cr-at-eol --stat` 为空，且 `git status --porcelain` 为空
- [x] 3.3 写迁移说明（不改他人工作区）：旧 clone 如何采纳 LF（重新检出或 `git rm --cached -r . && git reset --hard`）/ 编辑器保存 CRLF 会立刻显示为已修改（预期反馈）/ 不重写历史；验证：三条均落在 `test-reports/consistency-report.md`

## 4. 复核

- [x] 4.1 六检查器全绿；验证：`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_docs.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 均 rc=0
- [x] 4.2 边界复核；验证：本 change 的改动集只含 `.gitattributes` + 本 change 工件的勾选与本迭代证据件（`test-reports/consistency-report.md`），`git diff --name-only` 无 `.gitignore`、无历史重写痕迹

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-26。
- 若将来要把「索引面零 CRLF」接进准出门禁（新增一条 `git ls-files --eol` 扫描断言），归准出门禁接线类 change 处理，不在本条范围。
