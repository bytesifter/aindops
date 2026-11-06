# Tasks：wire-plan-stance-assembly

## 1. 法律对齐（终态 A）

- [x] 1.1 `norms/AGENTS-test.md` §3.2 指纹语义措辞修正：排除面收窄为「证据目录自身、治理报告目录等非被测产物」，三方案目录（requirements / proposals / test-plans）显式写为计入（被验证对象、faf43de 教训）并附「取证后至收口前材料冻结」预期；验证：与引擎 `FINGERPRINT_EXCLUDES`、`test_worktree_merge_check.py` 指纹断言三面口径逐字对齐（设计 D1/D2），`python skills/_shared/tests/check_norms.py` 对该文件通过
- [x] 1.2 `norms/AGENTS-test.md` 元数据递增（最后更新 / 版本）；验证：文件尾版本字段已变、无重复行

## 2. admit 侧模板补槽

- [x] 2.1 `skills/_shared/templates/integration-report.md`：合并门禁表加「三方案」列（`ok / missing / hollow / broken`，与引擎 `docs_triad` 输出字段一一对应）；「未合并（原因）」枚举追加三方案值；新增「三方案语义对齐（AI 判定）」小节（per-change：R 项 → 技术决策 → needed 层链覆盖结论 + 理由，T1 骨架即含）；版本记录追加一条；验证：新列取值枚举与 `worktree_merge_check.py` 的 `docs_triad` 返回 dict 键值逐字对齐（设计 D3）
- [x] 2.2 `skills/and-feature-admit/references/integration-standards.md` §八 读回校对：确认「未合并（原因）」区规则覆盖三方案 reasons 来源、无规则正文复述模板结构（结构唯一权威仍是模板）；验证：skill 契约守卫复述检查通过，读回无矛盾表述

## 3. qualify 报告体例

- [x] 3.1 新增 `skills/_shared/templates/qualify-report.md`（结构唯一权威）：四区结构——头部（时间 / 分支 / 档位 / 标准版本 / 代码指纹）、门禁判定（change 完整性三态 / 三方案齐备与对齐 / 本地镜像同步）、验证闭环步骤表（步骤 × 三态结局 + 理由）、偏差记账与三方案语义对齐结论（AI 判定）；附契约列语义、档位差异（delivery 摘要+明细 / smoke 仅摘要）、版本记录；验证：与 `integration-report.md` 双面结构惯例同构，模板内无 `---` 分割线、标题不跳级（写作规范自检）
- [x] 3.2 `skills/and-feature-qualify/references/verify-standards.md` §八 定义 qualify 报告：落点 `dev-notes/test-reports/<feature>/qualify-report.md`、随验证产物提交入库（产物必达）、结构唯一权威指针指向模板；验证：全文「验证报告」引用均有落点可指（逐处 grep 核对），读回与模板无矛盾表述
- [x] 3.3 `skills/and-feature-qualify/references/verify-standards.md` 元数据递增；验证：文件尾版本字段为递增后值

## 4. 表态装配恢复（triad 语义版）

- [x] 4.1 `verify-standards.md` §二 增加计划表态段读取（在 change 完整性与三方案门禁之后——此时计划已保证存在且非空壳，无缺失分支）；§三 落层装配优先级链「显式输入 > 计划表态 > skill 默认」（偏离计划表态 [必须] 留痕）；验证：全文不出现「计划缺失提示不阻断」语义（设计 D5 排除项），新增链与 §三/§六/档位既有 stance 语义一致
- [x] 4.2 `skills/and-feature-qualify/SKILL.md` 同步指针句（入参 `layers` 默认来源改为指向 §三 优先级链；门禁区「结论写入验证报告」表述与新报告落点核对）；验证：SKILL.md 与 standards 无矛盾表述，skill 契约守卫复述检查通过

## 5. 记账勘误

- [x] 5.1 `dev-notes/governance/20261105-195827.md` 追加「更正」行：裁定留痕「wire 引擎增量由 master 更新版本承载」不成立（test-plans 指纹排除与 qualify 计划读面未被 master 承载），终态 A 对齐与表态装配恢复由本 change 承载；验证：T1 已记录判定区 diff 为空（只追加不改写，设计 D6），文件名沿用 T1 时间戳

## 6. 镜像同步与回归

- [x] 6.1 `python skills/_shared/local_copy_sync.py` 镜像同步（改动命中 `skills/` 必跑）；验证：`.opencode/skills/` 下两个标准文件与 `skills/` 源逐字一致（版本号字符串与新增模板文件比对）
- [x] 6.2 收口套件回归：`check_norms.py` 全量 + skill 契约守卫 + `python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全量（引擎未动，跑全量确认无回归）；验证：全绿

## Workflow follow-up

- 按 qualify 流程走本 change 准出：本 change 自身三方案齐备（requirements / proposals / test-plans）、分层测试取证；本轮产出的 `qualify-report.md` 即新体例的首个正面样本。
- 执行 and-feature-admit 完成准入收口；195827 更正行随证据链入库推送。
- 在途影响确认：`add-agent-memory` 准入前分支树冻结（其证据指纹含三方案内容）；其收口报告按旧模板产出属存量兼容。
