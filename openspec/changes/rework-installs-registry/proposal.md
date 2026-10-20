# Proposal

## Why

用户级安装登记表（`~/.andops/installs.json`）目前把"源仓库根"逐条冗余存储，且对失效登记项只报告、不收拾——`and update --all` 作为日常批量入口跑了一遍，表却只会越攒越脏。实测本机 5 条登记里已有 1 条死账（指向一个已被回收的 worktree，且它把源指向了自己），根源是：登记表把"目录"当成长期资产，而 ai 会话的 feature worktree 恰恰是一次性目录，`and update` 的自动登记会不断把副本升格成条目。

## What Changes

- **BREAKING** `installs.json` schema v1 → v2：源仓库根从逐条字段提升为顶层唯一的 `source.repoRoot`，登记项不再存 `repoRoot`；读取兼容 v1，写入一律落 v2；v1 迁移时全局源取"第一条通过有效性校验的 `repoRoot`"，其余冲突值丢弃。
- `and update --all` 变成**登记表不变式修复入口**（不变式：每个登记项都 `pathExists` 且 `isInstalledProject`）：
  - `missing`（路径不存在且所在卷可达）→ 清除登记项
  - `not-installed`（路径存在但无部署面）→ 清除登记项
  - `unreachable`（**新增状态**：路径不存在且卷根不存在，如 `D:` 未挂载）→ 保留，不清理
  - `blocked`（源无效）/ `skipped`（`--skip-worktrees`）→ 保留，不清理
- 清理项以终态 `pruned` 报告并进入汇总计数；汇总按键终态各计一次（`--no-register` 抑制清理时仍显示 `missing` / `not-installed`）。
- 源解析改为 `--repo` > `ANDOPS_REPO` > 全局 `source`；单项目显式 `--repo` 更新成功后**重钉全局 source**（影响全部登记项，替代原"重钉本条 `repoRoot`"）。
- 新增全局源写入规则：`and init` 与 `and update` 的自动登记在**源为空时种下**（`--repo` 或 `ANDOPS_REPO` 均可），非空时不覆盖且本次源不一致时警告；只有显式 `and update --repo` 重钉。写入前拒绝把 linked worktree 作为全局源（`and init` 需要种子时直接报错），`--no-register` / `--dry-run` 不写。
- 清理遵守既有写入门禁：并入批量计划文案与那一次确认；`--no-register` 抑制清理；`--dry-run` 零写入（只报告将清理项）。
- `--strict` 失败集改为 blocked / partial / unreachable / failed；`pruned` 不算失败。
- `and list` 报告全局源与登记表结构版本；遇 v1 按 v1 语义展示且**不迁移**（维持只读零写入）。

## Capabilities

### New Capabilities

无（在既有 `andops-cli` 能力内改造登记表与批量更新行为）。

### Modified Capabilities

- `andops-cli`: 用户级安装登记表（schema v2 与 v1→v2 迁移）、全局源种子与写入门禁、源解析优先级与重钉对象、`and update --all` 的清理语义与状态集、批量计划与 JSON 输出、`--strict` 失败口径、`and list` 报告形状。

## Impact

- `cli/src/installs.ts`：schema v2 读写、v1 兼容与迁移、源写入模式（none / seed / pin）、批量移除复用。
- `cli/src/commands.ts`：`--all` 的判定顺序与清理点、`unreachable` 判定、源写入（种子/重钉/门禁）、汇总与 JSON 输出、`--strict` 口径。
- `cli/src/args.ts`：无新增 flag（清理为 `--all` 内建行为）。
- `cli/src/index.ts` / `usage()`：帮助文本随语义更新。
- `cli/test/installs.test.mjs`、`cli/test/cli.test.mjs`：迁移、清理、`unreachable`、`--strict` 的新用例。
- 运行期产物：本机 `~/.andops/installs.json` 在首次写入时升到 v2。
- 非目标：不做目录扫描；不引入目标种类/排除态字段；不改 `and init` 首次安装语义；不碰 git commit/push；不改 skill 分发与 repo 可信度校验。
