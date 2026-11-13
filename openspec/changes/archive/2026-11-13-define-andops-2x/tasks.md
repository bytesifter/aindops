# Tasks

> 本 change 是 2.x 体系重构的程序单，按 P0-P6 分阶段；每组自带测试与文档，末组只做集成校验。P7 release 另行立项。

## 0. 架构冻结（P0）

- [x] 0.1 新建 `docs/README.md` 文档地图：6 类文档、受众、权威、版本；验证：6 类各至少一行，所有链接可达
- [x] 0.2 新建 `docs/architecture/system-model.md`：5 线 / 8 缝 / 6 权限 / mode / contract / carrier；验证：5 线 8 缝 6 权限齐全，与 design D1/D2 无冲突
- [x] 0.3 新建 `docs/architecture/README.md` 架构族导航；验证：指到 system-model / lines / contracts / deployment / technology
- [x] 0.4 以本 change `design.md` 作为 2.x 架构决策源留痕；验证：D1-D8 与 system-model 关键词一致（grep 校验）

## 1. 契约族（P1）

- [x] 1.1 新建 `_shared/references/report-contract.md`：envelope / schema / lifecycle / paths / validation 五段；验证：文档五段齐全，模板引用可解析
- [x] 1.2 新建 `_shared/templates/reports/` 8 类 schema 骨架（qualify / integration / test / governance / discard / audit / machine / readiness）；验证：8 文件存在，每份声明受众三面与路径
- [x] 1.3 实现 `_shared/report.py`（JSON → Markdown 渲染 + 结构/字段/追加校验，纯标准库）；验证：新增 `test_report_contract.py`，覆盖渲染、校验、T2 追加拒绝
- [x] 1.4 新建 evidence / declaration / ledger / norm-ownership 四份契约；复用既有 `reclaim-contract.md`（不重复造）；验证：每份含权威、边界、引用指针，`check_norms.py` 不误报
- [x] 1.5 新增契约检查器（`check_contracts.py` 或并入现有 checker）：断言契约文件头与引用；验证：pytest 正/负样例，对仓跑 rc=0
- [x] 1.6 文档：`docs/architecture/contracts/README.md` + 六份契约页（report / evidence / declaration / ledger / reclaim / norm-ownership）；验证：索引链接可达，契约与页一一对应

## 2. mode 声明（P2）

- [x] 2.1 新建 `_shared/references/mode-schema.md`：`id / type / line / path / terminal / gate / contracts` 六字段与 flow / capability 判据；验证：与 design Interfaces 一致
- [x] 2.2 14 个 `SKILL.md` 的执行入口段加 `**模式**` 表（每 mode 一行）；验证：14/14 存在；flow 有 terminal + gate，capability 无 gate
- [x] 2.3 `check_skill_contracts.py` 增 mode 断言（至少一 mode、类型闭集、flow/capability 字段约束）；验证：正/负样例，14 skill rc=0
- [x] 2.4 文档：`docs/technical/mode-system.md`（6 权限 + mode 级类型 + machine-manage / discard / tidy 示例）；验证：与 mode-schema 互链
- [x] 2.5 同步 `.dsh/skills` 副本；验证：`check_skill_copy_sync.py` rc=0

## 3. 判定器（P3）

- [x] 3.1 新建 `_shared/references/gate-rubric.md`：机械面（引擎字段）/ 语义面（R→D→T、证据形状、任务完整性、内容面结论）/ findings schema / disposition；验证：与 design D4 一致
- [x] 3.2 新建 `skills/and-feature-assess/SKILL.md` + `references/assessment-standards.md`（capability，出建议不出 allowed）；验证：`check_skill_contracts.py` 0 命中，mode=capability
- [x] 3.3 评估器机械+语义实现：调用 `worktree_merge_check.py`，输出 `findings[] + recommended_disposition`；验证：新增 `test_feature_assess.py`，覆盖 allow / block / needs_human 三类夹具
- [x] 3.4 改造 qualify / admit 标准：改为「评估器 → 流程放行」，删除重复 gate 语义；验证：grep 无重复判定段；双跑 engine allowed=false → assessor block，一致
- [x] 3.5 文档：`docs/architecture/lines/delivery.md` + `docs/technical/assessment.md`；验证：判定器/流程边界与调用时序可读
- [x] 3.6 同步 `.dsh/skills` 副本；验证：`check_skill_copy_sync.py` rc=0

## 4. 环境盘点归一（P4）

- [x] 4.1 `and-worktree-audit` 扩为环境盘点唯一能力（in-flight + 残留 + ns / 镜像）；验证：SKILL/references 更新，mode=capability，报告分节
- [x] 4.2 `and-env-tidy` 拆盘点 / 处置：盘点读取委托 worktree-audit，处置保留 flow；验证：tidy SKILL 不再含盘点实现，mode 表更新
- [x] 4.3 `and-feature-discard` 候选来源接 inventory 报告；验证：候选章节引用 inventory，不再反推现场
- [x] 4.4 测试：inventory / tidy / discard 的 report-only 兼容与单源盘点；验证：pytest 3/3 + dry-run 报告（宿主无 opencode，记 not_executed）
- [x] 4.5 文档：`docs/architecture/lines/environment.md`；验证：对象 / 权限 / 门 / owner 表齐全
- [x] 4.6 同步 `.dsh/skills` 副本；验证：`check_skill_copy_sync.py` rc=0

## 5. 治理台账（P5）

- [x] 5.1 新建 `skills/and-workitem-ledger/`（register / grade / close，capability，单写者）；验证：SKILL + mode 表，`check_skill_contracts.py` 0 命中
- [x] 5.2 admit / tidy / discard 接线 ledger；验证：三处标准引用 ledger，删除重复登记 / 定级逻辑
- [x] 5.3 测试：待登记清单 → 登记 / 定级 / 关闭；checker 交叉断言；验证：pytest 6/6（评分 / 保底 / 查重）+ checker P0+暂缓
- [x] 5.4 文档：`docs/architecture/lines/governance.md`；验证：F/D、优先级、owner、生命周期表
- [x] 5.5 同步 `.dsh/skills` 副本；验证：`check_skill_copy_sync.py` rc=0

## 6. docs + 规范分发（P6）

- [x] 6.1 补齐 `docs/architecture/lines/*`（knowledge / distribution）+ `docs/architecture/contracts/*` 全量；验证：链接 / 类型 / 受众齐全
- [x] 6.2 新建 `docs/technical/report-renderer.md` + `docs/technical/shared-engine.md` + `docs/technical/norm-ownership.md`；验证：与契约互链
- [x] 6.3 新建 `docs/user-guide/project-owner.md` / `operator.md` / `maintainer.md` + `docs/reference/mode-matrix.md` / `report-schemas.md` + `getting-started/*` 更新；验证：6 类文档各有入口
- [x] 6.4 删除 1.x docs（business / application / data / skill-system / governance-loop / audit-family / entry-matrix / manual 等），旧引用改指；验证：`check_docs.py` 旧 taxonomy 零残留
- [x] 6.5 规范拆分：`AGENTS-test` / `AGENTS-docs` 拆 core/business；`AGENTS-writing` 语言 core / 文风 business；新增 `norms/business/*`；验证：`check_norms.py` rc=0
- [x] 6.6 CLI business norms：`cli/templates/norms/business/*` + init/update 复制 + 哈希存 `norms/business/.andops-norms.json` + 未改 refresh / 已改 blocked + `--force-norms`；验证：CLI build + 114 tests pass
- [x] 6.7 新增 `check_docs.py`：地图 / 类型 / 受众 / 链接 / 1.x 术语残留；验证：pytest 4/4，对 docs rc=0
- [x] 6.8 同步 `.dsh/skills` 副本；验证：`check_skill_copy_sync.py` rc=0

## 7. 集成校验

- [x] 7.1 全量 `python -m pytest skills/_shared/tests -q` rc=0；验证：390 passed
- [x] 7.2 `check_norms.py` + `check_skill_contracts.py` + `check_skill_copy_sync.py` + `check_docs.py` 全 rc=0；验证：逐条命令输出
- [x] 7.3 `openspec validate define-andops-2x --strict` rc=0；验证：Change is valid
- [x] 7.4 文档地图 6 类 / 受众 / 权威齐全，1.x 术语残留零；验证：`check_docs.py` 输出 OK
- [x] 7.5 一轮 qualify 双跑（旧判定 + 评估器）与 admit 门禁演练；验证：engine allowed=false → assessor block（一致）

## Workflow follow-up

- 按 `and-feature-qualify` 收口，`and-feature-admit` 准入归档。
- P7 release（`and-version-release`）另行立项，不在本 change。
