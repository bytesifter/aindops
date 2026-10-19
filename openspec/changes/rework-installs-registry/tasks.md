# Tasks

## 1. 登记表 schema v2 与 v1 兼容（`cli/src/installs.ts`）

- [x] 1.1 定义 v2 形状并改造序列化：顶层 `source.repoRoot`（无有效源时为 `null`），登记项只含 `path` / `registeredAt` / `lastUpdatedAt` / `cliVersion`；验证：`cd cli && npm run build` 通过，且 `serializeRegistry` 产物中不含逐条 `repoRoot`
- [x] 1.2 `loadRegistry` 接受 `version` 为 1 与 2：v1 归一化为 v2，`source` 取数组顺序中第一条通过源可信度校验的 `repoRoot`（无则 `null`）；仍不受支持的版本沿用现有"报错并停止、不覆写"行为；验证：`cli/test/installs.test.mjs` 新增用例——多值取首条有效、全部无效落 `null`、未知版本报错
- [x] 1.3 全部写路径（`upsert` / `touch`）一律落 v2；验证：单测断言写回文件 `version === 2` 且登记项无 `repoRoot`
- [x] 1.4 批量移除复用现有 `remove()`（已是单次 `mutate` + 一次原子写），补齐验证；验证：单测——一次调用移除多项且只产生一次写、未匹配路径不报错、并发下不丢其他项

## 2. 可达性判定（`cli/src/paths.ts`）

- [x] 2.1 新增卷根可达性判定：给定不存在的路径，返回 `missing` 或 `unreachable`（取 `path.parse(p).root` 判存在性；UNC 根同样适用）；验证：单测——不存在的盘符根 → `unreachable`；存在的卷下不存在的目录 → `missing`

## 3. `and update --all` 清理、状态与只读源解析（`cli/src/commands.ts`）

- [x] 3.1 计划阶段产出清理集合（`missing` + `not-installed`，排除 `unreachable` / `skipped` / `blocked`），并在计划文案与确认提示中报告"将清理 K 项"及路径；验证：集成测试（spawn `cli/bin/and.js`）断言计划输出含将清理项
- [x] 3.2 确认后先执行单次批量清理、再执行逐项 apply 与 touch；`--no-register` 抑制清理、`--dry-run` 零写入；验证：集成测试三例（清理生效 / `--no-register` 表不变 / `--dry-run` 表不变）
- [x] 3.3 状态词表与汇总：新增 `pruned` 与 `unreachable`，每项按终态计一次，`missing` / `not-installed` 仅在未清理时出现；验证：集成测试断言 `summary` 各键计数
- [x] 3.4 `--strict` 口径：blocked / partial / unreachable / failed 退出 1，`pruned` 退出 0；验证：集成测试两例
- [x] 3.5 清理写入失败时不开始任何 apply 并以 1 退出；验证：集成测试——以 `ANDOPS_HOME` 指向不可创建的路径（父级为普通文件）构造写入失败，断言无任何项目被写入
- [x] 3.6 JSON 输出含本轮清理路径与 `pruned` 计数；验证：集成测试解析 stdout 单一 JSON 文档并断言字段
- [x] 3.7 源解析读取侧改为 `--repo` > `ANDOPS_REPO` > 全局 `source.repoRoot`；`--all --repo` 与 `ANDOPS_REPO` 均为一次性覆盖不回写；全局源无效且未覆盖时整批报错退出 1；验证：集成测试覆盖上述分支
- [x] 3.8 更新 `usage()` 帮助文本以反映全局源与清理语义；验证：`and --help` 输出中不再出现"登记项 repoRoot"表述，且包含清理说明
- [x] 3.9 更新 `cli/README.md` 的登记表与批量更新章节（v2 形状、自动迁移、清理范围与保留项、`--strict` 口径）；验证：按文档示例在临时目录逐条执行 `init → list → update --all --dry-run → update --all` 均可复现

## 4. 全局源写入：种子 / 重钉 / 门禁（`cli/src/installs.ts` · `cli/src/commands.ts`）

- [x] 4.1 为登记表写入增加显式源模式（`none` / `seed` / `pin`）：`seed` 仅在 `source.repoRoot` 为空时写入、`pin` 无条件覆盖、`none` 不碰；验证：单测四态（空源 seed 写入 / 非空 seed 不变 / pin 覆盖 / none 不变）
- [x] 4.2 `and init` 在空源时种下（`--repo` 与 `ANDOPS_REPO` 均可），非空时保留原源并在本次源不同时警告；`--no-register` 不写；验证：集成测试三例
- [x] 4.3 单项目 `and update --repo` 重钉全局源；`ANDOPS_REPO`、`--no-register`、`--dry-run` 不重钉；验证：集成测试四分支
- [x] 4.4 全局源写入门禁：源为 linked worktree 时拒绝写入并警告；`and init` 在需要 seed 且源为 worktree 时报错退出 1（不部署、不登记）；`--no-register` 下允许该源安装；验证：集成测试三例（fixture 用 `.git` 文件 + `commondir`）
- [x] 4.5 v1 迁移选源排除 linked worktree；验证：单测——首条 `repoRoot` 为 worktree、次条为主 checkout 时取次条
- [x] 4.6 `cli/README.md` 补源写入规则（种子 / 重钉 / 门禁）与多项目接入、日常更新、换源流程；验证：文档中的命令序列在临时目录逐条可复现

## 5. `and list` 报告形状（`cli/src/commands.ts`）

- [x] 5.1 `and list` 报告登记表结构版本与全局 `source.repoRoot`，逐项状态含 `unreachable`，源有效性改为校验全局源，遇 v1 按 v1 语义展示且不迁移；验证：集成测试——v1 fixture 下不写文件且输出含各项 `repoRoot`；v2 下输出含全局源与结构版本

## 6. 端到端验收

- [x] 6.1 临时目录 smoke：`ANDOPS_HOME` 指向临时目录，跑通 `init → update → list → update --all --dry-run → update --all` 全链路并核对退出码；验证：命令输出与预期状态一一对应
- [ ] 6.2 本机真实迁移核对（只读 + 一次显式确认）：`and list` 确认 v1 只读展示 → `and update --all --dry-run` 确认计划报出失效项 → `and update --all` 后确认登记表为 v2、失效项被清理、汇总为 `pruned`；验证：`~/.andops/installs.json` 内容与 `and list` 输出一致

## Workflow follow-up

- 实现经 `/opsx-apply` 推进；本阶段只产出规划产物，不修改 `cli/`。
- 全部任务完成后按项目评审要求归档该 change，并复核归档后的 `openspec/specs/andops-cli/spec.md` 与主 spec 一致。
