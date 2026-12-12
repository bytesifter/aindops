# Tasks

## 1. 引擎改造（`skills/aind-project-audit/scripts/tag_closeout.py`，TDD 配对）

- [ ] 1.1 `tests/test_tag_closeout.py` 增补用例：parent 采集（`%P` 解析，单父 / 双父 / 章鱼合并样本）、拓扑主判据（`--is-ancestor` 返回 0 / 1 两分支，p2 为空与命令异常降级路径）、词面兜底（扩词后 RE_SYNC_HINT：合入 master / master 融合 / merge master 各一例）、末段基准（design D2：已发布区间用右端 tag、末段用区间左端 tag）；验证：pytest 收集成功（先红）
- [ ] 1.2 `list_merges` 增 parent 采集（`--format` 增 `%P`，行增 p2 字段）+ `classify` 换主判据（拓扑优先：`git merge-base --is-ancestor p2 <右端引用>` 返回 0 → 主干同步免核；返回 1 → 非免核；异常 / p2 空 → 降级词面）；验证：1.1 对应用例绿
- [ ] 1.3 `collect` 传递右端引用（区间右端 tag / 末段左端 tag，design D2）+ 输出列注记随行（行增判定依据字段：拓扑 / 词面 / 不可用降级；closeout 文案与 text / json 两格式同步；父数 < 2 注记候选不静默免核）；验证：1.1 对应用例绿 + 退出码恒 0 断言用例绿
- [ ] 1.4 判据语义自检：`Merge branch 'master' into X` 形态（p2 属主干 → 免核）、准入合并形态（p2 携新内容 → 候选）、`merge(strata): 合入 master <sha>` / `merge: master 融合` / `merge master（机械合成…）` 三个漏检实证变体各一例对拍；验证：1.1 变体用例全绿，免核 / 候选两态与 design D1 判定序一致

## 2. 规范口径随行（`norms/core/AGENTS-audit.md`）

- [ ] 2.1 §3.3 C6 矩阵行注记改「免核 = 拓扑判定（第二父属右端 tag 主干历史）」，断言语义不变（归档与台账闭环）；验证：check_norms rc=0 且矩阵行与脚本输出注记口径一致（人工对拍）
- [ ] 2.2 AGENTS-audit.md 元数据「最后更新 / 版本」bump + `docs/reference/norm-map.md` 审计主题行核对；验证：check_norm_map rc=0 + check_bom_free rc=0

## 3. 46 条候选逐条复核（apply 阶段核心，design D3 / D4）

- [ ] 3.1 跑改后脚本取候选全表：`python skills/aind-project-audit/scripts/tag_closeout.py --root . --format json`，与现存 46 条候选（F-211 证据面）对拍——免核收敛差集应恰为词面漏检的同步形态；验证：差集逐条形态可解释，不支持 design D2 裁量时回 design.md 复议（不静默改判据）
- [ ] 3.2 候选逐条复核：每条按判定序核拓扑 → 归档目录匹配（match_archive）→ 台账承接反查（`dev-notes/issues.md` / `dev-notes/backlog.md` 承接列检索归档 change 名），两判齐备记「闭环」，任一缺失入剩余人工核清单；验证：逐条判定记录可指认（commit / 区间 / 拓扑判定 / 归档匹配 / 承接反查 / 结论态六列齐全）
- [ ] 3.3 复核结论落分析报告 `dev-notes/analysis/2026.12.13-tag-closeout-review/README.md`（design D4：一行结论 + 逐条复核表 + 剩余人工核清单 + 五态循环对账表 + 页脚）；验证：报告页脚「最后更新 / 版本」在场，46 条逐条有结论态，零悬空
- [ ] 3.4 master 侧台账写不进本 change 的边界声明落报告审计纪律段（闭环 / 关闭随收口经 admit 归口，design D5）；验证：报告纪律段明示，本 change 无台账写动作

## 4. 集成回归与收口准备

- [ ] 4.1 `.dsh/` 镜像同步（`local_copy_sync.py`）；验证：check_skill_copy_sync rc=0
- [ ] 4.2 守卫回归：check_norms / check_norm_map / check_bom_free / check_skill_contracts / check_skill_copy_sync 全 rc=0 + pytest（含 1.1 新用例）全绿；验证：逐条贴输出
- [ ] 4.3 实跑验证：改后脚本 text / json 双格式输出注记正确、退出码恒 0（非门禁语义不变）、共享 checker 零触碰；验证：`python skills/aind-project-audit/scripts/tag_closeout.py --root .` 输出抽检 + `$LASTEXITCODE` = 0
- [ ] 4.4 文档影响分析与豁免声明：变更-文档映射对本 change 触碰面（审计脚本 + C6 矩阵行注记）核对，命中则同步、零命中则豁免声明落本行；验证：本行声明即验收

## Workflow follow-up

- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链（迭代页脚 change 清单随批注记）。
- F-211 关闭注记交 admit 台账复核（本 change 承载修复，去向列注记）；46 条复核命中的闭环 / 关闭行随收口经 admit 承接反查归口（design D5）。
- 下轮 `aind-project-audit` 复审清单：C6 格复跑（拓扑判据首验）、`2026.12.13-tag-closeout-review` 报告结论对拍、剩余人工核清单清账进度。
- 若 3.1 对拍不支持 design D2 末段基准裁量：回 design.md 复议改判据，tasks 3 节重跑。
