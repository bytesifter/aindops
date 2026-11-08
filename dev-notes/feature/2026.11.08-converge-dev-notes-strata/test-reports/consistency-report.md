# change↔代码一致性核对报告：converge-dev-notes-strata

- 时间：2026-11-08（and-feature-qualify 验证闭环步骤 4）
- 核对对象：openspec change `converge-dev-notes-strata`（口径：分支携带唯一 change，source=branch）
- 核对方式：openspec-verify-change 流程（只读）——Completeness / Correctness / Coherence 三维；openspec validate 机器校验
- 档位（profile）：delivery（带 `<file>:<lines>` 证据的 CRITICAL 才停下，其余记账继续）

## 结论字段

**可复核 CRITICAL 数：0** —— 无带位置证据的 CRITICAL finding；不触发停止纪律，继续闭环。

## 分维判定

| 维度 | 判定 | 依据 |
|------|------|------|
| Completeness（任务完成度） | 通过（22/22） | `openspec instructions apply` state=all_done；`worktree_merge_check.py --completeness-only` verdict=complete；`openspec validate converge-dev-notes-strata --json` valid=true |
| Completeness（spec 覆盖） | 不适用 | `.openspec.yaml` 声明 `skip_specs: true`（validate INFO 确认「零 delta 接受」）；本 change 为文档地层迁移 + 证据落点声明面改造，无 spec 级行为变更 |
| Correctness（需求实现映射 / 场景覆盖） | 不适用 | 同上：无 ADDED/MODIFIED/REMOVED delta requirements 可核对；需求侧验收判据由 `requirements.md` 判据摘要 + 组 6 验证留痕承载 |
| Coherence（设计遵循） | 通过（D1–D9 逐条对账，见下） | 实施事实与 change `design.md` 决策无矛盾 |
| Coherence（代码模式一致性） | 通过 | 代码面改动仅三处：deploy.sh 证据落点（`evidence_root` 两行化 + 消费点 EV_LATEST 化）、引擎注释/docstring 中性化、测试 fixture 收容批次中性名（`contract-sandbox`）；落点命名沿 §1.8 分类学与 §3.2 三分支口径，无模式偏离 |

## 设计决策逐条对账（D1–D9）

| 决策 | 实施证据 | 判定 |
|------|---------|------|
| D1 档案袋证据平铺（EV_ROOT + EV_LATEST 两行） | `deploy/deploy.sh:321` `printf '%s/dev-notes/governance/%s/evidence\n.\n'`——精确两行输出；文件内 EV_ROOT / EV_LATEST / evidence_root 命中 19 行（定义 + 消费点统一 `${EV_ROOT}/${EV_LATEST}/...`） | 一致 |
| D2 governance/<ts>/evidence 消灭 test-reports/master | 同上落点 `governance/<ts>/evidence`；活跃面 `test-reports/master` 引用检索 0 命中（verify-strata-migration.md §4 第 2 类） | 一致 |
| D3 `test-reports/` 缩编回落收容 | `norms/AGENTS-test.md` §3.2 三分支（迭代内 / governance 档案袋 / 回落收容）；引擎 docstring 与契约注释统一「收容批次」措辞 | 一致 |
| D4 归位单位 = 迭代 | iter-migrate-map.tsv 201/201 键（含表头 202 行）；归位目标全部为迭代目录（初版误用点分形态已纠偏，终态 81 连字符目录） | 一致 |
| D5 G3 引擎零改动（核对确认制） | `git diff 2dce50a..HEAD -- skills/_shared/worktree_merge_check.py` 仅 4 处注释 / docstring 行替换（本报告核对时逐行复核），判定逻辑零改动；pytest 288 全绿 | 一致 |
| D6 archive/ 条目删除 + 无主文档处置规则 | `norms/AGENTS-docs.md` §1.8 无 archive 活条目（:140 仅存量考古历史注记）；`dev-notes/README.md:65` §四 无主文档处置（优先考古归位 / 真无主开 change） | 一致 |
| D7 历史目录连字符形态 + README 身份锚 | 连字符还原目录 81 个、README 81/81（v1.1，认领键清单合一）；负例实证：历史分支 `iteration_status=missing`（连字符不进门禁解析） | 一致 |
| D8 考古机械化（映射 + 判定表 + runs 对齐） | iter-migrate-map.tsv 201/201；unclaimed-key-verdicts.md（20 键三源法判定 + 6.4 纠偏记录）；master-runs-alignment.tsv 92/92（含表头 93 行） | 一致 |
| D9 纯搬移纪律 | verify-strata-migration.md §1：三层守恒数字（非 README 1769 文件 / 11578963 字节零增减）；git rename 检测 100% 相似度 | 一致 |

## finding 清单

- CRITICAL：无。
- WARNING：无。
- SUGGESTION（1，流程性，已闭环）：迭代三件套初版未对齐 `dev-notes` 模板 v0.1 骨架（`docs_triad` 判 structure ×2 + cross_refs broken）——系上期 worktree 会话创建三件套时未跑机械判定所致，非实现缺陷；本闭环内补齐（提交「门禁补课」），补课后全 ok。
- 备注（非 finding，观察项已记账）：6.4 前置核查发现初版判定表归属列误用点分日期形态并已据此落位（8 迭代目录分裂），当轮纠偏（提交 b94bbe8，纯 git mv + README 重生成，守恒核对通过）；该偏差属实施过程中发现并修复，不构成残留风险。镜像侧 `.opencode/skills/` 3 文件同步经 `local_copy_sync.py` 执行（幂等复跑 mirrored=0）。

**最后更新**：2026-11-08
**版本**：1.0
