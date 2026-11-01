# Tasks

## 1. 规范先行（激活面与载体面 schema）

- [x] 1.1 `norms/AGENTS-test.md` §1.3/§3.1：定死计划表态机器读面——README 内嵌 ` ```test-stances ` fence 块格式（`layer_stances` 逐层 `layer` + `stance` + `reason`）、三态语义（`needed` / `not_needed`（[必须] `reason` 非空，空则视同 needed）/ 段或层缺失视同 needed）、「显式表态是唯一合法豁免通道，沉默不再豁免」写为 [必须] 条款；§3.1 分层映射（L81）改述为按 fence 表态声明需要 / 不需要。版本 2.4 → 2.5、更新「最后更新」。验证：`python skills/_shared/tests/check_norms.py .` errors=0，通读 §1.3/§3.1 无「未提及 = 未声明需要」旧口径残留
- [x] 1.2 `norms/AGENTS-test.md` §1.4（L56）与 §五（L167）：悬空落点修复——「执行载体由项目 topology 声明」改指 `./norms/AGENTS-deploy.md` §10.1 的 `carrier` 声明；§五「载体语言」段语义保留、落点同步（执行载体声明 = `test_units.carrier`，决策理由留技术方案文档）；[禁止] 以执行载体回填层定义的边界条款不动。验证：check_norms errors=0，grep `norms/AGENTS-test.md` 无悬空「topology」
- [x] 1.3 `norms/AGENTS-deploy.md` §10.1：`test_units` 每项增 `carrier` 字段——枚举写死 `local` / `in-image` / `shared-runner` 三个执行环境原型、写明「只管执行环境，被测形态归 `./norms/AGENTS-test.md` §4.3」边界、受限解析合法输入域扩展声明；§三动词表（L83）「执行载体由项目 topology 声明」改指 §10.1 `carrier`。版本 3.7 → 3.8、更新「最后更新」。验证：check_norms errors=0，grep `norms/AGENTS-deploy.md` 无悬空「topology」

## 2. 门禁实现（stances 三态解析 + carrier 对账）

- [x] 2.1 `skills/_shared/worktree_merge_check.py` 的 `extract_declared_layers` 重写为 stances fence 解析：逐行扫描定位 ` ```test-stances ` 围栏（自定义标记，防误匹配普通 yaml 块），沿用受限解析范式（`utf-8-sig` 容 BOM、两空格缩进平铺、`#` 注释、fail-closed 报错含行号）；返回三态（needed / not_needed / 未表态视同 needed）；无 fence 段 = 全层视同 needed（计划缺失从严 D3 延伸）；`LAYER_KEYWORDS` 关键词器退役。验证：单测覆盖——三态各一例、`reason` 空视同 needed、无段全层从严、fence 畸形（未闭合 / 非法 stance / 非法 layer / 流式语法）fail-closed 带行号
- [x] 2.2 `judge` 装配 carrier 一致性对账：证据 `carrier` 与声明不符 → `stale`；证据无 `carrier` 字段 → 放行（存量兼容）；退化单位与 e2e 不对账 carrier；`_SEVERITY` 口径不变。验证：单测覆盖——不符判 stale、无字段放行、一致通过、退化路径不受影响；现有 30 个测试全量回归通过
- [x] 2.3 模块头注释与判定口径注释同步（`test_units_of` 注释、`extract_declared_layers` docstring、文件头判定口径段与新行为一致），grep 无关键词器残留注释。验证：`grep -n "LAYER_KEYWORDS\|关键词命中" skills/_shared/worktree_merge_check.py` 零命中

## 3. 本仓原子切换（声明落值 + 入口装配）

- [x] 3.1 `deploy/project.yaml` 的 `test_units` 各单位增 `carrier` 落值（andops / cli 均 `shared-runner`——本仓测试经 ns 内 Job + 共享 runner 镜像栈执行，实现期核实修正，见 design 决策 3），注释指向 §10.1 schema。验证：`worktree_merge_check.py` 的 `test_units_of` 可读且各单位 carrier 取出正确
- [x] 3.2 `deploy/deploy.sh`：`verb_test` 读声明 carrier 分派装配（实现 `shared-runner` 分支 = 现状 `job_run` 路径；其余原型 die fail-closed 提示「该 carrier 装配未实现」，[禁止] 静默回退）；`evidence_emit` 签名增 carrier 参数并写入 `summary.json`（取自声明；e2e 可空）。验证：`bash -n deploy/deploy.sh` 通过；本地 dry 核对 `--layer unit` 装配路径与 `summary.json` 产出含 `carrier` 字段（dry 全过：manifest「unit carrier」对、summary/report 含 carrier、e2e 无字段、非法 carrier die、退化单位默认分支）
- [x] 3.3 本仓在途 feature 的测试计划补 `test-stances` 段（首批实跑自证）。验证：门禁实跑输出三态判定符合计划表态（表态段解析三层全 needed；judge 实跑 per_layer 三层均 missing 阻断——needed 层缺证据即对账，符合表态语义）；`dev-notes/test-plans/<feature>/README.md` 的 stances 段与散文表述一致

## 4. 指引面对齐（随 skill 分发）

- [x] 4.1 `skills/and-feature-admit/references/integration-standards.md` G3 段重述：L42「门禁只判存在的证据，不猜缺席的应用」改写为「按声明逐义务单位对账，缺席的义务单位即缺证据」口径；G3 表格（L34-38）按 stance 语义重述——`not_needed` 列「证据缺失 / `not_executed` / `fail` 均放行（显式豁免）」；L46 计划缺失从严与「沉默视同 needed」口径并述。验证：grep 无「不猜缺席」残留；表格语义与门禁单测行为逐格一致（4 个对照测试全过）
- [x] 4.2 `skills/and-feature-admit/references/integration-standards.md` AI 门禁层（L118 附近）补语义检查项：证据须由收集方派生、[禁止] 手写 / 手抄 `summary.json`（与 `skills/and-feature-qualify/references/verify-standards.md` L118 原则同口径，AI 层职责清单列举）。验证：检查项存在且引用同源原则；check_skill_contracts 通过（exit 0）
- [x] 4.3 `skills/and-feature-qualify/references/verify-standards.md` 两路并置分清：L117 / L165 / L58「计划声明不需要」（stance 豁免，不产生证据义务）≠「证据记 `not_executed`」（承诺需要但未执行的事实记录）分句表述；L86「项目 topology 声明的载体」改指 §10.1 `carrier`。验证：grep 三处「不需要」语境逐条核对语义分清（清零，均已改为表态豁免 / 事实记录两路措辞）；无悬空「topology」
- [x] 4.4 `skills/_shared/references/verification-pipeline.md` §四证据产出点措辞同步（产出环境按声明面 carrier）+ `skills/_shared/templates/test-report.md`：`summary.json` 形状增 `carrier` 字段说明（取自声明；无字段的历史证据放行；e2e 可空）。验证：模板形状与 `evidence_emit` 产出逐字段一致（八键比对全过、无 started_at/finished_at 残留、counts 桶一致）；check_skill_contracts 通过（exit 0）。附：模板 counts 桶名与 evidence_emit 的既有漂移（tests/failures/invalid_skips → cases/failed/not_executed）一并修正，gate 的 `invalid_skips` 判定以「判定器通用规则」标注保留

## 5. 一致性守卫

- [x] 5.1 全仓 grep 一致性：悬空「topology」清零（`norms/` + `skills/`）；「门禁只判存在的证据 / 不猜缺席」旧口径清零；carrier 枚举外无新增项目特有内容（项目无关性复核）。验证：grep 输出逐条核对归位正确（三模式全仓零匹配；`shared-runner` 仅存于 §10.1 枚举定义与 §4.3 载体语言举例，非项目写死）
- [x] 5.2 体系守卫全绿：`python skills/_shared/tests/check_norms.py .` errors=0、`python skills/_shared/tests/check_skill_contracts.py` 退出码 0、`python -m pytest skills/_shared/tests/ -q` 全量通过（含新增 stance / carrier 用例）。验证：三条命令退出码 0（pytest 165 passed 含 article-validate 全量；模板新增规范引用后补「引用基准：AndOps 仓库根」声明，`check_verification_pipeline` 10/10 转绿）

## Workflow follow-up

- 经标准入口跑 qualify 全链验证（unit -> build -> up -> systest -> e2e），三层证据齐备；重点自证：`summary.json` 含 `carrier` 字段、门禁对账含 carrier 一致性首次实跑、stances 三态判定符合计划表态。
- 人判复核首份带 stances 段测试计划（三态表态 + `not_needed` 理由非空）。
- 迁移提示随 update 分发写明：未合并分支补 `test-stances` 段即可，历史计划不回改。
- Archive the change after the project's review requirements are satisfied.
