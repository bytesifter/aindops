# Tasks

> **前置条件**：本期实施依赖上期 change `converge-dev-notes-action-taxonomy` 的产物（archive/ 三树、§1.8 分类学、回落收容语义均在其未合并的 feature 分支上）——实施开工前该 change [必须] 先经 and-feature-admit 准入合并进 master，本期在合并后的 master 上开工。

## 1. 规范先行（norms 唯一权威源）

- [x] 1.1 修订 `norms/AGENTS-docs.md` §1.8：删 archive/ 条目；test-reports/ 语义缩编为「回落收容」（契约沙箱 / 违规直跑 / 散装手动验证）；feature/ 说明补历史迭代目录形态（legacy/ + 身份锚）——验证：§1.8 无 archive 行、与 agents-defaults.yaml layout 零矛盾、元数据版本号递增
- [x] 1.2 修订 `norms/AGENTS-test.md` §3.2：master 集成验证证据落点改为 `governance/<ts>/evidence/`（随 admit 档案袋）——验证：§3.2 无 test-reports/master 落点、与 AGENTS-docs §1.8 交叉引用一致
- [x] 1.3 同步 `norms/agents-defaults.yaml` layout.dev_notes：去 archive、去 master 语义、补历史迭代目录嵌套形态——验证：yaml 可解析、layout 与 §1.8 逐条一致
- [x] 1.4 `dev-notes/README.md` 总账新增无主文档处置规则一行（优先考古归位，真无主开 change 定去处）——验证：grep 处置规则命中、与 archive 删除决策一致

## 2. 引擎核对与入口适配

- [x] 2.1 G3 引擎零改动核对：`skills/_shared/worktree_merge_check.py` 双路径并集在迁移后形态下的语义核对 + `FINGERPRINT_EXCLUDES` 覆盖面核对——验证：`python -m pytest skills/_shared/tests/ -q` 全绿（288 基线）
- [x] 2.2 `deploy/deploy.sh` evidence_emit 平铺改造（去 latest/ 指针层）：`evidence_root()`（:311-321）与 `EV_ROOT`（:334/:336/:398）适配——验证：`& "D:\Program Files\Git\bin\bash.exe" deploy/tests/entry-contract.test.sh` 全绿（集群段按约定 SKIP）
- [x] 2.3 skill 文本同步：and-feature-admit integration-standards.md 集成验证证据落点（§141）改写 + and-feature-qualify verify-standards.md 证据落点核对——验证：`skills/` 下 grep 无 test-reports/master 残留
- [x] 2.4 修正 `docs/user-guide/ops-skills-manual.md` 机器域「首验证据落 dev-notes/test-reports/」孤儿声明（:15）——验证：grep 修正后与 and-machine-manage skill 文本一致

## 3. 考古映射生成（迁移前置，纯分析落表）

- [x] 3.1 将探索期 iter-map 方法扩为迁移映射脚本：逐 merge diff 认领，生成「源 → 目标」映射清单（181 认领键 + 20 未认领键分组标注）——验证：清单覆盖 201/201 键、181 键零冲突复核、脚本与清单留痕本迭代 test-reports/
- [x] 3.2 20 个未认领键逐个考古（三源法：A 提交定位 + 提交信息 change 名 + 名字精确匹配 openspec 归档），产出归位判定表——验证：20/20 有判定态（归位 / 回落收容登记 / 待考登记）
- [x] 3.3 master 92 次 runs 对齐分析（时间戳窗口 + admit 报告内层证据计数交叉验证），产出对齐清单——验证：92/92 有对齐目标或收容登记、抽样 5 条人工复核命中

## 4. 考古迁移执行（纯 git mv，不改内容）

- [x] 4.1 批量搬移三树 103 目录与证据 98 目录进还原迭代目录（`<merge日期>-<feat_dir>/legacy/<树名>/<change名>/` 与 `test-reports/`）——验证：搬移前后文件数与字节数守恒核对全过
- [x] 4.2 批量生成 81 个还原迭代目录的 README 身份锚（「考古还原，非当期产物」声明 + 原分支全 ref + merge 哈希 + 认领键清单 + 互引路径失效注记）——验证：81 个 README 齐备、抽样 3 个页脚锚与 git log 命中
- [x] 4.3 master 92 次 runs 按 3.3 清单归位 `governance/<ts>/evidence/runs/`（对不上者按判定表回落收容登记）——验证：对齐清单逐条落位、governance 目录计数守恒
- [x] 4.4 拆除 `dev-notes/archive/`（含 README.md 封存说明的处置）——验证：archive/ 目录不存在、全仓旧路径检索真残留 0

## 5. 漏网点与配置同步

- [x] 5.1 `openspec/config.yaml` context 的 dev-notes 描述更新为新布局（历史迭代形态 + 回落收容 + 无 archive）——验证：context 与 §1.8 逐条一致
- [x] 5.2 norms 修订处附存量项目迁移指引段（其他项目 deploy/ 自理的接引说明，一段话）——验证：指引段命中 AGENTS-docs 或 AGENTS-deploy 修订处、不含规则正文复述

## 6. 全量验证与留痕

- [ ] 6.1 全量 `python -m pytest skills/_shared/tests/ -q`——验证：全绿且数量不低于 288 基线
- [ ] 6.2 deploy 契约测试 `& "D:\Program Files\Git\bin\bash.exe" deploy/tests/entry-contract.test.sh`——验证：pass=93 fail=0（集群段按文件约定 SKIP）
- [ ] 6.3 旧路径残留检索（`dev-notes/archive/`、`test-reports/master/`、旧平铺三树路径、latest/ 指针残留）——验证：真残留 0
- [ ] 6.4 七分支 iteration_status 抽查 + archive 误读负例——验证：全 ok、负例按预期拒绝
- [ ] 6.5 验证留痕落 `dev-notes/feature/<本期迭代>/test-reports/verify-strata-migration.md`——验证：留痕文件存在且含各任务验证输出

## Workflow follow-up

- and-feature-qualify 准出（固化为提交、合入 master 同步、部署验证、分层测试证据、推送）
- and-feature-admit 准入合并（合并门禁判定、--no-ff 合并、变更归档、master 集成验证）
- 集成验证证据落 `governance/<ts>/evidence/`（按本期改后的规范执行，自证新落点）
