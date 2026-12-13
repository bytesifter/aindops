# Design

## Context

现状（观察自 cli/src，行为契约见 cli/README.md）：

- 单项目 `aind update` 在 cli/src/commands.ts:611-614 对目标安装面 dirty 仅 `warnings.push("目标项目有未提交改动；CLI 不会执行 git commit / push")` 后继续 apply；`update --all` 同款在 :970-973。不固化、不跳过。
- `checkTargetDirty`（cli/src/git.ts:41-42）检查面硬编码 `[".opencode", "AGENTS.md"]` 两面；而 `applyUpdate`（cli/src/opencode.ts:827-966）实际写面全集为：AGENTS.md / command 面 / skills 面 / aindops.yaml 声明面 / machines/ 占位 / `.aindops-manifest.json` 部署清单（后四者随宿主装配面落 `.opencode/` 或 `.dsh/`，dsh-only 项目的 `.dsh` 面完全不在检查范围内）。
- cli/ 为 src/dist 双目录：dist 是 tsc 编译产物（cli/package.json:15 `build` 脚本），**修改落点 = cli/src/ + cli/test/，dist 不手改**，改后 `npm run build` 重建。
- 固化动机与裁决依据见 proposal.md Why 与台账 D-52（dev-notes/backlog.md:17，受理 Q2 已人裁）。

## Goals / Non-Goals

**Goals:**

- `aind update` 在 master 检出上把「升级前现场」与「升级产物」固化为两个可独立 revert 的 chore 提交，升级 diff 可审计。
- 非 master 检出保持现状纪律（警告 + 手工提交指引），`--all` 汇总可指认。
- push 保持显式档（默认不推）。
- 检查面与实际固化/写面对齐，`--all` 报告不失真。

**Non-Goals:**

- 不改 `aind init` / `aind upgrade` / `aind list` / `aind forget`（`aind upgrade` 的迁移提交面不在本裁决范围，维持 cli/README.md:277 语义）。
- 不做 stashing / 分支管理 / 冲突解决：固化是 `add -A + commit`，不搬运内容。
- 不做强制 push、不做 `--force` 类变体（safety-redlines §三 红线，见 D7）。
- 不改 dist 手写（dist 只由 build 产出）。

## Decisions

**D1 固化时机 = C 组合档（裁决①，已人裁 2026-12-13）**
两段提交：升级前 `chore(aindops): pre-update <源短SHA>`（仅当存在未提交内容），升级后 `chore(aindops): update <CLI版本>`（仅当 apply 实际产生了写入，即 `applyUpdate` 返回 `updated` / `partial`）。无现场则只提交后件。取「组合档」而非「仅前」「仅后」：仅前不收敛 dirty 尾巴（缺陷主体），仅后丢失「升级前状态基线」，两者都使 diff 不可审计。
- 时序：预检警告（现状 :611 / :970 位置，文案改为「将固化」预告）→ plan 展示 → **确认** → pre-commit → `applyUpdate` → post-commit。前件放在确认之后：用户拒绝确认时零提交（比「确认前固化」更保守，两者均可行）。
- 源短SHA 取 `git -C <源repoRoot> rev-parse --short HEAD`；取不到（源非 git / 命令失败）时以 `unknown` 占位并记警告，不阻断。
- CLI 版本取 `cli/src/version.ts` 的 `CLI_VERSION`。

**D2 固化范围 = 全部未提交内容（裁决②，已人裁）**
`git add -A` 语义：staged + unstaged + untracked（不含 `.gitignore` 忽略件——`exec-env.local.env` 等本机不入库声明天然排除）。组合语义如实展开（已人裁接受）：**master 检出上的固化提交会包含该检出上全部未提交内容，含用户在途改动**。缓解（非消除）：计划预览行与警告文案明示此语义（「固化将提交检出上全部未提交内容（含在途改动）」）；提交信息带源 SHA 可追溯；两 commit 各自可 revert。
- 备选「仅安装面路径」被拒：与裁决②相反，且路径枚举与 applyUpdate 写面漂移风险高（写面已多次扩）。

**D3 非 master 检出只警告不提交（裁决③，已人裁）**
主干检出判定 = `git -C <targetDir> branch --show-current`；输出为空（detached HEAD）或非主干名 → 非主干检出：跳过两段固化，警告给手工提交指引（「请先手工提交未提交内容，或使用 --no-solidify 后自行处理」）；`--all` 在汇总中按项报告「已跳过固化（非主干检出）」。master 检出照常固化。
- **裁量**：主干名闭集取 `master` 与 `main`（而非裁决字面仅 `master`）。理由：目标项目未必沿用本仓主干名，若只认 master，main 主干项目将永远只警告、机制对该类项目失效；语义是「承载主工作区的主干检出」。备选（仅 master）留 apply 阶段复议，改闭集为一行常量。
- 非 git 工作树 / git 不可用：无法固化也无法判定分支 → 按现状降级为警告并继续 apply（不新增阻断；裁决③只约束「可判定的非主干检出」）。

**D4 push 档位 = 默认不 push + 显式 `--push`（裁决④，已人裁）**
新增 `--push`：仅在主干检出且 post-commit 成功后执行 `git push`（推当前分支到其 upstream，无 upstream 时报警告不推）；非主干检出即使给了也不推（③闸门），警告复述手工指引。`--push` 失败：该项目记警告（含 git 输出原因），不改变该项目 update status，不重试、不回滚 commit（commit 本身有效，push 可人工重放）。
- `--all --push` 视为对全部主干检出登记项的一次批量显式授权；跳过项（非主干）逐项入汇总。

**D5 检查面扩齐 = 选「扩齐」（design 裁量二选一，选前者）**
`checkTargetDirty` 检查面从 `[".opencode", "AGENTS.md"]` 扩为 **AGENTS.md + 现存宿主装配面**（按现存声明面动态取 `.opencode` / `.dsh`，复用 commands.ts:617 已有的 `declaredHostFaces` 探测；machines/ 占位与 `.aindops-manifest.json` 均在宿主目录内，随之覆盖）。
- 理由（选扩齐）：① dsh-only 项目现状零检查，`--all` 报告与实际固化面（`add -A` 全吞）不一致——检查语义在 D2 下已是「有未提交内容即警告（非主干）/ 固化（主干）」，检查面窄只让警告与汇总失真；② 成本为零：仍是一次 `git status --porcelain -- <paths>`，只是路径集变宽。备选「维持两面」被拒：固化吞全部内容后，窄检查面的警告会漏报 dsh 面，形成新的「报告与实际不符」缺陷，正是本 change 要消除的形态。

**D6 实施落点分层**
- `cli/src/git.ts`：git 机械面——`branchCurrent`（主干判定）、`solidifyCommit`（`add -A` + `commit -m`，带超时与 maxBuffer，同 gitDirty 风格）、`pushCurrent`；`checkTargetDirty` 改签名接受检查面路径集（由 commands.ts 传入），`gitDirty` 保持通用。文件头注释「永不 commit/push」同步改写为「固化 commit 仅经 update 固化档」。
- `cli/src/args.ts`：`ParsedArgs` 增 `solidify`（默认 true）/ `push`（默认 false）；`BOOL_FLAGS` 增 `--solidify` / `--no-solidify` / `--push`；`ALLOWED.update` 增三者；usage（:288-292）与 help（:315 附近）同步。
- `cli/src/commands.ts`：update / update --all 流——脏检查处改为固化决策（预检预告文案），确认后、apply 前后挂 pre/post commit；`--all` 汇总增「固化跳过 / 提交 SHA」字段（JSON 输出同步）。
- `cli/src/opencode.ts`：applyUpdate 本体不改写面；返回值已有 `status` / `actions`，固化挂钩在 commands.ts 层（保持 apply 纯写面，git 动作全部在命令层，便于 --no-solidify 与测试替身）。
- dry-run：零 git 写入（固化预告只入计划文案）。`--no-solidify`：完全回到现状行为（仅警告、不提交）。

**D7 红线核对（结论：合规）**
- safety-redlines.md §三（:61-63）：不可逆面 = 删会话 / 删分支 / push master；**commit 不在其列**（可 revert，可逆）。本 change 默认不 push 与「push 属不可逆」同向；`--push` 为命令行显式人授权，失败即停（不重试），不提供任何 `--force` 变体。
- 台账受理 Q2（dev-notes/backlog.md:17，2026-12-11 人判）：CLI 自动 commit 固化属**安装器机制面**，不触碰 charter §二产品组织原则，无理念冲突。
- host-boundary.md:51 commit 行：供给 / 观测 / 固化 / 授权位格全部 = AINDops 面、零例外确认。`aind` CLI 即 AINDops 分发器，其在登记目标项目上执行固化 commit 属该位格内的机械执行，归属正确。
- 注意区分：本固化 commit 在**目标项目**仓内（非 AINDops 仓自身），不触碰 source 仓的工作流红线（源脏仍由 `--allow-dirty-source` 闸门管，现状不变）。

**D8 失败降级矩阵（统一口径）**
| 场景 | 行为 |
|---|---|
| 非 git 工作树 / git 不可用 | 警告，继续 apply（同现状） |
| 主干检出 + 有未提交内容 | pre-commit → apply → post-commit |
| 主干检出 + 无未提交内容 | 只 post-commit（有写入时） |
| 非主干检出 | 跳过两段固化，警告手工指引，apply 照常 |
| pre-commit 失败（hook 拒绝 / 身份未配 / 冲突） | 该项目 blocked（不 apply），错误带手工提交指引；`--all` 隔离继续后续项。拒因（降级警告继续）：直接复活升级产物与在途改动混区的缺陷主体 |
| post-commit 失败 | 警告（apply 已完成，产物在工作区），汇总可见，不回滚 apply |
| `--no-solidify` | 全矩阵回退现状：仅警告、不提交 |

## Risks / Trade-offs

- [组合语义：主干检出固化吞用户在途改动] → 警告与计划文案明示（D2）、提交信息带源 SHA 可追溯、两 commit 各自可 revert、裁决②已人裁接受；README 契约同句明示。
- [固化改变目标项目 git 历史（新增至多 2 commit）] → `chore(aindops):` 前缀可辨识、可逐个 revert；默认不 push，远端零影响。
- [pre-commit 与 apply 之间用户改动丢失窗口] → 窗口极短（同一命令进程内），且 apply 前不清理工作区；残留改动会进 post-commit，不丢内容。
- [commit 身份未配置的目标项目会 blocked] → 错误信息带指引（配置 user.name/email 或 `--no-solidify`）；`--all` 单项隔离不扩散。
- [主干名闭集裁量（master/main）与裁决字面偏差] → D3 已记裁量与复议路径；apply 阶段一行常量可改。
- [测试依赖本机 git] → helpers.mjs 已有 `gitAvailable()`，无 git 环境显式 skip 并记因，不静默。

## Migration Plan

1. 实施落 `cli/src/{args,git,commands,opencode}.ts` + `cli/test/` 新用例；`npm run build` 重建 dist（不手改）。
2. `cli/README.md` 行为契约同步：选项表（:69 附近加 `--solidify` / `--no-solidify` / `--push`）、update 行为段（:90-112 加固化时序与降级矩阵要点）、安全边界段（:227「仅警告」与 :229「不提交、不推送」改写为固化档语义）。
3. 回归：`npm test`（cli/package.json:16 test 已串联 build + 全部用例，新用例文件加入串联清单）。
4. 回滚策略：revert 本迭代合并提交即回退 CLI 行为；目标项目侧固化 commit 用 git revert 逐个撤销，无数据迁移。

## Open Questions

（无阻塞项。主干名闭集的裁量（D3）与 `--all --push` 批量授权口径（D4）已在 Decisions 记录裁量理由，apply 阶段可经一行常量/文案复议，不影响工件结构。）
