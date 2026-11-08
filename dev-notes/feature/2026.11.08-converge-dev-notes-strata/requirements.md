# 迭代需求：converge-dev-notes-strata

- 分支：feature/converge-dev-notes-strata
- 批次：2026.11.08

## 需求清单

- R-1 规范先行（唯一权威源）：`AGENTS-docs.md` §1.8 删 `archive/` 条目、`test-reports/` 缩编「回落收容」、历史迭代目录形态入 §1.8；`AGENTS-test.md` §3.2 证据落点三分支（迭代内 / governance 档案袋 / 回落收容）；`agents-defaults.yaml` layout.dev_notes 同步；`dev-notes/README.md` 总账改版 + 无主文档处置规则
- R-2 档案袋证据平铺：master 集成验证证据落 `governance/<YYYYmmdd-HHMMSS>/evidence/`，平铺不设 `latest/` 指针层；deploy.sh `evidence_root()` 输出两行（EV_ROOT + EV_LATEST），全部消费点统一 `${EV_ROOT}/${EV_LATEST}/...`
- R-3 G3 引擎零改动核对：`worktree_merge_check.py` 双路径并集 / `_feature_label` / `FINGERPRINT_EXCLUDES` 在迁移后形态下语义自然，仅 docstring 过时示例文本适配；判定逻辑 [禁止] 改动
- R-4 迭代身份还原：master 第一父链 94 merge 对 201 归组键认领（181 机器认领 + 20 三源法考古），生成「源 → 目标」映射清单；历史迭代目录 `<merge日期>-<feat_dir>/` + README 身份锚 + `legacy/<树名>/<change名>/`；空迭代（13 个）不回填
- R-5 证据归位：98 个证据目录按名字精确匹配（97）+ 内容考古（`add-host-clean-skill` → `rekey-test-evidence-and-retire-tier`）归入对应迭代 `test-reports/`；92 次 master runs 按「时间戳窗口 + 计数交叉验证」对齐 `governance/<ts>/evidence/runs/`
- R-6 纯搬移纪律：全部迁移用 `git mv`（内容零改动，互引路径为时间点快照不回改），前后文件数 / 字节数 / git status 三层守恒核对
- R-7 全量验证闭环：archive/ 拆除后顶层分类学与 §1.8 一致；规范检查器、引擎 pytest、入口契约测试全绿；活跃面旧路径检索清零；漏网点（ops-skills-manual.md、openspec/config.yaml）同步

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | 最高 | 规范是唯一权威源，约束后续全部动作 |
| R-4/R-5/R-6 | 高 | 考古迁移主体，一次性完成 |
| R-2/R-3 | 高 | 档案袋平铺与引擎核对是迁移的读点前提 |
| R-7 | 高 | 收口门禁要求 |

## 非目标

- 不改任何历史文档内容（快照纪律）
- 不处理下游项目 deploy/ 的迁移执行（只附指引一段话，经 `and update` 分发）
- 不回填空迭代（13 个无 dev-notes 产物的历史 merge）
