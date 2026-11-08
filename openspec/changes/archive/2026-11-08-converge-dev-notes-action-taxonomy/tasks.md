# Tasks

## 1. 规范层（判据权威先行）

- [x] 1.1 改 `norms/AGENTS-docs.md` §1.8：布局改版（迭代目录收 `dev-notes/feature/`、顶层动作类清单 feature/analysis/governance/host/test-reports/archive、治理与分析动作子目录粒度、`archive/` 史前层）+ 三件套豁免条款（页脚 `**形态**：纯文档` 声明 + 白名单 `docs/ articles/ dev-notes/` 机械复核 + 未声明从严 + `exempt` / `not_applicable` 取值）+ 存量边界段改口径指向 `archive/`，并更新结尾「最后更新 / 版本」。验证：`python skills/_shared/tests/check_norms.py` 通过，§1.8 与 dev-notes/README 互为指针不复述
- [x] 1.2 改 `norms/AGENTS-test.md` §3.1（G3「无计划即阻断」补 `not_applicable` 例外：仅限形态声明且机械复核通过）、§3.2（迭代内证据路径改 `dev-notes/feature/<iter>/`，根布局回落口径不变），更新元数据。验证：`check_norms.py` 通过
- [x] 1.3 重画 `norms/agents-defaults.yaml` 的 `layout.dev_notes`（七顶层条目 + feature 内部结构 + governance/analysis 子目录粒度 + archive/）。验证：YAML 解析通过 + `python -m pytest skills/_shared/tests/test_norms_resolver.py -q` 全绿

## 2. 引擎层

- [x] 2.1 `skills/_shared/dev_notes_layout.py`：新增迭代目录基路径常量（`dev-notes/feature/`）与形态声明解析（页脚 `**形态**` 行）。验证：`python -m pytest skills/_shared/tests/test_dev_notes_templates.py -q` 全绿
- [x] 2.2 `skills/_shared/worktree_merge_check.py`：`resolve_iteration` 扫描基路径改 `dev-notes/feature/`，`plan_text_of` / `_evidence_roots` / `docs_triad` 三处读点同步拼接，`FINGERPRINT_EXCLUDES` 改 `dev-notes/archive/` 整体排除；存量相关单测路径同步。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿
- [x] 2.3 `worktree_merge_check.py` 新增豁免判定：页脚形态声明 + 本轮 diff ⊆ 白名单复核（违例阻断并给出违例路径），`docs_triad` 新增 `exempt` 取值，G3 新增 `not_applicable` 结局。验证：新增单测三例全绿——未声明从严（现行阻断不变）/ 声明且白名单内（exempt + not_applicable）/ 声明但越界（阻断并列出违例路径）
- [x] 2.4 引擎层全量回归。验证：`python -m pytest skills/_shared/tests/ -q` 全绿

## 3. 入口层

- [x] 3.1 `deploy/deploy.sh`：迭代目录反查与证据落点改 `dev-notes/feature/<批次>-<feat_dir>/`，无迭代目录时回落根 `dev-notes/test-reports/<执行单元>/` 口径不变。验证：`bash deploy/tests/entry-contract.test.sh` 全绿（注：本机无 kubectl，集群段 (1)(2)(3)(5r)(6)(6d)(6i) 按测试文件自身约定显式 SKIP；离线段 (5)(7)-(11)(6n) 全绿——(6n) 页脚守卫证明 `feature/` 反查已生效；集群全量复跑归 8.1）
- [x] 3.2 `deploy/tests/entry-contract.test.sh`：`GUARD_DIR` / `D6D_DIR` / `D6M_DIR` 等全部路径断言与用例数据同步到 `feature/` 布局，新增「迭代目录在 feature/ 下时证据落迭代内」断言。验证：契约测试全绿（pass=93 fail=0 skip=7；随本任务修正 (6d) 段「离线」误标——static 层经 job_run 需集群真实出证，桩不执行容器脚本，收编入 kubectl 守卫与 (6i) 同口径，clean-up trap 补 D6D_DIR/D6M_DIR 兜底）

## 4. skill 文本层

- [x] 4.1 改 `and-feature-qualify`：SKILL.md（迭代目录路径 ×2、门禁豁免分支句）+ `references/verify-standards.md`（§二 三件套核对豁免分支与 `exempt` 留痕、表态段读取的 `not_applicable` 分支、§六 报告与证据落点路径）。验证：`grep -r "dev-notes/<YYYY" skills/and-feature-qualify/` 无旧布局残留（注：随改同步修正 §三/§六/§八 中本已偏离 §3.2 的根路径证据写法 → 迭代内；verify-standards 版本 2.5 → 2.6）
- [x] 4.2 改 `and-feature-admit`：SKILL.md 门禁行 + `references/integration-standards.md`（门禁判据含 `exempt`、证据双路径改 `feature/` 基、集成收口报告落 `governance/<ts>/`）。验证：同上 grep 无残留（integration-standards 版本 2.6 → 2.7）
- [x] 4.3 改 `and-env-tidy`（governance-standards 报告落 `governance/<YYYYmmdd-HHMMSS>/`）、`and-feature-discard`（discard-standards 最新报告定位改最新目录名）、`and-worktree-audit`（audit-standards 分析落 `analysis/<YYYYMMDD>-<主题>/` 子目录）。验证：三文件内旧落点 grep 无残留（版本 2.1→2.2 / 1.4→1.5 / 0.6→0.7；audit 版本记录补 2026-11-08 条目）
- [x] 4.4 核对 `and-localenv-govern` 无需改动（`host/` 落点已合分类学）。验证：grep 确认其落点引用不含迭代目录与 governance 路径，核对结论记入任务勾选时注记（核对结论：其引用面仅 `dev-notes/host/<hostname>/` 四类产物与 `rollback/` 子目录——顶层 `host/` 动作目录在分类学中原样保留、内部结构不变；无 `feature/` 迭代路径、无 governance 报告路径，无需改动）

## 5. 模板层

- [x] 5.1 改 `skills/_shared/templates/governance-report.md` 与 `integration-report.md`：落盘路径改 `<子目录>/report.md`，取值枚举加 `exempt` / `not_applicable`（integration-report 未合并原因枚举同步）。验证：`python -m pytest skills/_shared/tests/test_integration_report_template.py skills/_shared/tests/test_dev_notes_templates.py -q` 全绿（随改补：integration 门禁判据补纯文档豁免唯一例外、语义对齐结论加「豁免」取值、证据寻址双路径落 `feature/` 基；两模板版本记录补 2026-11-08 条目）
- [x] 5.2 改 `skills/_shared/templates/qualify-report.md`：门禁留痕行加「形态声明 / 复核结果」字段。验证：模板测试全绿（判定取值 = 引擎 `pure_doc` 留痕（declared / review 四态 / violations 摘要），填写规则同步，三件套取值枚举加 `exempt`，版本记录补条目；全量 288 passed 含副本同步守卫）

## 6. 文档层

- [x] 6.1 重写 `dev-notes/README.md`：动作分类学总账表（类 → 目录 → 实例粒度 → 唯一生产者）、迭代目录 `feature/` 布局与页脚（含 `**形态**` 行写法）、证据落点、`archive/` 说明；保持「不维护实时索引」与「不复述 §1.8」纪律。验证：与 AGENTS-docs §1.8 交叉核对指针一致（六条目总账 / 页脚三行写法 / 豁免声明从严口径 / archive 三条性质均与 §1.8 逐条对上，只讲落点不复述判据）
- [x] 6.2 同步 `docs/` 引用面（roadmap、architecture 四篇、technical/skill-system/entry-matrix 等涉及 dev-notes 布局描述处）。验证：`grep -rn "dev-notes" docs/` 逐处核对为新布局口径（改 6 文件 19 处：application / business / data / entry-matrix / governance-loop / ops-skills-manual——含 mermaid 图与 ASCII 链路图内节点文本；roadmap:86、technology:19、data:20/47 概念级总述无需改；ops-skills-manual:15 and-machine-manage 落根 `test-reports/` 属机器域非迭代证据，分类学下原样保留）

## 7. 存量迁移（代码与规范改动全部提交后执行）

- [x] 7.1 `git mv` 六个迭代目录（2026.11.07-* ×2、2026.11.08-* ×4）进 `dev-notes/feature/`。验证：`git status` 无未预期改动；对六个分支跑 `worktree_merge_check.py --branch <分支>` 的迭代解析全 `ok`（注：全部 R 纯 rename；实测跑了七分支含本迭代自身——其目录建库时已按新布局在 feature/ 下，七分支 iteration_status 全 ok、docs_triad 全 ok）
- [x] 7.2 `git mv` `proposals|requirements|test-plans/` 三树进 `dev-notes/archive/`（保持兄弟结构），archive 内留一行「时间点快照，互引路径不回改」说明。验证：全仓检索 `dev-notes/(proposals|requirements|test-plans)` 在 norms/skills/deploy/docs 活跃面 0 残留（存量树与归档 change 除外）（注：新建 archive/README.md 承载说明；grep 两处命中均非残留——agents-defaults.yaml 迭代内 `requirements.md` 文件名误中、data.md:38 归档去向说明本身）
- [x] 7.3 `git mv` `analysis/` 7 个平文件 → `analysis/<原文件名去后缀>/`、`governance/` 100 个平文件 → `governance/<原文件名去后缀>/`（内部文件名不强改）。验证：两目录 `ls` 无平级 `.md` 文件，抽查 3 个子目录内容完整（注：实际数 analysis 9 / governance 101（任务清单为摸排时估值）；迁移后 analysis 13 子目录（4 旧 + 9 新）、governance 101 子目录；git mv 需先 mkdir 目标目录）
- [x] 7.4 `test-reports/` 98 个旧执行单元目录原地不动的决定复核（确认无规范或脚本引用其位置变化）。验证：grep 检索根 test-reports 消费点仅剩 master 与入口回落路径（注：全部命中逐处核对——norms 两类落点定义、引擎回落寻址、入口回落断言、master 集成验证报告落 `test-reports/master/`、test-report.md 模板 `<feature>` 为执行单元形状示例；99 目录（98 旧 + master）原地未动，无一处要求旧目录搬家）

## 8. 全量验证

- [x] 8.1 引擎与入口全量：`python -m pytest skills/_shared/tests/ -q` 全绿 + `bash deploy/tests/entry-contract.test.sh` 全绿。验证：两条命令退出码 0（pytest 288 passed / 契约 pass=93 fail=0 skip=7；契约集群段按文件自身约定 SKIP，全量复跑需测试机，留痕见迭代内 `test-reports/verify-legacy-paths.md`）
- [x] 8.2 全仓旧路径检索清零并留痕：`norms/ skills/ deploy/ docs/` 中 `dev-notes/<YYYY.MM.DD>-`、`dev-notes/proposals`、`dev-notes/requirements`、`dev-notes/test-plans`、`dev-notes/governance/<ts>.md` 平文件式落点出现 0 次（存量树与归档 change 除外）。验证：检索输出记录进本迭代验证材料（五模式真残留 0；`dev-notes/requirements` 2 处命中均非残留——agents-defaults.yaml 模板文件路径误中、data.md 归档说明本身；全量输出留痕 `test-reports/verify-legacy-paths.md` §8.2）
- [x] 8.3 新布局端到端复核：六迭代目录在新基路径下 `docs_triad` 复测全 `ok`；`resolve_iteration` 对不存在分支报 `missing`（不误读 archive/ 与 test-reports/ 内容）。验证：判定 JSON 输出留痕（六分支 iteration_status 全 ok + triad 全 ok；负例两枚——不存在分支 missing、archive 内真实 change 名 `add-capability-unit-selection` 亦 missing 且 reason 仅指向 `feature/` 基路径；JSON 留痕 `test-reports/verify-legacy-paths.md` §8.3）
