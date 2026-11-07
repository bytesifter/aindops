# Tasks

## 1. 模板与结构契约

- [x] 1.1 新增 `skills/_shared/templates/dev-notes/requirements.md`：三段结构（fence 外说明与规则 / 顶层 `markdown` fence 内骨架 / `<占位>` 表示未填），骨架 H2 覆盖「需求清单」「优先级」「判据摘要」「下游承接项」。验证：文件存在；`python -m pytest skills/_shared/tests/test_dev_notes_templates.py -q` 判其合格（恰一个顶层骨架、四个 H2 齐、无 HTML 注释占位）。
- [x] 1.2 新增 `skills/_shared/templates/dev-notes/design.md`（迭代技术方案）：同三段结构，骨架 H2 覆盖「决策摘要」「关键取舍」「下游承接项」。验证：同上用例对第二份模板转绿。
- [x] 1.3 新增 `skills/_shared/templates/dev-notes/test-plan.md`：同三段结构，骨架含「覆盖取舍」「分层表态」，内嵌 `test-stances` 三段表态占位；外层骨架 fence 用 4 反引号并写明该约定，避免与外层解析冲突。验证：用例能解析出骨架 H2 集合且不把内层 `test-stances` 当顶层 fence。
- [x] 1.4 固化模板三段契约：三份模板的 fence 外说明各含一句「本文件是三件套结构的唯一权威，规范只声明义务与判据口径 + 指针」；验证：用例断言三份说明齐备、且「`<占位>` 未填即判空」在说明里可读到。

## 2. 规范改写

- [x] 2.1 `norms/AGENTS-docs.md` §1.8 第 3 层布局改写为 `dev-notes/<YYYY.MM>-<feat_dir>/`，列出目录内 `README.md` / `requirements.md` / `design.md` / `test-plan.md` / `test-reports/` / `changes/`；三件套要素清单移入模板、本节只留指针。验证：`python skills/_shared/tests/check_norms.py` 全绿，且 §1.8 不再逐条复述模板小节清单（人工复读一遍）。
- [x] 2.2 §1.8 补迭代身份页脚：`**分支**`（全 ref）与 `**批次**`（YYYY.MM），并声明「目录名只是投影、页脚是权威」。验证：按此写的样例目录能被 3.1 的解析函数正确识别（用例覆盖）。
- [x] 2.3 §1.8「迭代三方案齐备与对齐」改写：齐备 = 三固定文件存在 + 模板骨架 ⊇ 判据 + 每节去占位后非空 + 互引（`R-<n>`）；删除「三目录同名」表述。验证：判据逐条能对应到 3.2 的代码分支（列一张判据 → 代码位置对照表随提交附上）。
- [x] 2.4 `norms/AGENTS-test.md` §3.1 落点改 `dev-notes/<迭代>/test-plan.md`（目录键 = 迭代）；§3.2 证据落点改为双路径并集（迭代内 `test-reports/` + 根 `dev-notes/test-reports/<执行单元>/`），代码指纹排除面改为「`test-reports` 作为路径段出现即排除」。验证：`check_norms.py` 全绿；§3.2 文字与 3.5 的 `FINGERPRINT_EXCLUDES` 实现逐条一致。
- [x] 2.5 `norms/AGENTS-glossary.md` 补两条：「迭代 = worktree = 分支 = feature（`feature ⊃ change`）」指向 §1.8；「文档版本 ≠ 发布版本」（发布版本唯一权威 = `and-version-release`）。验证：`check_norms.py` 的锚点检查通过，两条均为指针式（不复述定义正文）。
- [x] 2.6 `norms/agents-defaults.yaml` 的 `layout.dev_notes` 更新为新布局（迭代目录 + 三件套 + 迭代内 `test-reports/`，保留 `governance/` / `analysis/` / `host/` 与根 `test-reports/` 作非迭代执行单元）。验证：`check_norms.py` 的布局一致性检查通过。

## 3. 门禁引擎

- [x] 3.1 新增迭代解析 `resolve_iteration(dirpath, branch)`：目录名后缀 `<YYYY.MM>-<feat_dir>` 快路径 + 读迭代 `README.md` 页脚 `**分支**`（全 ref）确认，返回 `ok` / `missing` / `ambiguous` / `mismatch` 四态 + 原因。验证：`pytest skills/_shared/tests/test_worktree_merge_check.py -q` 中新增用例覆盖 `feature/a/b` 与 `feature/a-b` 不混、跨批次同名报 `ambiguous`、页脚缺失报 `mismatch`。
- [x] 3.2 `docs_triad` 改判三固定文件：`requirements.md` / `design.md` / `test-plan.md` 存在 → 读执行引擎旁模板骨架（H2 集合 ⊇ 骨架、每节去 `<占位>` 后非空）→ 互引可检。验证：新增用例分别覆盖「缺文件」「只剩占位」「骨架缺节」「模板不可读」四条路径，四条均进 `reasons` 且 `allowed=false`。
- [x] 3.3 模板定位固定为执行引擎旁（`Path(__file__).parent / "templates" / "dev-notes"`），不读 `--dir` 内模板。验证：用例在 worktree 内放一份「放宽骨架」的模板，判定仍按引擎旁版本执行（结果不变）。
- [x] 3.4 `judge` 的迭代参数改由分支解析得出；命令行 `--change` 降为可选，缺省时 `task_completeness` 置空且不影响 `allowed`。验证：不带 `--change` 跑 `python skills/_shared/worktree_merge_check.py --dir <worktree>` 仍输出完整判定，`allowed` 与带 `--change` 时对任务完整性以外字段一致。
- [x] 3.5 证据读点改造四处并补双路径：`_check_evidence_paths` / `_scan_dirs` / `resolve_evidence` 在「迭代内 `test-reports/`」与「根 `dev-notes/test-reports/`」并集内寻址；`FINGERPRINT_EXCLUDES` 改路径段匹配；`_feature_label` 改为「`test-reports` 后段是 `latest` 时取前一段，否则取后一段」。验证：用例覆盖迭代证据命中、根 `master` 证据命中、`x/test-reports/y/z` 被排除、`_feature_label` 两方向各一例。
- [x] 3.6 更新 `skills/_shared/tests/test_worktree_merge_check.py` 的硬编码旧路径常量与 `_judge(...)` 调用。验证：`python -m pytest skills/_shared/tests -q` 全绿。

## 4. 部署入口

- [x] 4.1 `deploy/deploy.sh` 新增 `iter_dir(branch)`：由分支反查 `<批次>-<feat_dir>` 并以页脚 `**分支**` 确认；返回迭代目录或空值 + 原因，[禁止] 自行发明批次。验证：对当前 4 个在途分支调用，命中各自迭代目录（无命中时返回空且不报错）。
- [x] 4.2 六处证据落点（`deploy.sh` 的 272 / 274 / 336 / 594 / 654 / 674 / 687 行附近）改走 `iter_dir`：命中则落 `<迭代>/test-reports/latest/...`，未命中回落 `dev-notes/test-reports/<feat_dir>/latest/...` 并输出「缺迭代目录」告警。验证：无迭代目录的分支跑 `test --layer unit`，证据仍落根路径且告警可见（证据不丢）。
- [x] 4.3 进位守卫：目标迭代目录已存在但页脚 `**分支**` 与当前分支不符时立即报错并非零退出，不静默复用。验证：构造同名目录负例，入口退出码非零且输出两侧分支名。
- [x] 4.4 `deploy/tests/entry-contract.test.sh` 更新：`contract-*` 分支断言证据落根路径（无批次）；新增一个「已建迭代目录」用例断言证据落迭代内。验证：`bash deploy/tests/entry-contract.test.sh` 全绿。

## 5. skill 指针句

- [x] 5.1 `skills/and-feature-qualify/SKILL.md` 的三方案门禁句与证据落点句改迭代键（`--change` 只算任务完整性），判据仍指针到 §1.8 与引擎，不复述小节清单。验证：`python skills/_shared/tests/check_skill_contracts.py` 全绿。
- [x] 5.2 `skills/and-feature-admit/references/integration-standards.md` 的门禁输入、证据源、报告落点句改迭代键，语义面「准入时刻重判」条款保留。验证：`check_skill_contracts.py` 全绿，且该文件不含与模板重复的小节清单（人工比对）。

## 6. 迭代层说明页

- [ ] 6.1 新增 `dev-notes/README.md` 静态说明页：命名规则（`YYYY.MM-<feat_dir>`）、目录分类、三件套清单、页脚锚写法、模板指针；显式声明「本页不维护实时索引（实时盘点归 and-worktree-audit / and-env-tidy）」。验证：通读确认无「批次 × 状态」表格或任何会漂移的清单字段。
- [ ] 6.2 `openspec/config.yaml` 的 `context` 中 `dev-notes/` 一行更新为新布局与 §1.8 指针。验证：`openspec context --json` 正常返回，且 context 字段仍小于 51200 字节。

## 7. 在途迁移（4 个 feature 分支）

- [ ] 7.1 每个在途分支建 `dev-notes/<受理月>-<feat_dir>/`，把旧 `requirements|proposals|test-plans/<change>/README.md` 重命名为 `requirements.md` / `design.md` / `test-plan.md`（内容不动），补页脚 `**分支**`（全 ref）与 `**批次**`。验证：在该分支跑门禁不再报 `missing`，只可能报内容类 `hollow`。
- [ ] 7.2 证据目录 `mv` 进 `<迭代>/test-reports/`，迁移后不再有新写入落根路径。验证：迁移后跑 `test --layer unit`，证据写进迭代目录且 `git status` 不再出现根 `dev-notes/test-reports/<feat_dir>/`。
- [ ] 7.3 确认迁移使旧证据指纹失效并属于准出本就要做的一轮：迁移前记录旧 `code_fingerprint` 与证据判定（预期 `stale`），迁移后按既有准出流程重取一轮，判定转 `pass`。验证：`worktree_merge_check.py` 输出由 `stale/missing` 变为 `allowed=true`，且记录说明「无额外重跑」。

## 8. 集成校验

- [ ] 8.1 在 master 树上跑 `python skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py`，两者全绿。
- [ ] 8.2 全仓检索旧路径：`dev-notes/requirements/`、`dev-notes/proposals/`、`dev-notes/test-plans/` 在 `norms/`、`skills/`、`deploy/`、`docs/` 中出现 0 次（存量 `dev-notes/**` 旧树与 `openspec/changes/archive/**` 除外）。验证：检索输出仅落允许范围。
- [ ] 8.3 端到端演练：在临时 worktree 用新布局建迭代目录 → 跑 `deploy.sh test --layer unit` → 跑门禁，三者对同一目录一致。验证：证据落迭代内、门禁 `allowed=true`、`docs_triad` 四字段全 `ok`。

## Workflow follow-up

- 归档后确认 `skills/_shared/templates/dev-notes/` 与 `dev-notes/README.md` 仍在 master，未被分支版本覆盖。
- 独立小案（不在本 change 内）：`**版本**` 页脚全局改名（152 篇），与布局解耦。
- 存量 100 个旧文档目录与 219 个归档 change 保持不动；后续是否清理另案评估。
