# Tasks

## 1. 规范基座

- [x] 1.1 写 `norms/core/AGENTS-audit.md`：按 design 附录 B 章节骨架 + 附录 A 全量格表（§一 对象模型含 1.2 审计面边界；§二 四谓词；§三 矩阵——组织/字段闭集/五组 29 格/唯一归属纪律/域外排除；§四 循环语义五态+复审规则+状态复用；§五 产出与边界——只发现不修/待登记清单/沉淀规则/报告双口径/语义格纪律）；元数据「最后更新 + 版本」；验证：`python skills/_shared/tests/check_norms.py` rc=0、模态标记只用 [必须]/[禁止]/[推荐]
- [x] 1.2 根 `AGENTS.md` §二.2 增审计触发行（core 层、触发条件=审计作业）+ `agents-defaults.yaml` `triggers:` 段增对应信号；验证：`check_norm_map.py` / `check_trigger_load.py` rc=0

## 2. skill 基座（aind-project-audit）

- [x] 2.1 建 `skills/aind-project-audit/SKILL.md`：frontmatter（name / version x.y / description 含反触发——文章走 `aind-article-validate`、环境与治理盘点走 env-* / worktree-audit、修复走台账处置、准入判定走 feature-assess / 单 mode 行按 mode-schema）；类型「能力 · 只读发现」；编排章：读 `AGENTS-audit.md` 抽矩阵 → 按组/点名选格（blocked 格停跑并在报告标注）→ 机械格跑 scripts、语义格 AI 判 → 循环对账表报告（五态）→ 待登记清单交人触发 `aind-workitem-register`；[禁止] 复述规范正文（指针消费，§六.7）；验证：`check_skill_contracts.py` / `check_skill_self_ref.py` rc=0
- [x] 2.2 `references/` 分域五文件：`audit-run-standards.md`（选格口径 / blocked 停跑标注 / 语义格证据指针纪律 / 五态对账表格式 / 报告落点 `dev-notes/analysis/<日期>-project-audit/`）+ `norm-face.md` / `docs-face.md` / `code-face.md` / `change-face.md`（四家 standards 保真迁移，逐格引擎与产出形态对齐 design 附录 A）；验证：逐格比对附录 A 无变形；`check_docs.py` rc=0
- [x] 2.3 `scripts/footer_freshness.py`（C1）：正则抓 docs 页脚「最后更新」vs `git log -1 --format=%cs`，输出候选表 + `--json` 机读面 + 单元测试（fixture 仓）；验证：本仓实跑命中 `docs/technical/{mode-system,assessment,report-renderer}/README.md` 与 `docs/getting-started/quick-start.md` 四篇（与 F-205 证据一致 = 回归通过），单测绿
- [x] 2.4 `scripts/tag_closeout.py`（C6）：全量扫 git tag，输出每 tag 区间 merges × 归档 change 对账候选表（缺归档 / 缺台账闭环标注）+ `--json` + 单元测试（fixture 构造一个缺归档合并）；验证：本仓实跑出候选表（命中或空表均合法，结构机读），单测绿

## 3. 迁移退役（段 2，双轨期结束后执行）

- [x] 3.1 四家逐个对标退役：`aind-norm-audit`（→N1-N8）、`aind-design-audit`（→D1-D3）、`aind-implementation-audit`（→I1-I4）、`aind-upstream-audit`（→U1-U3，L1 脚本随迁 `scripts/`）；每家流程：行为翻译核对（对 references 分域文件）→ 删整目录 → `norms/core/retired-names.yaml` 登记 → 装配面副本同步；验证：四目录不存在、retired-names +4 行、`check_skill_copy_sync.py` rc=0
- [x] 3.2 catalog 波及替换：全 `skills/` 扫描「走 5 审计 skill」措辞 → 「走 aind-project-audit（项目域）/ aind-article-validate（文章域）」；`docs/reference/skill-map.md` 与 `mode-matrix.md` 各 −4 +1（净 −3）；验证：`grep "5 审计"` 在活跃面（skills/ + norms/ + docs/）零命中（dev-notes/ 历史面除外）、`check_docs.py` rc=0、skill-map 总数与 `skills/` 实际目录数一致
- [x] 3.3 env-diagnose / env-inspect / worktree-audit / feature-assess 描述措辞重分类为「判定 / 盘点能力（流程内嵌，非审计面）」——反触发链与流程接线不动；验证：四家 SKILL.md description 已更新、`check_skill_contracts.py` rc=0

## 4. 集成验证

- [x] 4.1 全套守卫绿：`check_norms` / `check_norm_map` / `check_trigger_load` / `check_skill_contracts` / `check_skill_self_ref` / `check_skill_budget` / `check_skill_copy_sync` / `check_docs` / `check_issue_ledger` / `check_demand_backlog` 全 rc=0；验证：逐条贴输出
- [x] 4.2 冒烟一轮（首跑形态）：按编排跑点名档——机械格 C1 / C6 实跑 + 语义格抽 1 格（证据指针化结论）+ 循环对账表五态（首跑仅「新发现」「未检查面」两态必有内容，其余态允许空）；报告落 `dev-notes/analysis/2026.12.11-project-audit-smoke/`（README 身份锚 + 对账表 + 待登记清单稳定小节）；验证：C1 命中与 F-205 一致、每条 finding 带复现命令与 T 级、报告无修复动作、五态表齐全
- [x] 4.3 台账联动核对：F-205 / F-206 保持「待修」未被本 change 关闭（审计只发现不修）；验证：`python skills/_shared/scripts/ledger/ledger.py query` 两行状态仍为待修

## Workflow follow-up

- 迭代三件套（requirements / design / test-plan）起草走 `aind-iteration-draft`，人确认分层表态。
- 准出走 `aind-feature-qualify`（分层测试证据 + 推送），准入收口走 `aind-feature-admit`（合并 / 归档 / master 收口提交）。
- F-205 / F-206 修复按台账「去向」列另行派发，不在本 change。
- 首轮循环跑完后矩阵复评（显式复议点）：N 组与 C5 / C11 盘点登记增量格、C7 白名单、BC1 立废、C6 tag 口径、四家旧名的实测反触发增补。
- register 批量登记通道（人一次确认批消费审计报告待登记清单）列为 future，不在本批。
