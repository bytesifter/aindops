# Tasks: adjust-iteration-batch-granularity（迭代批次粒度细化到日）

> 执行序：本 change 全部任务在 rebase 取齐 master（含 `2d6125a`）后执行；完成后再进 `add-async-test-verbs` 实现轮。测试执行环境 = 115 目标机沙箱（本机无 bash）。

## 1. 引擎正则（TDD 配对）

- [x] 1.1 编写测试：`skills/_shared/tests/test_dev_notes_templates.py` / `test_worktree_merge_check.py` 断言改日粒度——`_ITER_RE` 解析 `2026.11.08-feat`（batch=`2026.11.08`）、月粒度 `2026.11-feat` 不再命中；`RE_FOOTER_BATCH` 匹配 `**批次**：2026.11.08`、拒绝 `2026.11`；验证：pytest 对应断言红（现实现仍是月粒度）
- [x] 1.2 实现代码：`dev_notes_layout.py` `_ITER_RE` 批次组改 `\d{4}\.\d{2}\.\d{2}` + 相关 docstring；`worktree_merge_check.py` `RE_FOOTER_BATCH` 同步；验证：1.1 断言全绿 + `pytest skills/_shared/tests` 全量无回归（281 passed = 基线 280 + 新增 1）

## 2. 入口解析 + 契约补覆盖（TDD 配对）

- [x] 2.1 编写测试：`deploy/tests/entry-contract.test.sh` 新增 `iter_dir` 最小场景组——日格式目录命中且页脚确认；页脚分支不符 fail-closed 非零退出；无迭代目录回落根路径并报缺（stderr）；验证：桩模式离线可跑，实现前按预期红（红因：入口快路径不识别日格式）
- [x] 2.2 实现代码：`deploy/deploy.sh` `iter_dir()` 快路径解析识别 `YYYY.MM.DD-` 前缀；`evidence_root()` 不动（消费 iter_dir 输出）；验证：2.1 场景全绿 + 既有契约组零回归

## 3. 规范与声明面措辞批

- [x] 3.1 规范措辞：`norms/AGENTS-docs.md` §1.8（布局树示例 + 受理月→受理日 + 身份权威描述）、`norms/AGENTS-test.md`、`norms/AGENTS-glossary.md`（迭代术语条目）、`norms/agents-defaults.yaml`（layout.dev_notes）；存量边界补一句「新布局月粒度目录零采纳，无迁移规则」；验证：`check_norms.py` 通过 + 引用 §1.8 的文件无残留 `YYYY.MM` 口径（grep 复核）
- [x] 3.2 模板与声明面：三份模板骨架 `- 批次：<YYYY.MM.DD>` + fence 外说明；`qualify-report.md`、`dev-notes/README.md`、`openspec/config.yaml` 同步；验证：三件套判据（引擎读模板）仍通过——1.1 的模板测试全绿

## 4. 收口验证

- [x] 4.1 离线全量回归：`pytest skills/_shared/tests`（基线 280 passed）+ 契约套件沙箱复跑（115 目标机，重建沙箱取 rebase 后基线）；验证：零 fail，新增场景全绿（实测注记：pytest 281 passed；沙箱 pass=77 fail=39 skip=0——非异步红 0、新增场景 12/12 绿（(6d) 7 + (6n) 2 + (6i) 3）；39 红全部为同分支异步 change `(8)-(11)` 在途 TDD 红态，非本 change 回归，待异步实现轮转绿）
- [x] 4.2 dogfood 自证：本 change 实现轮若需建任何迭代目录（含异步迭代三件套迁移），一律按 `YYYY.MM.DD-<feat_dir>` 前缀建（受理日 `2026.11.07`，异步迭代）——本 change 无独立迭代目录（同分支承载，见 design D6）；验证：仓库内不出现月粒度新目录（`ls dev-notes/` 复核：仅存量旧布局目录 + governance/host/test-reports，无月粒度新目录）

## Workflow follow-up

- 本 change 任务全勾后进 `add-async-test-verbs` 实现轮；qualify / admit 按项目收口流程执行，admit 时两 change 一并归档（见 design D6）。
