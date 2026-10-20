# Spec Delta

## ADDED Requirements

### Requirement: 登记表不变式自愈

`and update --all` SHALL 在写入前完成全部计划并请求一次计划级确认；确认后 SHALL 以**单次**登记表写操作批量清除失效登记项（`missing` / `not-installed`），再执行存活项的 apply。清理 SHALL 遵守写操作门禁：计划 SHALL 报告将清理的项数与路径；`--no-register` SHALL 抑制清理；`--dry-run` SHALL 只报告、零写入；清理写失败 SHALL 报告并以 1 退出，且 SHALL NOT 开始后续 apply。清理 SHALL NOT 改动任何项目文件（只改登记表）。

#### Scenario: 计划报告将清理项

- **WHEN** 登记表含 `missing` 或 `not-installed` 项，执行 `and update --all`
- **THEN** 计划 SHALL 列出这些项及其路径，并报告将清理的项数

#### Scenario: 确认后批量清除

- **WHEN** 用户确认批量计划，登记表含 2 个失效项（1 个 `missing`、1 个 `not-installed`）
- **THEN** CLI SHALL 以单次登记表写操作移除这两项，SHALL NOT 逐项写登记表

#### Scenario: --no-register 抑制清理

- **WHEN** 用户执行 `and update --all --no-register`，登记表含失效项
- **THEN** CLI SHALL 报告失效项但 SHALL NOT 从登记表移除它们

#### Scenario: --dry-run 零清理写入

- **WHEN** 用户执行 `and update --all --dry-run`，登记表含失效项
- **THEN** CLI SHALL 报告将清理项且 SHALL NOT 写登记表

#### Scenario: 清理失败不开始 apply

- **WHEN** 批量清理的登记表写入失败
- **THEN** CLI SHALL 报告错误并以 1 退出，SHALL NOT 开始任何项目的 apply

#### Scenario: 清理不动项目文件

- **WHEN** 一个失效登记项被清理，且其 `path` 下仍有文件（如空壳目录）
- **THEN** 该目录及其内容 SHALL 保持不变

### Requirement: 登记项可达性判定

CLI SHALL 在 `--all` 遍历时区分"路径不存在"的两种成因：路径不存在而所在卷根（如 `D:/`、UNC 根）存在 SHALL 判定为 `missing`；路径不存在且卷根亦不存在 SHALL 判定为 `unreachable`。`unreachable` SHALL NOT 被清理、SHALL NOT 阻止其余项处理。

#### Scenario: 卷可达时路径缺失

- **WHEN** 登记项路径不存在，但其所在卷根可访问
- **THEN** CLI SHALL 判定为 `missing`，并进入清理集合

#### Scenario: 卷不可达

- **WHEN** 登记项位于 `D:/`，而 `D:/` 当前不存在（如外接盘未挂载）
- **THEN** CLI SHALL 判定为 `unreachable`，SHALL NOT 清理该项，SHALL 继续处理其余项

#### Scenario: 卷不可达在 --strict 下失败

- **WHEN** 批量中出现 `unreachable` 项，执行 `and update --all --strict`
- **THEN** CLI SHALL 以 1 退出

### Requirement: 全局源种子

当登记表 `source.repoRoot` 为空时，`and init` 与 `and update` 的自动登记 SHALL 用本次解析出的源（`--repo` 或 `ANDOPS_REPO`）种下全局源；`source.repoRoot` 非空时 SHALL NOT 覆盖。`and init` 的本次源与已有源不一致时 SHALL 继续部署并登记，但 SHALL 警告该分歧及切换全局源的命令。`--no-register` 与 `--dry-run` SHALL NOT 写入源。

#### Scenario: init 空源时种下

- **WHEN** 登记表不存在或 `source.repoRoot` 为 null，用户在目标项目执行 `and init --repo <稳定 checkout>`
- **THEN** 部署与登记完成后，登记表 `source.repoRoot` SHALL 等于该源，登记项 SHALL NOT 含 `repoRoot`

#### Scenario: init 用环境变量种下

- **WHEN** `source.repoRoot` 为 null，用户设置 `ANDOPS_REPO=<稳定 checkout>` 后执行 `and init`（不传 `--repo`）
- **THEN** 登记表 `source.repoRoot` SHALL 等于 `ANDOPS_REPO`

#### Scenario: init 不覆盖已有源

- **WHEN** `source.repoRoot` 已为 S，用户执行 `and init --repo X`（X != S）
- **THEN** CLI SHALL 完成部署与登记，`source.repoRoot` SHALL 保持 S，并 SHALL 警告本次安装源与登记源不一致、提示用 `and update --repo X` 切换

#### Scenario: 自动登记时种下

- **WHEN** `source.repoRoot` 为 null，已安装未登记项目执行 `and update --repo <稳定 checkout>` 成功
- **THEN** CLI SHALL 新增登记项并种下全局源

#### Scenario: --no-register 不种源

- **WHEN** `source.repoRoot` 为 null，用户执行 `and init --no-register --repo <稳定 checkout>`
- **THEN** CLI SHALL 完成部署，但 SHALL NOT 新建登记项、SHALL NOT 写入全局源

#### Scenario: --dry-run 不种源

- **WHEN** `source.repoRoot` 为 null，用户执行 `and update --dry-run --repo <稳定 checkout>`
- **THEN** CLI SHALL 只出计划，SHALL NOT 写入全局源

### Requirement: 全局源写入门禁

写入 `source.repoRoot` 前，CLI SHALL 判定源目录是否为 linked worktree（`.git` 为文件且其 gitdir 下存在 `commondir`）：是则 SHALL NOT 写入并 SHALL 警告。`and init` 在需要写入源（种子）且源为 linked worktree 时 SHALL 报错并以 1 退出，SHALL NOT 部署或登记；`and update` 在同类情形下 SHALL 继续执行但跳过源写入。拒绝写入时 CLI SHALL 提示用稳定 checkout 建立全局源。

#### Scenario: init 拒绝 worktree 源

- **WHEN** `source.repoRoot` 为 null，用户在无 AGENTS.md 的项目执行 `and init --repo <linked worktree>`
- **THEN** CLI SHALL 报错退出 1，SHALL NOT 部署、SHALL NOT 登记、SHALL NOT 写入全局源

#### Scenario: update 跳过 worktree 源写入

- **WHEN** 已登记项目执行 `and update --repo <linked worktree>`
- **THEN** CLI SHALL 用该源完成本次更新，SHALL NOT 将其写入 `source.repoRoot`，并 SHALL 警告该源是 linked worktree

#### Scenario: 主 checkout 正常写入

- **WHEN** 源目录的 `.git` 为目录（主 checkout）
- **THEN** CLI SHALL 正常执行种子或重钉

#### Scenario: 迁移排除 worktree 源

- **WHEN** v1 登记表首条 `repoRoot` 指向 linked worktree、次条指向主 checkout
- **THEN** 迁移 SHALL 跳过 worktree 条，取次条主 checkout 作为全局源

#### Scenario: --no-register 下 worktree 源可安装

- **WHEN** 用户执行 `and init --repo <linked worktree> --no-register`
- **THEN** CLI SHALL 正常部署并 SHALL NOT 写登记表或全局源

## MODIFIED Requirements

### Requirement: 用户级安装登记表

CLI SHALL 维护用户级安装登记表 `<ANDOPS_HOME 或 ~/.andops>/installs.json`，schema v2：顶层 SHALL 含唯一 `source.repoRoot`（全局源仓库根；无有效源时 SHALL 为 null），登记项 SHALL 只含 `path`、`registeredAt`、`lastUpdatedAt` 与 `cliVersion`，SHALL NOT 再含逐条 `repoRoot`；文件 SHALL 以原子写 + 写锁更新，权限尽力设为 0600，SHALL NOT 写入项目 git。文件缺失 SHALL 视为空登记；解析失败或结构版本不受支持 SHALL 报错并停止，SHALL NOT 静默重建。读取 SHALL 接受 v1 与 v2（v1 为逐条 `repoRoot` 的旧形状）；任何写操作 SHALL 一律落 v2；`and list` SHALL NOT 触发迁移。`source.repoRoot` 的写入 SHALL 遵循「全局源种子」与「全局源写入门禁」。

#### Scenario: init 成功后登记

- **WHEN** `and init` 成功部署一个新项目且未使用 `--no-register`
- **THEN** 登记表 SHALL 新增一项，含 `path`、`registeredAt`、`lastUpdatedAt` 与 `cliVersion`，SHALL NOT 含 `repoRoot`，且 SHALL NOT 复制项目 manifest 的部署面

#### Scenario: ANDOPS_HOME 覆盖位置

- **WHEN** 设置 `ANDOPS_HOME=<dir>` 后执行 `and init`/`and update`/`and list`
- **THEN** CLI SHALL 读写 `<dir>/installs.json`，SHALL NOT 读写 `~/.andops/installs.json`

#### Scenario: 登记表损坏不静默重建

- **WHEN** `installs.json` 不是合法 JSON、结构非法或 `version` 不受支持
- **THEN** `and list` 与未带 `--no-register` 的 `and init`/`and update` SHALL 报错并停止，SHALL NOT 覆盖原文件

#### Scenario: 并发登记不丢项

- **WHEN** 两个 CLI 进程并发登记不同项目
- **THEN** 两个登记项 SHALL 均存在，文件 SHALL NOT 被截断或只保留最后一次写入

#### Scenario: 登记表不进入项目 git

- **WHEN** `and init`/`and update` 完成
- **THEN** 登记表 SHALL 只位于用户目录，目标项目 `.opencode/` SHALL NOT 出现登记表副本

#### Scenario: init 登记失败不回滚部署

- **WHEN** `and init` 部署完成但登记表写入失败
- **THEN** CLI SHALL 报告错误并以非零退出，已完成的部署文件 SHALL 保留

#### Scenario: v1 迁移取首条有效源

- **WHEN** 读取一份 v1 登记表（逐条 `repoRoot`，且各项取值不一致），首次发生写操作
- **THEN** CLI SHALL 按数组顺序取**第一条通过源可信度校验且不是 linked worktree** 的 `repoRoot` 作为全局 `source.repoRoot`，其余冲突值 SHALL 被丢弃，并 SHALL 以 v2 形状写回

#### Scenario: v1 无有效源

- **WHEN** 读取一份 v1 登记表，其中没有任何一项的 `repoRoot` 通过源可信度校验，首次发生写操作
- **THEN** CLI SHALL 以 `source.repoRoot` 为 null 写回 v2，SHALL NOT 臆造源路径

#### Scenario: list 读 v1 不迁移

- **WHEN** 登记表为 v1，执行 `and list`
- **THEN** CLI SHALL 按 v1 语义报告（含各项 `repoRoot`）与结构版本，且 SHALL NOT 写登记表

#### Scenario: 写入一律落 v2

- **WHEN** 登记表为 v1，用户执行任何写登记表的命令（`and init` / `and update`）
- **THEN** 写回的文件 SHALL 为 v2 形状

### Requirement: 源解析优先级

`and update` 的源仓库根 SHALL 按 `--repo` > `ANDOPS_REPO` > 登记表全局 `source.repoRoot` 解析；均无（含 `source.repoRoot` 为 null）SHALL 报错。`and init` SHALL 只接受 `--repo`/`ANDOPS_REPO`，SHALL NOT 用登记表全局源回退。`--all --repo` SHALL 作为本轮一次性覆盖，SHALL NOT 回写全局源。单项目显式 `--repo` 成功更新后 SHALL 将全局 `source.repoRoot` 重钉为 `<new>`；`ANDOPS_REPO` 覆盖 SHALL NOT 回写。`--no-register` 与 `--dry-run` 下 SHALL NOT 重钉。显式 `--repo` 的种子与重钉 SHALL 受「全局源写入门禁」约束。

#### Scenario: --repo 优先

- **WHEN** 同时设置 `ANDOPS_REPO`、登记表全局源并传 `--repo`
- **THEN** CLI SHALL 使用 `--repo` 指向的仓库

#### Scenario: 环境变量优先于登记项

- **WHEN** 设置 `ANDOPS_REPO` 且登记表有全局源，未传 `--repo`
- **THEN** CLI SHALL 使用 `ANDOPS_REPO` 指向的仓库

#### Scenario: 回退登记项

- **WHEN** 未传 `--repo`、未设 `ANDOPS_REPO`，登记表有全局源
- **THEN** CLI SHALL 使用登记表全局 `source.repoRoot`

#### Scenario: 无源报错

- **WHEN** 未传 `--repo`、未设 `ANDOPS_REPO`，登记表无全局源（缺失或 null）
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 使用硬编码路径

#### Scenario: init 不回退登记项

- **WHEN** 登记表已有全局源，但用户执行 `and init` 未传 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 使用登记表源作为 init 源

#### Scenario: --all --repo 不回写

- **WHEN** 执行 `and update --all --repo <new>`
- **THEN** 本轮 SHALL 使用 `<new>`，登记表全局 `source.repoRoot` SHALL 保持不变

#### Scenario: 单项目 --repo 重钉

- **WHEN** 用户执行 `and update --repo <new>` 成功
- **THEN** 登记表全局 `source.repoRoot` SHALL 更新为 `<new>`

#### Scenario: 环境变量不重钉

- **WHEN** 用户在 `ANDOPS_REPO` 覆盖下执行 `and update` 成功
- **THEN** 登记表全局 `source.repoRoot` SHALL 保持不变

#### Scenario: --no-register 与 --dry-run 不重钉

- **WHEN** 单项目执行 `and update --repo <new> --no-register` 或 `--dry-run`
- **THEN** 登记表全局 `source.repoRoot` SHALL 保持不变

#### Scenario: 全局源无效且未覆盖时整批报错

- **WHEN** 登记表全局源不通过源可信度校验，执行 `and update --all` 且未传 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错并以 1 退出，SHALL NOT 逐个 apply

### Requirement: and update --all 批量遍历

`and update --all` SHALL 只遍历安装登记表，SHALL NOT 扫描目录或纳入未登记项目；对每个登记项解析源、判定可达性与安装状态并生成计划。`--all` SHALL 默认包含登记表中的 worktree，`--skip-worktrees` SHALL 跳过 linked worktree。`--all` SHALL 修复登记表不变式：`missing` 与 `not-installed` SHALL 被清除（见「登记表不变式自愈」）；`unreachable`（见「登记项可达性判定」）SHALL NOT 被清除。无登记项 SHALL 报告空清单并退出 0。`and update all` SHALL 报错并提示改用 `--all`。

#### Scenario: 只遍历登记项

- **WHEN** 某项目已安装但未登记，另一个项目已登记
- **THEN** `and update --all` SHALL 只遍历已登记项目，SHALL NOT 更新未登记项目

#### Scenario: 登记路径缺失

- **WHEN** 登记项路径不存在且其所在卷根存在
- **THEN** CLI SHALL 标记该项为 `missing`、SHALL NOT 写入该项目，并 SHALL 在确认后将其移出登记表

#### Scenario: 登记路径未安装

- **WHEN** 登记项路径存在但未安装 AndOps
- **THEN** CLI SHALL 标记该项为 `not-installed`、SHALL NOT 写入该项目，并 SHALL 在确认后将其移出登记表

#### Scenario: 卷不可达项不清理

- **WHEN** 登记项路径不存在且卷根亦不存在
- **THEN** CLI SHALL 标记该项为 `unreachable`、SHALL NOT 将其移出登记表、SHALL 继续处理其余项

#### Scenario: worktree 默认包含

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all`
- **THEN** CLI SHALL 默认更新该 worktree

#### Scenario: --skip-worktrees 跳过

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all --skip-worktrees`
- **THEN** CLI SHALL 将其标记为 `skipped`，SHALL NOT 写入该 worktree，且 SHALL NOT 将其移出登记表

#### Scenario: 空登记表

- **WHEN** 登记表不存在或 `installs` 为空，执行 `and update --all`
- **THEN** CLI SHALL 报告空清单并退出 0，SHALL NOT 扫描当前目录

#### Scenario: and update all 不是正式写法

- **WHEN** 用户执行 `and update all`
- **THEN** CLI SHALL 报错并提示改用 `and update --all`，SHALL NOT 把 `all` 静默忽略或当作项目路径

### Requirement: 批量计划与一次性确认

`and update --all` SHALL 在写入前完成全部登记项的计划，并以一次确认覆盖本轮全部写操作；未确认 SHALL 不写任何项目或登记表。`--yes` SHALL 跳过确认；`--dry-run` SHALL 不请求确认。计划 SHALL 报告每项的路径、源、状态与将执行的部署面，并 SHALL 报告将清理的失效登记项数与路径。

#### Scenario: 先计划全部再一次确认

- **WHEN** 登记表含多个可更新项目，执行 `and update --all` 且未传 `--yes`
- **THEN** CLI SHALL 先输出全部计划，再请求一次确认，确认后 SHALL 先批量清理失效项再逐个 apply

#### Scenario: 计划含清理项

- **WHEN** 登记表含失效项与可更新项，执行 `and update --all`
- **THEN** 计划 SHALL 同时报告可更新项数、将清理项数与各项路径

#### Scenario: 拒绝确认零写入

- **WHEN** 用户在批量确认中拒绝
- **THEN** CLI SHALL 不写任何项目与登记表，并报告已取消

#### Scenario: --yes 跳过确认

- **WHEN** 执行 `and update --all --yes`
- **THEN** CLI SHALL 不请求确认，直接清理失效项并 apply 计划中的可写项

#### Scenario: --dry-run 不请求确认

- **WHEN** 执行 `and update --all --dry-run`
- **THEN** CLI SHALL 只输出计划，SHALL NOT 请求确认或写入

#### Scenario: 非就绪项不阻塞就绪项计划

- **WHEN** 登记表中同时存在可更新项与失效项
- **THEN** 计划 SHALL 包含全部项，确认后 SHALL 清理失效项并只 apply 可写项

### Requirement: 批量状态、失败隔离与退出码

`and update --all` SHALL 逐个 apply 并隔离单项目失败：某项失败 SHALL 记录并继续其余项，最终按**终态**汇总 updated / unchanged / partial / blocked / `pruned` / `unreachable` / skipped / failed（每项只计一次；未清理的失效项仍按 `missing` / `not-installed` 计数）。任何 apply 失败、清理写入失败或逐项登记写入失败 SHALL 退出 1；清理写入失败 SHALL 停止后续 apply，逐项登记写入失败 SHALL 停止后续 apply；`--strict` SHALL 在存在 blocked / partial / unreachable / failed 时退出 1，SHALL NOT 因 `pruned` 退出 1；空清单或仅 skipped SHALL 退出 0。

#### Scenario: 单项目失败隔离

- **WHEN** 批量中某个目标不可写导致 apply 失败
- **THEN** CLI SHALL 记录该项 `failed`，继续更新其余项，最终退出 1

#### Scenario: 非就绪项默认不失败

- **WHEN** 批量中存在 `missing` 或 `not-installed` 项，其余项成功
- **THEN** CLI SHALL 清理这些项、以 `pruned` 计数并以 0 退出；使用 `--strict` 时 SHALL 仍退出 0

#### Scenario: --no-register 下失效项仍按原状态计数

- **WHEN** 批量中存在失效项，执行 `and update --all --no-register`
- **THEN** CLI SHALL NOT 清理它们，SHALL 按 `missing` / `not-installed` 计数并以 0 退出；使用 `--strict` 时 SHALL 退出 1

#### Scenario: AGENTS 阻止形成 partial

- **WHEN** 某项目 AGENTS.md 因用户修改被 blocked，但 command/skills 更新成功
- **THEN** CLI SHALL 标记 `partial` 并继续；使用 `--strict` 时 SHALL 退出 1

#### Scenario: 全部成功

- **WHEN** 批量中全部项目 apply 成功
- **THEN** CLI SHALL 汇总计数并以 0 退出

#### Scenario: 清理写入失败停止后续

- **WHEN** 批量清理的登记表写入失败
- **THEN** CLI SHALL 报告错误、SHALL NOT 开始任何 apply 并退出 1

#### Scenario: 登记表写入失败停止后续

- **WHEN** 某项目更新后其登记时间戳写入失败
- **THEN** CLI SHALL 报告错误、停止后续 apply 并退出 1，已完成的更新 SHALL 保留

#### Scenario: 用户取消不视为失败

- **WHEN** 用户在批量确认中拒绝
- **THEN** CLI SHALL 以 0 退出并报告未更新任何项目

#### Scenario: 仅跳过 worktree

- **WHEN** 批量中只有被 `--skip-worktrees` 跳过的项
- **THEN** CLI SHALL 以 0 退出，`--strict` 亦不因该主动跳过而失败

### Requirement: 批量更新 JSON 输出

`and update --json`、`and list --json` 与 `and forget --json` SHALL 在 stdout 输出单一可解析 JSON 文档，进度与提示 SHALL 写 stderr；`and update --json` 在非 `--dry-run` 时 SHALL 要求 `--yes`，否则报错。JSON SHALL 含命令、是否为 dry-run、每项路径/源/状态/动作/警告/错误与汇总计数，并 SHALL 含本轮清理的登记项路径与 `pruned` 计数；致命错误 SHALL 也以 JSON 输出。

#### Scenario: JSON 不与进度混流

- **WHEN** 执行 `and update --all --json --yes`
- **THEN** stdout SHALL 只包含一个可解析 JSON 文档，人类可读进度 SHALL 写 stderr

#### Scenario: JSON 写命令缺少 --yes

- **WHEN** 执行 `and update --json` 且未传 `--yes`、未传 `--dry-run`
- **THEN** CLI SHALL 报错退出 1，SHALL NOT 进入交互确认

#### Scenario: 清理项进入 JSON

- **WHEN** 执行 `and update --all --json --yes` 且本轮清理了失效登记项
- **THEN** JSON SHALL 报出被清理项的路径与 `pruned` 计数

#### Scenario: 单项错误进入 JSON

- **WHEN** 批量中某项 apply 失败
- **THEN** 该错误 SHALL 出现在 JSON 的对应项目项与汇总中

#### Scenario: 致命错误 JSON

- **WHEN** 执行 `and update --all --json` 时登记表损坏
- **THEN** CLI SHALL 在 stdout 输出含错误信息的 JSON 并以 1 退出

#### Scenario: list JSON

- **WHEN** 执行 `and list --json`
- **THEN** stdout SHALL 输出含登记表位置、结构版本、全局源与登记项数组的 JSON

#### Scenario: forget JSON

- **WHEN** 执行 `and forget <path> --json`
- **THEN** stdout SHALL 输出含 `command`、`removed` 与 `notFound` 的 JSON

### Requirement: and list

`and list` SHALL 只读读取登记表，报告登记表位置、结构版本与全局源 `source.repoRoot`，并逐项报告 `path`、`registeredAt`、`lastUpdatedAt`、`cliVersion` 与安装状态（ok / missing / not-installed / unreachable），并校验全局源有效性。SHALL NOT 写登记表或项目文件、SHALL NOT 触发 v1→v2 迁移；登记表损坏 SHALL 报错退出 1；空登记 SHALL 退出 0。

#### Scenario: 列出登记项

- **WHEN** 登记表含多个项目，执行 `and list`
- **THEN** CLI SHALL 按路径排序逐项报告登记信息与安装状态，并报告全局源

#### Scenario: 缺失与未安装状态

- **WHEN** 登记项路径不存在（卷可达）、路径存在但未安装、或路径不存在且卷不可达
- **THEN** CLI SHALL 分别报告 `missing` / `not-installed` / `unreachable`，并继续列出其余项

#### Scenario: 源仓库无效警告

- **WHEN** 全局 `source.repoRoot` 不存在或缺 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 报告源仓库警告，但 SHALL NOT 修改登记表

#### Scenario: 空登记表

- **WHEN** 登记表不存在或为空，执行 `and list`
- **THEN** CLI SHALL 报告空清单并以 0 退出

#### Scenario: list 零写入

- **WHEN** 执行 `and list`
- **THEN** CLI SHALL NOT 写登记表、目标项目或创建登记目录

#### Scenario: list 遇损坏登记表

- **WHEN** 登记表损坏，执行 `and list`
- **THEN** CLI SHALL 报错并以 1 退出

### Requirement: --no-register 语义

`--no-register` SHALL 使本次 `init`/`update` 不写登记表（不新增、不更新时间戳、不回写全局 `source.repoRoot`、不执行失效项清理）；仍 SHALL 可读登记表解析源。单项目场景下登记表读取失败 SHALL 按未登记继续，此时源 SHALL 由 `--repo` 或 `ANDOPS_REPO` 提供。`--all --no-register` SHALL 仍读取登记表枚举，读取失败 SHALL 报错。

#### Scenario: 单项目读取源但不写

- **WHEN** 登记表有全局源，执行 `and update --no-register`
- **THEN** CLI SHALL 使用该全局源，SHALL NOT 更新登记表

#### Scenario: --all --no-register 不清理

- **WHEN** 执行 `and update --all --no-register`，登记表含失效项
- **THEN** CLI SHALL 报告失效项，但 SHALL NOT 移除它们或更新任何时间戳

#### Scenario: 登记表损坏时按未登记继续

- **WHEN** 登记表损坏，用户以 `--no-register --repo <path>` 对已安装项目执行 `and update`
- **THEN** CLI SHALL 按未登记处理并继续更新，SHALL NOT 写登记表

#### Scenario: 登记表损坏且无源时报错

- **WHEN** 登记表损坏，用户以 `--no-register` 执行 `and update` 且未提供 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 写入项目

#### Scenario: init 支持 --no-register

- **WHEN** 用户执行 `and init --no-register`
- **THEN** CLI SHALL 完成部署但 SHALL NOT 新增登记项

#### Scenario: --all 仍读取登记表

- **WHEN** 用户执行 `and update --all --no-register`
- **THEN** CLI SHALL 读取登记表枚举项目并执行更新，SHALL NOT 写登记表

#### Scenario: --all 遇登记表损坏报错

- **WHEN** 用户执行 `and update --all --no-register` 且登记表损坏
- **THEN** CLI SHALL 报错退出，SHALL NOT 把损坏登记表当作空清单

### Requirement: and update --dry-run

`and update --dry-run` SHALL 生成与真实执行一致的计划，并 SHALL NOT 写目标项目、登记表、AGENTS.md、manifest、声明面或执行 prune，SHALL NOT 清理失效登记项；SHALL NOT 创建登记目录。计划 SHALL 标注 `dry-run`，真实执行 SHALL 与计划一致。

#### Scenario: dry-run 展示将登记

- **WHEN** 已安装未登记项目执行 `and update --dry-run`
- **THEN** 计划 SHALL 报告“将登记”，登记表 SHALL 保持不变

#### Scenario: dry-run 展示将清理

- **WHEN** 执行 `and update --all --dry-run` 且登记表含失效项
- **THEN** 计划 SHALL 报告将清理项，登记表 SHALL 保持不变

#### Scenario: dry-run 零项目写入

- **WHEN** 执行 `and update --dry-run`
- **THEN** CLI SHALL NOT 写 AGENTS.md、command、skills、声明面、manifest 或执行 prune

#### Scenario: dry-run 零登记写入

- **WHEN** 执行 `and update --all --dry-run`
- **THEN** CLI SHALL NOT 写登记表，SHALL NOT 创建 `ANDOPS_HOME` 目录

#### Scenario: dry-run 不确认

- **WHEN** 执行 `and update --dry-run` 或 `and update --all --dry-run`
- **THEN** CLI SHALL NOT 请求确认

#### Scenario: dry-run 与真实执行一致

- **WHEN** 对同一状态先执行 `--dry-run` 再执行真实更新
- **THEN** 真实执行的动作集合 SHALL 与计划一致（允许 apply 时因并发外部改动产生的差异并报告）
