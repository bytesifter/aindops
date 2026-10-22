# Tasks

> 依据：`proposal.md`（范围）、`design.md`（D1–D7）。
> 证据与检查命令按仓库根解析；`.opencode/skills/**` 由 `and update` 生成，不手改。

## 1. 模板结构与回归测试

- [x] 1.1 新建 `skills/_shared/tests/test_integration_report_template.py`：断言 `integration-report.md` 含写入时机说明（T1 落骨架 / T2 只追加）、集成验证第三态 `未执行(待 T2)`、T2 追加约束（`[禁止] 改写`）；运行 `python -m pytest skills/_shared/tests/test_integration_report_template.py -q`，预期先红（当前模板缺第三态）
- [x] 1.2 实现模板改动 `skills/_shared/templates/integration-report.md`：顶部加写入时机一行；集成验证四行状态枚举加 `未执行(待 T2)`；收口提交表允许「结构提交 / 报告骨架提交」两行；填写规则补「T2 只填空与追加，[禁止] 改写 T1 判定」；版本记录补一行；验证：1.1 的 pytest 转绿，且人工核对四行状态与 design D6 一致

## 2. 标准 §六 与手册同步

- [x] 2.1 实现 §六 改写 `skills/and-feature-admit/references/integration-standards.md` §六「两段提交」：T1 扩为「合并 + 归档 + 结构提交 + 报告骨架提交 + 推送」并写明骨架必填面（档位 + `reasons`、每分支合并结果、归档结果、收口与发布判定）；补零合并轮仍出骨架；验证：`git grep -n "报告骨架" skills/and-feature-admit/references/integration-standards.md` 命中 T1 段，且原文「T2 证据：§九 集成验证产出证据后，提交集成报告」不再单独成立
- [x] 2.2 实现 §六 追加语义：T2 只填空与追加、[禁止] 改写 T1 判定、允许追加「更正」行、文件名沿用 T1 时间戳；同步文件头「最后更新」与版本 2.2 → 2.3；验证：`git grep -n "改写\|更正\|时间戳" skills/and-feature-admit/references/integration-standards.md` 命中上述三条，且版本行为 2.3
- [x] 2.3 更新文档 `docs/ops-skills-manual.md` 两处「两段提交」描述（约第 20 行「报告归属」段、第 72 行 admit 条目）：改为「T1 结构 + 报告骨架 → 集成验证 → T2 追加证据」；验证：`git grep -n "两段提交" docs/ops-skills-manual.md` 两处均含「报告骨架」，且不再出现「T1 结构 → 集成验证 → T2 证据」旧式表述

## 3. 镜像同步与集成检查

- [x] 3.1 实现副本同步 `.opencode/skills/**`（复制本次改动的 3 个文件；[禁止] 在 feature worktree 跑 `and update`——源是主工作树，目标侧 worktree 拒绝尚未合入）；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 输出 0 处不一致
- [x] 3.2 运行静态检查器：`python skills/_shared/tests/check_norms.py .`、`check_no_action_verbs.py`、`check_skill_self_ref.py`、`check_skill_residue.py`、`check_declaration_keys.py`；验证：全部退出 0、0 违规
- [x] 3.3 运行 `python -m pytest skills/_shared/tests -q`；验证：全绿、0 失败（若有既有红项，记录基线对比）

## Workflow follow-up

- 经 `and-feature-qualify` 准出：测试计划与分层证据落 `dev-notes/test-plans/`、`dev-notes/test-reports/`。
- 经 `and-feature-admit` 准入并归档本 change；自该轮起按新时序产出报告骨架，可作为首个验证样本。
