# Tasks

## 1. gate 解析器折叠拦截（finding：折叠指示符缺口 · WARNING）

- [x] 1.1 `skills/_shared/worktree_merge_check.py` 值位语法检查扩集：在既有锚点 / 引用检查位补 `>` / `|` 前缀判定（覆盖 `>-` `|2` 等修饰形态），报「声明不可解析」带行号，注释锚定 §10.1 形状禁令；验证：手工构造 `name: >` 声明跑 `test_units_of` 返回 err 含行号
- [x] 1.2 `skills/_shared/tests/test_worktree_merge_check.py` 畸形清单补折叠用例（`name: >`、`carrier: |`、`name: >-`），断言 fail-closed 且报行号；验证：`pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全量 pass

## 2. 入口同构补丁与注释修正（finding：同构缺口 + 注释援引不实）

- [x] 2.1 `deploy/deploy.sh` 内嵌解析器在与 gate 同构的值位检查处补 `>` / `|` 判定（错误信息带行号、指 §10.1），两处注释互相指认同构关系；验证：临时畸形 `project.yaml` fixture 经入口 `test_units_for` 以「声明不可解析」退出（非零），合法 fixture 行为不变
- [x] 2.2 `deploy/deploy.sh` `evidence_emit` 注释（「§3.2 补：carrier 记 null」处）改述实际行为——无声明 / 端到端**省略字段**，并指 `AGENTS-test.md` §3.2；验证：全文件 grep 无「记 null」残留，注释与 `**({"carrier": ...} if carrier else {})` 行为一致

## 3. 全层豁免可见性（finding：损坏声明面静默放行）

- [x] 3.1 `worktree_merge_check.py` 结果结构增 `notes[]` 非阻断通道（模块头结构注释 `{ allowed, reasons[], notes[], ... }` 同步更新），`tu_err` 在 unit / systest 双双显式豁免时写入 `notes`（带行号与「声明不可解析」字样），`allowed` 判据不变；验证：新增单测——双豁免 + 损坏声明 → `allowed=true` 且 `notes` 命中
- [x] 3.2 激活层语义回归：激活层上 `tu_err` 仍进 `reasons` 且 `notes` 为空；验证：单测用例覆盖激活 + 豁免两分支，pytest 全量 pass

## 4. 规范与模板口径收敛（finding：carrier 三处口径 / §1.3 指针落空 / 模板「唯一权威」）

- [x] 4.1 `norms/AGENTS-test.md` §3.2「必含字段」清单补 `carrier`（unit / systest 随入口装配产出携带；端到端 / 退化单位无声明省略字段，[禁止] 写 null）并作该字段唯一权威；文件尾版本号 bump；验证：`check_norms.py` 通过，字段清单与 deploy.sh 实际产出逐字段对账一致
- [x] 4.2 `norms/AGENTS-test.md` §1.3 消费契约括注自足化：删「消费契约见 `./norms/AGENTS-deploy.md` §10.1」落空指针，消费表述收敛为「合并门禁按本节 fence 格式机械解析」（声明面形态指针维持 §1.2 / §1.4 既有指向）；验证：`check_norms.py` 锚点解析通过，全文无「消费契约见」悬空引用
- [x] 4.3 `skills/_shared/templates/test-report.md` 结构声明改口：「唯一权威」改为「两件套与字段约定唯一权威在 §3.2，本模板为 report.md 形状示例，渲染面以入口 `evidence_emit` 为准」；:42 carrier「必带」措辞改指 §3.2；`skills/_shared/references/verification-pipeline.md` carrier 字段描述如与 §3.2 不一致则对齐；验证：全仓 grep「唯一权威」零残留，模板字段清单与 §3.2 一致

## 5. 归档产物勘误（finding：design.md 旧稿矛盾 · WARNING + 计划数字歧义）

- [x] 5.1 `openspec/changes/archive/2026-11-01-declare-test-activation-and-carrier/design.md` Risks 段旧稿行（「本仓 deploy.sh 只实现 local 装配」）更新为与决策 3 一致的表述（本仓已实现 shared-runner 装配分派），句尾附勘误标记（含本 change 名）；验证：读回决策 3 与 Risks 行表述一致，勘误标记可追溯到本 change
- [x] 5.2 `dev-notes/test-plans/declare-test-activation-and-carrier/README.md` 「三份证据」处改为义务面口径（unit andops / cli 两份 + systest 一份 + e2e 一份 = 义务 4 份）；验证：读回 :4 与 :33 数字口径一致

## 6. 集成验证与收口

- [x] 6.1 装配面副本同步：skills/ 命中面（共享引擎脚本、模板、references）镜像至 `.opencode/skills/`；验证：改动文件逐份 SHA256 对账一致
- [ ] 6.2 门禁自证：对当前工作树实跑 `worktree_merge_check.py`；验证：`allowed=true`、三层 pass、JSON 含 `notes` 键且为空
- [ ] 6.3 经入口分层测试回归：unit / systest / e2e 按声明义务执行；验证：`summary.json` 三层 pass，证据携带 `code_fingerprint` 绑定本轮 HEAD

## Workflow follow-up

- 按 and-feature-qualify 流程收口：补测试计划（表态段三层表态）、分层测试证据与一致性核对报告，推送分支。
- 准出后交 and-feature-admit 执行合并门禁（G3）、feature→master 合并与归档。
- 归档时同步核对报告：本 change 的核对结果应零 finding 或记账新 finding。
