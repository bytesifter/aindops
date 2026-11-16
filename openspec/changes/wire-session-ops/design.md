# Design

## Context

见 [proposal.md](proposal.md) 的 Why。约束来自四处：

- **宿主能力是运行时事实**：`@bytesifter/dsh-session-ops@0.1.0` 只装在 desktop profile；headless profile 与未装插件的目标项目没有这三个工具。技能是随包分发的文本，不能假设工具一定存在。
- **对象的语义已在 A/B/C 契约里**：`session` 是 `ephemeral / host` 对象，`archive-session` 是 admit 动作，终态用 `archived` / `blocked-host`。本 change 只补「经宿主工具执行」的通道，不重造对象模型。
- **现有体检脚本**：`check_lifecycle_object_list.py` 解析 A/B 表（B 表要求 9 列、动作 id 闭包），`check_contracts.py` 校验契约文件结构，`check_skill_copy_sync.py` 校验 `skills/` → `.dsh/skills` 镜像。改契约必须让这些保持绿。
- **报告契约是独立权威**：`governance-report.md` / `integration-report.md` 的取值枚举不能与 C 状态闭集冲突。

## Goals / Non-Goals

**Goals:**

- DSH 会话的归档在 admit 与 tidy 中**由 skill 直驱**，删除只在 discard **经授权**执行。
- 工具不可用时行为可预测：回退宿主 UI，记明确原因，收口链不中断。
- 归档触发的 checkout 清理（四态）与后续工作树删除的顺序、竞态有明文处理。
- 报告取值、C 表状态、文档投影与契约同步，且守卫脚本保持绿。

**Non-Goals:**

- 不改 `session-ops` 插件、不把它变成 andops 的硬依赖或项目声明面要求。
- 不在 tidy 中自动删除会话（决策 A）；不定义「归档满 N 天删除」策略。
- 不改 opencode 路径（`opencode session delete` 照旧）。
- 不解决 F-51 的通用 blocked 行流转（另立 `close-blocked-row-loop`）；本 change 只消除「因归档无通道而 blocked」这一主要成因。

## Decisions

### D1 能力探测以「当前会话可用工具」为准，回退保留

技能执行前看当前会话工具集：存在 `archive_session` / `delete_session`（且描述语义为宿主归档集合）→ 直驱；否则走既有 host-ui 交接口径。**不引入** `andops.yaml` 声明键，也不要求 `and-env-ready` 检查插件——插件是宿主 profile 的装配事实，不是项目属性。

- 备选：把插件写进项目声明面（`andops.yaml` 要求 plugins）。否决：项目声明面管的是项目部署域，插件装配归宿主 profile；且目标项目未必用 DSH。
- 备选：技能硬编码调用工具名、缺工具即报错。否决：headless 与未装插件环境会整链失败。

判据写进 `inventory-contract.md` 能力表：dsh 行的 `sessions` / `session_archive` 记「工具可用则 skill 可写；否则 host-ui / N/A」，并保留「能力缺失 → 回退 + 原因」的既有记法。

### D2 归档 owner 扩到 tidy，动作仍是 `archive-session`

- admit：合并后归档**本轮 feature 会话**，然后删本地工作树（原前置不变，只是执行者从人变成 skill）。
- tidy：闲置会话**批量归档**（可恢复），不再只产出无人消费的清单；活跃会话与当前会话照旧保护。
- B 表 `archive-session` 的 `executor` 从 `host UI（人执行，admit 复核）` 改为 `and-feature-admit / and-env-tidy（经工具）/ 人（回退）`；phase owner 不变（admit 与 tidy 各自阶段）。
- 备选：保持 owner=admit only，tidy 继续只读。否决：D-07 的「每轮清单无人消费」不会被解决。

tidy 的动作集从 `audit` 扩为 `audit / archive-session`；它的 `report` 义务不变，仍然只读代码对象、不合并、不归档 change。

### D3 删除只在 discard，且必须「先归档、再预览、后执行」

- B 表新增 `delete-session`：`phase=discard`、`consumes=session`、`produces=deleted`、`executor=and-feature-discard`、`requires=archive-session`、`requirement=required`、`skip_policy=未归档 → blocked（先归档）`、`failure=失败即停`。
- 执行序列：逐对象授权 → 确认会话在归档集合 → `delete_session(dry_run:true)` 展示计划 → `delete_session(dry_run:false)` → 复核会话目录/归档登记/置顶登记消失。
- 备选：tidy 对「已归档且仍闲置超阈值」自动删除。否决（决策 A）：会话日志是工作过程唯一考古证据，删除不可逆；插件无归档时间戳，无法定义安全保留期。

### D4 取消「host 对象只能 archive / handoff」的绝对句

§六.4 改为「host 对象只能经宿主工具通道 archive / delete；[禁止] 直接删宿主文件」。区分点：**工具是宿主提供的受控入口**（校验 id、前置、路径、登记），直删 `~/.dsh/sessions` 是绕过状态账。`safety-redlines.md` 同步点名该边界。

### D5 归档与工作树删除的顺序、竞态

```
merge ──> archive_session(wait_cleanup_ms) ──> 复核 archivedSessionIds
                        │                              │
                        ├─ cleanup=scheduled/retained/failed（如实入报告）
                        v
              git worktree remove（幂等；目录已被清理 → 记 not_applicable/missing）
                        v
              git branch -d（worktree 消失后）
```

- `cleanup=retained` 表示宿主保留了检出（未跟踪文件 / 锁 / 子模块 / 其他会话引用），admit 继续按 `safety-redlines.md` §三 判据删；删不掉记原因，交 discard。
- 归档成功但工作树删除失败 → 工作树残留，不把会话「恢复」；报告分开记两个终态。
- 归档拒绝（会话仍有运行中回合 / 子代理 / 后台任务）→ `blocked-host`（宿主拒绝），不回退、不强停；等其结束后下轮再归档。

### D6 报告与 C 表取值

- C 表状态用既有闭集：归档成功 `archived`；删除成功 `deleted`；宿主拒绝 `blocked` + `blocked-host`；无通道 `blocked` + `blocked-host`（原因写「通道不可用」以区分）。不新增状态值。
- `governance-report.md` 会话结果列取值改为：`已归档（cleanup=…）` / `保留（活跃）` / `保留（宿主拒绝）` / `通道不可用` / `已删除（discard）`，移除两句 `N/A（dsh 不支持 会话删除）`。
- `integration-report` 的 C 表只渲染 `archived` / `deleted` / `blocked`，不新造列。

### D7 测试策略：契约文本断言 + 既有守卫

- 新增 `skills/_shared/tests/test_session_ops_wiring.py`：断言能力表含工具通道与回退、A/B 表含 `delete-session`、admit/tidy/discard 标准含工具直驱与回退、报告模板不再出现「dsh 不支持 会话删除」。
- 既有守卫回归：`check_contracts.py`、`check_lifecycle_object_list.py`、`test_check_lifecycle_object_list.py`、`check_skill_copy_sync.py`。
- 不做插件侧测试（插件仓自测）；技能侧不依赖真实工具，只断言文本契约。

## Risks / Trade-offs

- [同名工具语义冲突：社区插件也用 `archive_session`，语义是「上下文存档」] → 技能以工具描述与返回结构为准；语义不符视为不可用并回退，报告记「通道不可用（工具语义不符）」。
- [归档触发异步 checkout 清理，与 admit 的 worktree remove 竞态] → 用 `wait_cleanup_ms` 有界等待；删除幂等，目录已被清理记 `not_applicable`；不把 cleanup 结果当作「工作树已删」的证据。
- [归档后会话从活跃清单消失，tidy/audit 可能把其 worktree 判「无会话」] → 只归档已闲置会话；admit 归档后立即删工作树，窗口短；`and-worktree-audit` 只读不受影响。
- [headless 或未装插件环境行为退化] → 明确回退路径与记法，收口链不中断；验收测试覆盖「工具缺失」文本分支。
- [删除误伤] → 已归档前置 + dry-run 计划 + 逐对象授权 + 删后复核四道闸；失败即停。

## Migration Plan

无数据迁移。发布 = 技能文本与测试随 master 分发；`skills/` → `.dsh/skills` 镜像同步。回滚 = revert 该提交；卸载插件即恢复「只有界面」的旧行为，契约回退分支仍成立。

文档影响分析（2026-11-16，`norms/AGENTS-docs.md` §三）：本次仅 `docs/architecture/contracts/reclaim.md`（架构契约投影）随 A/B 表同步更新；无 API / 用户可见功能 / 配置项 / 立项材料 / 安装部署 / `docs/technical` / `docs/concepts` 命中，其余文档映射不受影响。对下游项目无破坏性承接义务——插件缺失时行为回退到既有 host-ui 路径，目标项目的声明面与部署面无需改动。

## Open Questions

无。
