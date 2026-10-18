# Proposal

## Why

`and update` 只能更新当前工作目录，`D:\code` 下已接入 AndOps 的多个项目已出现内容漂移（`myagent`/`mynewapi` 落后、`opencode-plan-mate`/`ops-tools` 旧命名），却没有一个受控入口批量更新；用户级目录扫描既无法表达“已安装”边界，也容易误伤未接入项目。需要把“安装”变成可登记的用户级事实，并让 `and update --all` 只遍历显式登记项。

## What Changes

- 新增用户级安装登记表 `~/.andops/installs.json`（`ANDOPS_HOME` 可覆盖）：`and init` 成功后登记，`and update` 维护单项目并自动登记存量已装项目；记录路径、源仓库、时间戳与 CLI 版本，不复制项目 manifest 的部署面。
- `and update --all`：先对全部登记项出计划，再一次性确认、逐个执行；单项失败隔离；报告 missing / not-installed / blocked / failed；支持 `--strict`、`--json`、`--dry-run`。
- `--all` 默认包含登记表中的 worktree（登记表是显式清单）；`--skip-worktrees` 可跳过。
- 新增 `and list`（只读查看登记与安装状态）与 `and forget <path>`（只移除索引，不删项目文件、不是排除项）。
- 新增 `--no-register`：本次不写登记表（不新增、不更新时间戳），仍可读登记表解析源；用于“手动维护、不进批量清单”。
- 更新源解析：`--repo` > `ANDOPS_REPO` > 登记项 `repoRoot` > 报错；`--all --repo` 为一次性覆盖，不回写登记项。
- AGENTS.md 更新改为归属判定：模板加 `andops:pointer` 标记，manifest 记录 `agentsMdSha256`；update 分 create / refresh / blocked，用户改过或外部 AGENTS.md 默认不覆盖，`--force-agents` 放行；`and init` 遇已有 AGENTS.md 仍严格中断。
- 更新前默认拒绝在源仓库 `skills/` 有未提交改动时 apply（`--allow-dirty-source` 放行）；目标项目脏只警告，不 commit、不 push。
- **BREAKING**：`and update` 不再只凭 cwd 就更新，必须先“已安装”；未安装报错要求 `and init`。`and update all` 不作为正式写法（提示改用 `--all`）；不提供 `--workspace` 目录扫描。

## Capabilities

### New Capabilities

无（在既有 `andops-cli` 能力内扩展安装登记与批量更新行为）。

### Modified Capabilities

- `andops-cli`: 从“单项目、仅 cwd 的 init/update”扩展为“用户级安装登记 + 单项目 update + `--all` 批量更新 + list/forget + AGENTS 归属判定”；新增 `--no-register` / `--strict` / `--json` / `--dry-run` / `--force-agents` / `--allow-dirty-source` 语义。

## Impact

- `cli/src/index.ts`：命令与参数解析、`--all` 分发、`list`/`forget`、退出码与 JSON 输出。
- 新增 `cli/src/installs.ts`（登记表读写、锁、原子写）；`cli/src/opencode.ts` 拆 plan/apply、AGENTS 归属判定与 manifest 哈希；`cli/src/registry.ts` 保持现状（仅单一权威注释，不维护独立清单）。
- `cli/templates/AGENTS.md.template` 加标记；`cli/package.json` 加 test 脚本；`cli/README.md` 更新用法与迁移说明。
- `openspec/specs/andops-cli/spec.md` 归档时合入 delta；项目侧 `.opencode/` 与用户 `~/.andops/` 为运行期产物。
- 非目标：不做目录扫描/自动采纳；不引入 disabled 排除态；不改 `and init` 首次安装语义（仅加登记）；不碰 git commit/push、`openspec-*`/`opsx-*`。
