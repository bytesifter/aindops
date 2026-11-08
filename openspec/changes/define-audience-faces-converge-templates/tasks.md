# Tasks

## 1. 规范条款：三面词表正典化

- [ ] 1.1 `norms/AGENTS-writing.md` 新增「§十一 产物受众三面」：三面定义表（机器读面 / 交接面 / 人读面 × 消费者 / 载体 / 语言纪律）、旧词映射表（两件套 / 双面结构 / 两面口径 / 机读账本 → 新词；双层看板 / 人话索引不入受众词表）、示范句驱动原则（不设字数硬线）；页脚「最后更新 / 版本」递增。验证：新章 `§` 锚存在，元数据无重复行
- [ ] 1.2 `norms/AGENTS-glossary.md` 增三条目（机器读面 / 交接面 / 人读面 → 权威指针 `AGENTS-writing.md` §十一，格式对齐既有四列表）。验证：指针锚可达
- [ ] 1.3 `norms/retired-names.yaml` 登记旧词（双面结构 / 两面口径 / 两件套 → 三面词表映射）。验证：`python skills/_shared/tests/check_skill_contracts.py` 台账解析通过

## 2. 模板重排：四报告 + 三件套

- [ ] 2.1 `skills/_shared/templates/governance-report.md`：fence 外增「受众面」声明行（人读面 = 要点/总览/残区/图例；交接面 = `## 候选对象（未合并）` + `## 派生残留（无主）`；机器读面 = 无），要点区附示范句（`<示例：「…」>` 格式），版本记录加行。验证：声明行与示范句在位，契约小节零改动
- [ ] 2.2 `skills/_shared/templates/integration-report.md`：声明行（人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无）+ 要点示范句；填写规则增「格子锚点化」（判定依据列写条款锚 + 短事实，论证移节尾说明段）。验证：`python skills/_shared/tests/test_integration_report_template.py` 既有断言全过 + 新增声明行断言通过
- [ ] 2.3 `skills/_shared/templates/qualify-report.md`：同 2.2 型重排（门禁判定 / 验证闭环 / 偏差记账三表列语义不变，格子锚点化入填写规则）。验证：声明行 + 示范句在位，四区结构不变
- [ ] 2.4 `skills/_shared/templates/test-report.md`：补三面声明（机器读面 = `summary.json`；人读面 = `report.md` 渲染面；交接面 = 无）并保留渲染面权威关系原文。验证：渲染面权威条款未被改动
- [ ] 2.5 三件套模板（`dev-notes/{requirements,design,test-plan}.md`）fence 外增受众声明行（不进骨架）。验证：fence 内二级标题集合与改前逐字一致
- [ ] 2.6 `test_dev_notes_templates.py` 增断言（三件套 fence 外声明行存在 + fence 内标题集合不变）；`test_integration_report_template.py` 增断言（声明行 + 示范句「示例：」前缀）。验证：`python -m pytest skills/_shared/tests -q` 全绿
- [ ] 2.7 门禁零扰动复核：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿（`docs_triad` 判据、template-broken、引擎旁读取三路径不受影响）

## 3. 审计家族：报告结构迁入共享模板根

- [ ] 3.1 新增五份模板 `skills/_shared/templates/{norm,worktree,upstream,design,implementation}-audit-report.md`：从各家 `references/audit-standards.md` 抽报告分区结构与列语义入 fence 骨架，头部声明行 + 指针型填写规则；worktree-audit 按 D4/D5 把「两面口径」改写为三面声明（结论页 = 人读面、证据附录 = 交接面、`#` 编号回指桥保留）。验证：五份均含声明行，结构小节与原 standards 现文一致
- [ ] 3.2 五家 `references/audit-standards.md` 结构段指针化（「结构以 `../../_shared/templates/<x>-report.md` 为唯一权威」句式），判定标准 / 词表 / rollup / 动作词表原地保留。验证：`grep -r "audit-report.md" skills/` 五指针齐；各家 standards 内不再复述分区清单
- [ ] 3.3 `skills/and-worktree-audit/SKILL.md` description 与正文引用句的「两面」措辞同步为三面词表（触发语义词与反触发句不动）。验证：frontmatter 可解析，`check_skill_contracts.py` I6/I7 通过

## 4. 词表 sweep 与模板双根声明

- [ ] 4.1 新增 `skills/_shared/templates/README.md` 与 `cli/templates/README.md`：各自身份一句话（产物模板根：AI 照抄 + 门禁机械读取，随 skill 契约演进；分发模板根：渲染进用户项目，随 CLI 发版）+ 「[禁止] 第三处模板实体」双根口径。验证：两文件在位
- [ ] 4.2 `norms/AGENTS-docs.md`：双根归属规则一句、三件套「fence 外受众声明」判据口径、「规范内嵌骨架 = 骨架即规则正文」定位声明；`norms/AGENTS-test.md` §3.2 两件套表述改挂 `AGENTS-writing.md` §十一 指针。验证：`§` 锚可达，无规则正文复述
- [ ] 4.3 sweep 各 standards 与 docs：`verify-standards.md` / `integration-standards.md` / `governance-standards.md` / `discard-standards.md` 的双面表述段改指针；`docs/architecture/data.md`「模板统一」句改双根口径；`docs/technical/skill-system/governance-loop.md` 两面句改三面；`and-localenv-govern` / `and-env-ready` standards 的报告表述挂词表指针（结构不迁）。验证：改后逐文件 `§` 锚可达
- [ ] 4.4 旧词清零复核：`grep -rn "双面结构\|两面口径\|两件套" norms/ skills/ docs/ AGENTS.md`（排除 archive 与台账 allow 项）逐处处置为三面词表或 `allow` + reason。验证：活跃面无未豁免旧词

## 5. 机械守卫与全量回归

- [ ] 5.1 `check_skill_contracts.py` 新增 I8：`skills/_shared/templates/**/*.md` 与 `cli/templates/*` 每份模板 [必须] 含受众面声明行（fence 外）；扫描面独立于 I1-I7 的 skill 扫描面。验证：`python skills/_shared/tests/check_skill_contracts.py` 对无声明模板报错、对九份报告模板 + 三件套 + cli 三件通过
- [ ] 5.2 全量守卫回归：`check_norms.py` + `check_skill_contracts.py` + `python -m pytest skills/_shared/tests -q` 全绿。验证：三命令退出码全 0

## 6. 收尾与狗粮验证

- [ ] 6.1 运行本地副本同步（`skills/` → `.opencode/skills/`）。验证：同步结果 `mirrored` 计数与改动文件数一致，`check_skill_copy_sync` 无漂移
- [ ] 6.2 本迭代三件套按重排后模板书写（首个新模板使用实例）并过 `docs_triad` 判定。验证：`worktree_merge_check.py` 对本迭代输出 R/D/T/互引全 `ok`

## Workflow follow-up

- 提交前按 `./norms/AGENTS-openspec.md` §六 执行 worktree 迁移检查（feature worktree 内实施）。
- 产物必达：本迭代报告随验证产物提交推送（`./norms/AGENTS-test.md` §3.2 口径）。
- `/opsx-apply` 完成全部任务并通过准出后，另行执行收口（`and-feature-qualify` → `and-feature-admit`）。
