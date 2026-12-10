# Tasks

## 1. 取值面

- [x] 1.1 `norms/agents-defaults.yaml` 新增 `admission:` 段（`max_files` / `max_changed_lines` / `trailer` / 白名单 + 排除面）

## 2. 守卫实现（TDD 配对）

- [x] 2.1 **编写测试** `skills/_shared/tests/test_check_lightweight_channel.py`（8 违规/合规用例 + 边界，实现前 9 failed）
- [x] 2.2 **实现** `skills/_shared/tests/check_lightweight_channel.py`（`--root` / `--commit`，`git show` 读 message 与 numstat；四项硬判；9 passed；对非通道提交实跑 rc=1 正确）
- [x] 2.3 边界：空 commit / 非 git 目录 / `admission:` 段缺失三种输入返回明确 JSON + rc=2（单测 `test_boundary_errors` 覆盖）

## 3. 判据正文

- [x] 3.1 `norms/flow/AGENTS-workbench.md` §一 追加四条（负向面 / 规模阈值 / 免开通道 / 与 §5.3 互指）
- [x] 3.2 `norms/core/AGENTS-project.md` §5.3 补「开发工作」定义 + 轻量通道指针（`check_norms` rc=0，互指锚可达）
- [x] 3.3 两章元数据尾更新：workbench 2026-12-01 / 2.22 → 2026-12-09 / 2.23；AGENTS-project 2026-11-20 / 4.6 → 2026-12-09 / 4.7（`norm-metadata` 无 error）

## 4. 集成验证

- [x] 4.1 全量守卫：`check_norms` rc=0（errors=0 / warnings=11）、`check_norm_map` rc=0（49/49）、`check_no_loose_defaults` rc=0、`check_bom_free` rc=0、新单测 9 passed。`check_skill_contracts` 报 2 处旧名命中（`roadmap` 词根，`AGENTS-glossary.md:63` / `ledger-standards.md:51`）——与 master 基线同值、非本 change 引入（既有红留档，与 `add-trigger-mechanical-signals` 同一既有项）
- [x] 4.2 判据自洽回归（双向实跑，临时脚本已删）：违规样例（改 `norms/` 两文件 + trailer）→ rc=1，命中「行为契约面改动」+「不在白名单」两条；合规样例（`docs/` 一文件 5 行 + trailer）→ rc=0 ok=True
- [x] 4.3 与 D-35 一致性：`admission:`（L499）与 `triggers:`（L469）各 1 处、同在 `norms/agents-defaults.yaml`，`dir/` 前缀语义一致

## Workflow follow-up

- 本批三个 change 齐备后，由迭代 README 页脚声明 `**change 清单**`。
- 本 change 落地后，`AGENTS-workbench.md` §一 的轻量通道应由 `aind-feature-qualify` / `aind-feature-admit` 的准入读面引用（不在本 tasks 改 skill 正文，属后续消费接入）。
- 归档前按项目准出 / 准入链执行（本 tasks 不承载收口指派）。
