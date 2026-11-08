# change↔代码一致性核对报告 define-deploy-domain-coordinates

- 时间：2026-10-18
- 应用：andops
- 分支：feature/define-deploy-domain-coordinates（提交 be588ea）
- 档位（profile）：delivery
- 标准版本：1.7
- 核对对象（本步重取，口径同 `worktree_branch_changes.py`）：
  - `define-deploy-domain-coordinates`（23/23）
  - `recast-and-machine-into-ai-native-capability`（32/32）

## 结论

**可复核 CRITICAL 数：0**

无带 `<file>:<lines>` 证据的 CRITICAL；2 条 WARNING、2 条 SUGGESTION 均记账，不阻断闭环。核对为只读，未修改代码或 change 产物。

## 总览

| change | Completeness | Correctness | Coherence |
|--------|--------------|-------------|-----------|
| define-deploy-domain-coordinates | 23/23 tasks；1 MODIFIED req / 6 scenarios | 需求已实现，6 场景有测试证据 | 遵循 design 的 D1–D5 与判据 A |
| recast-and-machine-into-ai-native-capability | 32/32 tasks；3 MODIFIED + 3 ADDED req | 行为实现于 `and-machine-manage` | 遵循 design；delta 的 capability 名滞后 |

## define-deploy-domain-coordinates

### 需求实现映射

| 需求 | 证据 | 判定 |
|------|------|------|
| 外部入口基域名的泛解析供给（MODIFIED） | `skills/and-machine-manage/scripts/lib/addressing.lib.sh:98-129`（`addressing_config_in_place` / `addressing_ready_advisory` / `addressing_ready`）；`skills/and-machine-manage/scripts/checks/check.sh`（advisory 独立输出） | 已实现：判据为配置内容一致；解析与运行态仅 advisory |
| 场景：泛解析覆盖全部环境名 | `addressing.lib.sh:41`（`address=/<基域名>/<HOST>`）；`addressing.test.sh`（含泛解析行、探针名） | 已覆盖 |
| 场景：基域名缺声明即报告 | `addressing.test.sh` 第 (1) 组 10 例 | 已覆盖 |
| 场景：供给幂等 | `addressing.test.sh` 第 (3) 组 11 例 | 已覆盖 |
| 场景：供给只写机器域 | `skills/and-machine-manage/references/machine-standards.md` §三 / §4.10；`check.sh` 归属检查 | 已覆盖（正文 + 守卫） |
| 场景：解析结果属基础设施 | `addressing.lib.sh:108-118`；`addressing.test.sh`「配置对 + 解析失败 → PASS」 | 已覆盖 |
| 场景：验收以配置内容为准 | `norms/AGENTS-deploy.md:116`；`addressing.test.sh` 第 (2) 组 | 已覆盖 |

### 归属与读面契约

- 机器作用域键归属：`norms/AGENTS-deploy.md:175`、`:192`；`skills/and-env-ready/scripts/checks/check.sh:144-154`（`BASE_DOMAIN` 缺失判红、`deploy/envs/` 混入判红）。
- 读面三键：`norms/AGENTS-deploy.md:88-96`；`skills/and-env-ready/scripts/checks/check.sh:338-352`（`overall` / `reason` / `host`，缺 `overall` → SKIP）。
- 判据实现：`addressing.lib.sh:119-129`；测试 31 例全绿；读面测试 9 例全绿。

### 设计遵循

- D1 五层 / D2 写权域 / D4 参数来源 / D5 保障边界落 `norms/AGENTS-deploy.md` §一 / §二 / §九；D3 观测面落 `skills/and-env-ready/references/readiness-standards.md`。与 `design.md` 的落点决策一致。
- D5 取判据 A：`addressing_ready` 不再以解析成功为条件，与 design「解析降为 advisory」一致。

## recast-and-machine-into-ai-native-capability

### 需求实现映射

| 需求 | 证据 | 判定 |
|------|------|------|
| 机器域 skill 采用声明（MODIFIED） | `skills/and-machine-manage/SKILL.md`（能力单元 + 观测 + 执行 + 地板） | 已实现（skill 已改名） |
| 机器域只读分析层（MODIFIED） | `skills/and-machine-manage/scripts/observe/observe.sh`；`observe-readonly.test.sh` | 已实现 |
| 机器自建中间物与构建缓存回收（MODIFIED） | `skills/and-machine-manage/scripts/act/act.sh`；`owner-coverage.test.sh` | 已实现 |
| 机器域不变量地板（ADDED） | `skills/and-machine-manage/scripts/lib/floor.lib.sh`；`floor.test.sh` / `invariants.test.sh` | 已实现 |
| 能力单元与偏序规划（ADDED） | `skills/and-machine-manage/scripts/provision/provision.sh`；`provision-dag.test.sh` | 已实现（间接证据；本次未重跑真机） |
| 系统日志容量策略自管理（ADDED） | `machine-standards.md` §4.x；`provision.sh` | 已实现（正文 + 脚本；本次未重跑真机） |

### 设计遵循

- design 的核心决策（机制闭集 + 护栏、观测以写地点为锚、能力单元偏序）与实现一致；本次仅改其 `design.md:112` 的术语（机器层 → 机器声明面），未改行为。

## CRITICAL

无。

## WARNING

1. **`recast` change 的 delta 指向已不存在的 capability 名 `and-machine`**
   - 位置：`openspec/changes/recast-and-machine-into-ai-native-capability/specs/and-machine/spec.md:5`、`:7`（以及 `tasks.md` 中多处 `skills/and-machine/**` 路径）。
   - 证据：`openspec/specs/and-machine/` 不存在，现存为 `openspec/specs/and-machine-manage/`；`skills/and-machine/` 不存在，现存为 `skills/and-machine-manage/`。该改名由已归档的 `align-skill-naming` 完成。
   - 影响：该 change 若原样归档，会新建一个重复的 `and-machine` capability，与 `and-machine-manage` 并存。
   - 建议：归档前把 delta 的目录与名称对齐到 `and-machine-manage`（tasks 中的旧路径可一并标注「已改名」）；[禁止] 原样归档。
   - 归属：历史遗留，非本次改动引入；本次只记录，不修改（核对只读）。

2. **`recast` tasks 的验证路径与当前树不一致（同源）**
   - 位置：`openspec/changes/recast-and-machine-into-ai-native-capability/tasks.md:...`（`skills/and-machine/**`、`.opencode/skills/and-machine/**`）。
   - 证据：同 WARNING 1；当前树无 `skills/and-machine/`。
   - 建议：与 WARNING 1 一并处理，避免归档后留下无法复核的历史验证项。

## SUGGESTION

1. **下游承接清单落点偏离本仓文档约定**
   - 位置：`openspec/changes/define-deploy-domain-coordinates/design.md:166-172`。
   - 依据：`norms/AGENTS-docs.md:104-105` 要求下游契约义务落 `dev-notes/requirements/<feature>/README.md` 的「下游承接项」，并明确「承接项是记录不是 change」。
   - 建议：迁到 `dev-notes/requirements/define-deploy-domain-coordinates/README.md`，`design.md` 留一行指针；名单标注「当前已知消费方，非契约依赖；契约按键判定，新增消费方无需登记」。
   - 影响：低；不改代码，不阻断合并。

2. **`BREAKING` 措辞与软迁移语义不完全一致**
   - 位置：`openspec/changes/define-deploy-domain-coordinates/proposal.md:20`。
   - 依据：缺 `overall` 的旧入口被消费方记 SKIP，不是硬失败；`norms/AGENTS-deploy.md:96` 已明确「缺 `overall` 视为未产出读面，禁止判红」。
   - 建议：改为「契约新增必需键；旧入口未产出时降级 SKIP」，避免下游误读为必须同步升级才能发布。
   - 影响：低；纯措辞。

## 未验证项

- `recast` 的真机行为（供给 DAG、日志容量、回收属性）本次未重跑：本项目 `env: skip`，且本次未改该 change 的行为代码。上表以其既有测试脚本与 skill 正文为证据，属间接证据。
- 无「无位置证据」的 finding。

**最后更新**：2026-10-18 ｜ **版本**：1.0
