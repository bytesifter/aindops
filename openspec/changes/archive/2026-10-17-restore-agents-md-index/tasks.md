# Tasks

> **本 change 无上游细化链依赖**：内容为"恢复既有规范文件"，无新设计，不涉及 `./norms/AGENTS-project.md` §6.3 的愿景 / 架构 / 技术方案各层；上游各层缺位不影响本次，显式标注于此。
>
> 本文档变更无需更新：本 change 仅恢复根 `AGENTS.md`（规范体系索引）自身，不涉及对外接口 / 用户可见行为 / 配置项 / 架构模块结构 / 愿景路线图 / 安装部署 / 破坏性变更——`./norms/AGENTS-docs.md` §三 映射表逐行无命中，故落本豁免声明。
>
> 三类任务归类：本 change 为**规范内容变更**，无代码功能点，"代码实现"类为空；"文档更新"落 §1，"测试编写"与回归验证落 §3。tasks.md 只装本迭代任务，[禁止] 收口 / 归档 / 推送 / 合并类指派。

## 1. 恢复根 `AGENTS.md`（文档更新）

- [x] 1.1 记录恢复前基线，留下 before 证据：运行 `python skills/_shared/tests/check_norms.py .`；验证：输出 `errors=28`（§二 缺位 1 + 锚失联 26 + 元数据 1）、exit 1
- [x] 1.2 定向恢复根 `AGENTS.md`：执行 `git checkout ca18e43^ -- AGENTS.md`；验证：`git status --short -- AGENTS.md` 显示 `M AGENTS.md`
- [x] 1.3 确认**未**触碰同一提交的其他产物（`ca18e43` 为混合提交）：验证：`git status --short -- openspec/changes/align-machine-image-reclaim-guard` 无输出，且仓内无新增删除项
- [x] 1.4 核对 §二 层成员与 `norms/` 现状一致（12 个 `AGENTS-*.md`；`agents-defaults.yaml` 不入该表）；验证：`check_norms.py` 无 `norm-layer-membership` error
- [x] 1.5 核对文末元数据保持原文、**不递增**（`最后更新：2026-10-08`、`版本：4.7`，见 `design.md` D3）；验证：`check_norms.py` 无 `norm-metadata` error，且全文各字段仅出现 1 次
- [x] 1.6 复核 §二~§六 六节齐全、非指针式；验证：根 `AGENTS.md` 含 `## 二、`~`## 六、` 全部小节标题

## 2. 文档影响复核

- [x] 2.1 逐行比对 `./norms/AGENTS-docs.md` §三 映射表，确认无遗漏命中（尤其「架构 / 模块结构调整」「技术方案 / 设计决策变更」「愿景 / 路线图变更」三行）；验证：本文件头部豁免声明与复核结论一致，无待补文档任务

## 3. 回归与契约校验

- [x] 3.1 运行规范一致性检查器，确认 28 → 0：`python skills/_shared/tests/check_norms.py .`；验证：exit 0、`errors=0 warnings=0`
- [x] 3.2 运行收口单元套件回归：`python -m pytest skills/_shared/tests -q`；验证：`test_check_norms` 由 `failed` 转 `passed`，全套 exit 0
- [x] 3.3 运行 openspec 契约校验：`openspec validate --all`；验证：无 error（本 change 声明 `skip_specs`，`specs` 读作 `skipped`）
