# Tasks

## 1. 改前勘察（断言面清单）

- [x] 1.1 通读 `skills/_shared/tests/check_skill_copy_sync.py` / `check_core_snapshot.py` / `check_issue_ledger.py` / `check_demand_backlog.py` / `check_milestone_ledger.py` 与本 change 相关断言的断言面，产出「会踩的断言清单」；验证：清单逐条列出被改符号对应的断言位置与期望（重点确认 `carrier_state` 与 `carrier_problems` 在各 checker 中的耦合形态，以及 `sync_core_snapshot.py` 覆盖哪几份核心层文件）
- [x] 1.2 复跑基线：`python skills/_shared/tests/check_core_snapshot.py .`、`python skills/_shared/tests/check_skill_copy_sync.py .`、四册 checker 全绿并留痕；验证：五条命令均 rc=0，输出留作改动后对拍基线

## 2. 核心层规范收敛

- [x] 2.1 `norms/core/AGENTS-test.md`：`§1.4`（`:73`）与 §三「载体语言」（`:109`）的「执行载体」表述复核——测试义保留，[必须] 与冻结键 `test_units.carrier` 明确绑定（补一句「本规范所称执行载体即声明面 `carrier`」）；验证：grep `执行载体` 命中均在测试义上下文，且该文件对 `carrier` 的引用不引入第二义
- [x] 2.2 `norms/core/AGENTS-skill.md`：`:84`「载体（carrier）：`skill` 包 / `entry` / `CLI`」改中文前置「承载形态：…」，去掉英文 `carrier`（该英文已归测试义）；验证：该行 `carrier` 字样 0 命中，且「承载形态」三取值（skill 包 / entry / CLI）与 `docs/architecture/system-model.md` §7 一致
- [x] 2.3 `norms/core/AGENTS-glossary.md`：①「测试执行载体（runner）」条目辨识句补「本体系 `carrier` 只指此义」；②新增一节「同名词消歧纪律」（一术语一概念；同词多义 [必须] 带承载对象限定；新造同义自造词 [禁止]，只可经本表登记；不配检查器，理由见 design D7）；验证：`python skills/_shared/tests/check_norms.py .` 无新增 error（warning 数与基线同）、指针可解析、纪律节符合本文件「指针式、不复述定义正文」的体例

## 3. 契约快照面（核心层 → 快照）

- [x] 3.1 `norms/core/evidence-contract.md`（`:26` 字段表）、`gate-rubric.md`（`:61` 证据形状判据）、`verification-pipeline.md`（`:56-58` 三层装配句）中 `carrier` 的口径复核并补「执行载体」限定；验证：三文件内 `carrier` 每次出现均与「执行载体」同现（无裸用）
- [x] 3.2 跑 `python skills/_shared/sync_core_snapshot.py` 重生成 `skills/_shared/references/` 下三份快照，随即 `python skills/_shared/tests/check_core_snapshot.py .`；验证：双向对拍 rc=0，快照头行未被手改（`[禁止] 手写快照` 头行保持）

## 4. 流程层规范

- [x] 4.1 `norms/flow/AGENTS-deploy.md` §10.1（`:356`）与 §三（`:88`）的 `carrier` 键说明复核：键名不改、取值闭集不改，只补「执行载体」限定与「键是本体系 `carrier` 的唯一落点」一句；验证：§10.1 受限解析器允许的语法（平铺列表 / `#` 注释）未被改动破坏，`test_worktree_merge_check.py` 解析器用例仍绿
- [x] 4.2 `norms/flow/AGENTS-test-flow.md`（`:47` 证据字段、`:107` 静态检查载体句）同步限定；验证：grep `执行载体` 命中均在测试义上下文

## 5. 架构与参考文档

- [x] 5.1 `docs/architecture/system-model.md` §7（`:115` 图内 `Carrier` 节点、`:122` 定义句）改「承载形态」，去掉英文 `carrier`；`:48`/`:56` 既有「承载形态」用法复核不改义；验证：该文件 `carrier` 字样 0 命中，图与定义句同词
- [x] 5.2 `docs/reference/objects.md:81`（「owner：`aind` CLI（carrier）」）改为「（承载形态）」；验证：该文件 `carrier` 0 命中，与 §5.1 同词

## 6. 引擎与守卫键名

- [x] 6.1 `skills/_shared/scripts/ledger/ledger.py`：对外键 `carrier_state` → `assignment_state`（`dispatch-plan` 输出与 `parallel_snapshot` 段），四态常量注释与 `STALE_CANDIDATE_REASON` 文案同步改「承接态」；**内部函数名保留**（`parse_carrier` / `_classify_carrier` / `_carrier_segment`）；验证：`python -m pytest skills/_shared/tests/test_workitem_ledger.py skills/_shared/tests/test_dispatch_parallel.py -q` 全绿，`carrier_state` 字样 0 命中（白名单见 A9-2）
- [x] 6.2 三个台账 checker 的 `carrier_problems` 文案与错误串改「承接态」措辞（函数名保留）；验证：`check_issue_ledger.py` / `check_demand_backlog.py` / `check_milestone_ledger.py` 对现行台账 rc=0，且对应单测全绿
- [x] 6.3 `skills/_shared/worktree_merge_check.py`：`BEHAVIOR_CARRIER_SUFFIX` → `BEHAVIOR_SURFACE_SUFFIX`（值仍 `.md`）、`_classify_path` 返回值 `"carrier"` → `"behavior_surface"`、归类输出键 `carriers` → `behavior_surfaces`；验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 全绿（含 `test_program_surface_carrier_only_is_ambiguous` 改名后重跑）
- [x] 6.4 `skills/_shared/loop_ops_metrics.py`：统计键 `carriers` → `iterations`，报告文案「迭代载体」；验证：`python -m pytest skills/_shared/tests/test_loop_ops_metrics.py -q` 全绿，度量报告 `--json` 出口键为 `iterations`

## 7. skill 声明面（引擎小节 + 迭代载体措辞）

- [x] 7.1 六个 skill 的固定小节 `**执行载体**：` → `**引擎**：`（`aind-machine-provision`、`aind-machine-repair`、`aind-machine-observe`、`aind-machine-retire`、`aind-localenv-clean`、`aind-localenv-migrate`，共 8 处）；「承载者」措辞保留；验证：A9-1 断言 0 命中，逐处复核该节指向的脚本路径未变
- [x] 7.2 「载体」术语面全面收敛（判据改见 design D6 修正版）：迭代级 →「迭代载体」、行为载体 →「行为面」、`载体感知活跃` →「在途活跃感知」、`载体形态三分` / `载体A·B·C` →「在途形态三分」/「现场承载A·分支承载B·登记承载C」、`git 载体` →「git 对象」、数据载体本体 →「数据本体」、测试载体（等待类）→「测试执行载体」、跨载体 →「跨对象类」、载体状态码 / 载体被进程占用 / 换载体绕过 →「对象状态码 / 目录被进程占用 / 换通道绕过」、同一载体 →「同一机器」、宿主自己的载体 →「宿主自有通道」、典型载体 / 账本载体 / 文档载体 →「典型落点 / 账本 / 文档落点」；验证：裸用扫描（前置限定正则）仅剩 design D6 冻结表所列 21 处（小节名 `## 已合并载体残留（无主）` / 列名 `载体 / 进度` / 诊断串 `承接失效（载体已回收）→ 可重派`），其余 0 裸用
- [x] 7.3 `skills/aind-workitem-dispatch/SKILL.md:65` 与 `skills/aind-workitem-register/references/ledger-standards.md:111` 的 `carrier_state` 键名引用改 `assignment_state`，中文「承接态」；验证：两文件 `carrier_state` 0 命中，且与 §6.1 的引擎键名一致

## 8. 装配副本与全量回归

- [x] 8.1 跑 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/` 镜像，随即 `check_skill_copy_sync.py`；验证：副本同步 rc=0，SHA256 对拍零漂移
- [x] 8.2 全量套件：`python -m pytest skills/_shared/tests -q` + 各 checker 复跑；验证：全绿 rc=0，且与 §1.2 基线对拍（新增失败数为 0）

## 9. 验收判据（design D9）

- [x] 9.1 跑 A9-1 至 A9-3 三条 grep 断言并留痕（白名单按 design D9 表）；验证：A9-1、A9-2、A9-3 全部 0 命中，白名单项逐条列明
- [x] 9.2 跑 A9-4 至 A9-6（快照对拍 / 副本同步 / 声明面无漂移）；验证：三条均绿，`skills/aind-*` 目录数与 `docs/reference/mode-matrix.md` 计数声明未被改动
- [x] 9.3 人工层抽样复核 ≥10 处（覆盖 #1 承载形态 / #6 引擎 / #8 迭代载体三类），结论写入迭代 `test-reports/`；验证：抽样表逐行给出「原句 → 改后句 → 语义是否失真」

## Workflow follow-up

- `aind-feature-qualify` 准出（迭代三件套、分层测试证据）→ `aind-feature-admit` 合入归档。
- 合并顺序：本 change 先合 master，批次 ⑤ `checker-consistency` 后 rebase（design D10）。
- 归档阶段复核台账 F-88 / D-08 并关闭（承接反查）。
