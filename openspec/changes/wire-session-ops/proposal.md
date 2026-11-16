# Proposal

## Why

DSH 宿主下，收口三件套对「会话」只有一个动作：交接给人点宿主 UI。

- `and-feature-admit` 产出待归档清单 → 等人归档 → 才能删本地工作树；人不动就记 `blocked-human`，工作树与分支一直残留（D-07）。
- `and-env-tidy` 每轮盘点出闲置会话清单，但自己只读、无人消费；会话净增（登记 D-07 时 46 条在册）。
- `and-feature-discard` 对 DSH 会话记 `N/A（dsh 不支持 会话删除）`，引导人工。

根因是宿主能力缺失被写死进了契约：`inventory-contract` 的 `session_archive=host-ui`、`sessions` 删除 `N/A`，`lifecycle-object-contract` 的 `archive-session` executor 固定为「host UI（人执行）」。现在 `@bytesifter/dsh-session-ops@0.1.0` 已提供模型可调用的 `list_sessions` / `archive_session` / `delete_session`，并在 desktop profile 安装启用；DSH 不再只有界面一条路。

本 change 把「宿主通道」接进生命周期契约：归档由 skill 直驱（可恢复），删除只保留在经授权的位置（不可逆），并保留工具不可用时的宿主 UI 回退。它同时关掉 D-07 的两个影响面——闲置清单有了消费者，工作树删除不再被归档态硬卡。

## What Changes

- **能力登记**：`inventory-contract.md` 的能力表把 dsh 的 `session_archive` 从 `host-ui` 改为「工具可用则 skill 可写，否则回退 host-ui」；`sessions` 删除从 `N/A` 改为「插件工具可用时经 `delete_session`」。能力以**当前会话实际可用工具**为准，插件缺失（如 headless profile）仍走回退。
- **A/B/C 契约**：`lifecycle-object-contract.md` 的 session 行 `close_disposition` 改为「archive；delete 仅经授权」；`archive-session` 的 `executor` 改为 `and-feature-admit / and-env-tidy`（经工具）+ 人（回退）；新增 `delete-session` 动作（phase `discard`，executor `and-feature-discard`，requires `archive-session`，不可逆）；§六.4 不变量从「host 对象只能 archive / handoff」改为「host 对象只能经宿主通道 archive / delete，[禁止] 直接删宿主文件」。
- **admit**：合并后先 `archive_session`（带 `wait_cleanup_ms`）→ 复核 `archivedSessionIds` → 再删本地工作树；归档返回的 cleanup 四态入报告；工具拒绝（会话仍有运行中工作）或不可用时才记 blocked，原因区分「宿主拒绝」与「通道不可用」。
- **tidy**：闲置会话由 `archive_session` 批量归档（可恢复，不做删除）；当前会话与活跃会话照旧保护；报告把「待归档清单」改为「已归档 / 保留（宿主拒绝）/ 通道不可用」。
- **discard**：甲档逐对象授权后，对已归档会话执行 `delete_session`（先 `dry_run` 预览计划，再显式 `dry_run:false`）；未归档会话先归档再删；删除只清宿主记录，不删工作树与分支（结果标记 `present:true` 时如实记录）。
- **安全地板**：`safety-redlines.md` 明确「经宿主工具删除会话」是合法通道，直删 `~/.dsh/sessions` 仍 [禁止]；会话删除仍属不可逆动作，失败即停。
- **报告与文档投影**：`governance-report.md` 的会话结果取值、`integration-report` 的 C 表状态、`docs/architecture/contracts/reclaim.md` 的文档投影随契约同步；`skills/_shared/tests/` 补验收断言；`skills/` → `.dsh/skills` 镜像按 `local_copy_sync.py` 同步。
- **非目标**：不改插件实现；不把插件变成硬依赖；不让 tidy 自动删除会话；不改 opencode 路径；不发明「归档满 N 天自动删除」策略（插件无归档时间戳，策略归调用方）。

## Capabilities

### New Capabilities

无。本次只改 skills 侧契约与执行标准，行为权威在 `skills/_shared/references/`，按 `AGENTS.md` §六.9 不建 spec（`.openspec.yaml` 置 `skip_specs: true`）。

### Modified Capabilities

无。

## Impact

- **契约**：`skills/_shared/references/inventory-contract.md`、`lifecycle-object-contract.md`、`reclaim-contract.md`、`safety-redlines.md`。
- **skill 标准**：`skills/and-feature-admit/{SKILL.md,references/integration-standards.md}`、`skills/and-env-tidy/{SKILL.md,references/governance-standards.md}`、`skills/and-feature-discard/references/discard-standards.md`。
- **模板与文档**：`skills/_shared/templates/governance-report.md`、`docs/architecture/contracts/reclaim.md`。
- **测试与镜像**：`skills/_shared/tests/`（A/B 表闭包与契约文本断言）、`.dsh/skills` 副本。
- **依赖**：运行时依赖 `@bytesifter/dsh-session-ops` 的 `list_sessions` / `archive_session` / `delete_session` 工具；不可用时全部回退宿主 UI，不阻断收口与治理。
- **风险**：工具与社区同名插件语义不同（本包 `archive_session` 指宿主归档集合），技能以工具描述与返回结构为准；删除不可逆，靠「已归档前置 + dry-run + 逐对象授权」三道闸兜住。
