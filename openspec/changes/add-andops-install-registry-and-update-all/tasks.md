# Tasks

## 1. 测试基座与模板准备

- [x] 1.1 在 `cli/package.json` 增加 `"test": "npm run build && node --test test"`，创建 `cli/test/` 目录；验证：`npm test` 能完成构建并运行测试（可先放一个 smoke 测试）
- [x] 1.2 新增 `cli/test/helpers.mjs`：临时项目目录、fake AndOps 源仓库（`cli/templates/AGENTS.md.template`、`cli/templates/command.md`、`skills/and-foo/SKILL.md`、`skills/_shared/`）、临时 `ANDOPS_HOME`、CLI spawn、目录树快照；验证：helper 自身 smoke 测试通过且清理临时目录
- [x] 1.3 在 `cli/templates/AGENTS.md.template` 首行加入 `<!-- andops:pointer -->`；验证：读取模板首行含标记，既有 init 渲染测试仍无残留 `{{...}}` 占位符

## 2. 安装登记表（installs）

- [x] 2.1 新增 `cli/src/installs.ts`：解析 `ANDOPS_HOME` / `~/.andops`、读取 schema（`version` + `installs[]`）、字段校验、缺失=空登记、损坏/版本不支持报错、未知字段忽略；验证：单元测试覆盖缺失、空、合法、非法 JSON、非法版本、非法条目
- [x] 2.2 实现路径规范化（存在 `realpath`、否则 `resolve`、统一 `/`、Windows 大小写不敏感）与去重（保留 `lastUpdatedAt` 较新者并警告）；验证：测试覆盖相对路径、大小写、重复项
- [x] 2.3 实现 `upsert` / `updateExistingOnly` / `touch` / `remove`：保留 `registeredAt`、刷新 `lastUpdatedAt` / `cliVersion`、单项目可新增、`--all` 只更新已有项；验证：单元测试覆盖四种状态与重复 upsert 幂等
- [x] 2.4 实现写锁与原子写：`0700` 目录、`installs.lock` 独占创建、stale 回收、临时文件 + `rename`、`0600`（Windows 尽力）；验证：测试覆盖正常写、并发 upsert 不丢项、stale lock、写失败不留下半文件
- [x] 2.5 在 `cli/README.md` 增加“安装登记”段落（位置、schema、权限、损坏处理、不随项目 git）；验证：文档示例路径与实现一致，命令可照抄运行

## 3. 已安装判定与命令面

- [x] 3.1 实现 `isInstalledProject(target)`：manifest / `commands/and-*.md` / `skills/and-*/` 任一；验证：测试覆盖 manifest、旧 command、旧 skill、空 `.opencode`、仅 `AGENTS.md`、仅 `_shared/`
- [x] 3.2 重写 `cli/src/index.ts` 参数解析：按命令限定合法 flag、支持 `--flag=value` 与 `--`、拒绝多余 positional、`and update all` 提示 `--all`、未知参数报错；验证：parser 测试矩阵覆盖 `update all`、`init --all`、`--skip-worktrees` 无 `--all`、`--force-agents` 用于 init、`list --no-register`、未知 flag、`--` 后路径
- [x] 3.3 更新 usage/help/version：加入 `init` / `update` / `update --all` / `list` / `forget` 与全部 flag；验证：`and --help` 内容齐备，`and --version` 正常，未知命令退出 1
- [x] 3.4 在 `cli/README.md` 增加命令表与参数说明（init / update / update --all / list / forget、`--no-register` / `--strict` / `--json` / `--dry-run` / `--force-agents` / `--allow-dirty-source` / `--skip-worktrees`）；验证：命令示例与 parser 行为一致

## 4. AGENTS 归属与 plan/apply 引擎

- [x] 4.1 实现 AGENTS 内容规范化与 SHA-256：去 BOM、CRLF/CR→LF、逐行去尾随空白、折叠尾部空行、保留一个结尾换行；验证：测试覆盖 LF/CRLF、BOM、尾随空行、等价内容同哈希
- [x] 4.2 实现 AGENTS 分类：create / noop（内容等价）/ refresh（标记+哈希匹配、标记无哈希、legacy 结构）/ blocked（标记+哈希不匹配、自定义内容）/ 源仓库 skip；验证：测试覆盖全部分支，且 blocked 时保留 manifest 原哈希
- [x] 4.3 实现 legacy 结构判定：去标题行、去路径/URL 形式的 `AGENTS.md` 指针行、忽略空行后仅剩旧模板两句正文；验证：测试覆盖旧指针、改标题、改仓库路径、额外正文、缺正文
- [x] 4.4 引入 plan 类型与 `planUpdate`（只读）：agents / commands / skills / declaration / machines / manifest / prune / warnings / blockers；验证：对固定 fixture 生成计划，前后目录树与 manifest 快照完全一致
- [x] 4.5 实现 `applyUpdate(plan)`：按计划写 AGENTS / command / skills / 声明面 / 机器面 / manifest / prune；写前复核 AGENTS 哈希与 prune 目标；验证：apply 后动作与计划一致，第二次 apply 项目文件不变；用户改 AGENTS 后 apply 降级 blocked
- [x] 4.6 更新 `deployManifest`：顶层写 `agentsMdSha256`（无受管指针为 null），init 写新渲染哈希、update 用 apply 结果传入的哈希（blocked 保留旧值）；验证：测试覆盖 init、refresh、blocked、源仓库四种 manifest 结果
- [x] 4.7 实现 `--force-agents` 仅 update：blocked 转 refresh 并写新哈希；init 传该 flag 报错；验证：测试覆盖 block→force 成功、init 拒绝
- [x] 4.8 在 `cli/README.md` 增加 AGENTS 归属说明（标记、哈希、legacy、blocked、`--force-agents`、init 严格中断）；验证：文档描述与分类表一致

## 5. 单项目 update 与 init 登记

- [x] 5.1 实现源解析：`and update` 按 `--repo` > `ANDOPS_REPO` > 登记项；`and init` 只接受 `--repo`/`ANDOPS_REPO`；单项目 `--repo` 成功重钉，env 不重钉，`--no-register`/`--dry-run` 不重钉；验证：测试覆盖优先级、init 不回退、重钉矩阵
- [x] 5.2 实现 `and update` 主流程：未安装报错、读登记表（损坏处理）、plan、确认、apply、自动登记/刷新时间戳、登记失败非零退出且不回滚；验证：测试覆盖未安装、已装未登记、已登记、用户拒绝、登记失败
- [x] 5.3 实现 `--dry-run`：只 plan、不确认、不写项目/登记表/不创建 `ANDOPS_HOME`；验证：测试快照前后目录树、manifest、登记表与 home 均不变
- [x] 5.4 实现 `--strict` 单项目语义：blocked / partial 退出 1，updated / unchanged 退出 0；验证：测试构造 blocked AGENTS 与正常更新两条路径
- [x] 5.5 实现 `and update --json`：stdout 单 JSON、进度走 stderr、非 dry-run 要求 `--yes`、错误入 JSON；验证：测试解析 stdout、缺 `--yes` 报错、失败项含 error
- [x] 5.6 实现 `--no-register` 单项目：可读登记表解析源、损坏时按未登记、无源报错、零登记写入；验证：测试覆盖正常、损坏+`--repo`、损坏无源
- [x] 5.7 实现 `and init` 登记：部署成功后 `isInstalled` 才登记；已安装项目给“建议 update”警告；非 `--no-register` 预检登记表；已有 AGENTS 中断不登记；验证：测试覆盖新装、已装无 AGENTS、已有 AGENTS、`--no-register`、登记失败
- [x] 5.8 在 `cli/README.md` 补 update/init 的登记、源解析、dry-run、strict、json、no-register 说明；验证：文档示例与实现一致

## 6. 源防护与 worktree

- [x] 6.1 实现源仓库脏检查：`git -C <repoRoot> status --porcelain -- skills`，脏源默认 blocked，`--allow-dirty-source` 放行；git 不可用/非 git 警告继续；源仓库自身豁免；init 仅警告；验证：测试覆盖脏源阻止、allow、多源、git 不可用、源仓库自更新、init 警告
- [x] 6.2 实现目标项目脏检查：best-effort `git -C <target> status --porcelain -- .opencode AGENTS.md`，仅警告，不阻止；验证：测试覆盖脏目标仍更新，且无 commit/push 调用
- [x] 6.3 实现 linked worktree 检测（`.git` 文件 → `gitdir:` → `commondir`）与 `--skip-worktrees`；验证：fs fixture 测试 worktree、普通 repo、submodule-like、检测失败
- [x] 6.4 在 `cli/README.md` 增加安全边界说明（脏源、目标脏、worktree、无 commit/push）；验证：文档与错误/警告文案一致

## 7. 批量 update --all

- [x] 7.1 实现 `--all` 枚举与计划：只读登记表、排序、missing / not-installed / blocked / skipped、按 `repoRoot` 分组校验与脏检查；验证：测试覆盖只遍历登记项、missing、not-installed、空清单、worktree skip、源分组
- [x] 7.2 实现批量一次确认与顺序 apply：只 apply 可写项、单项目失败隔离、成功/unchanged/partial 后更新登记时间戳、登记失败停止后续；验证：测试覆盖确认/取消、单项失败继续、登记失败停止、取消零写入
- [x] 7.3 实现批量汇总、退出码与 `--strict`：updated / unchanged / partial / blocked / missing / not-installed / skipped / failed；apply 失败或登记失败退出 1；strict 命中非成功状态退出 1；仅 skipped/空清单退出 0；验证：测试覆盖各状态组合与退出码
- [x] 7.4 实现批量 `--json`：stdout 单 JSON、每项 path/repoRoot/status/actions/warnings/error、summary 计数；验证：测试解析 JSON，失败项与汇总一致
- [x] 7.5 实现 `--all --repo` / `ANDOPS_REPO` 一次性覆盖不回写，`--all --no-register` 读登记表但不写；验证：测试覆盖覆盖源、登记项 repoRoot 不变、no-register 无写入、损坏登记表报错
- [x] 7.6 在 `cli/README.md` 增加 `and update --all` 的登记前提、确认、失败隔离、strict、json、worktree 说明；验证：文档示例与实现一致

## 8. list 与 forget

- [x] 8.1 实现 `and list`：读登记表、按路径排序、安装状态 ok/missing/not-installed、源仓库有效性警告、空清单、损坏报错、零写入；验证：测试覆盖状态、警告、空表、损坏、前后目录树不变
- [x] 8.2 实现 `and list --json`：输出 `{ command, registry, installs }`；验证：stdout 可解析且字段完整
- [x] 8.3 实现 `and forget <path>...`：路径规范化精确匹配、多项移除、未匹配 no-op、不删项目文件/manifest、不设排除态；验证：测试覆盖单项/多项/未知路径/文件保留
- [x] 8.4 验证 forget 后重新登记：forget 后 `and update` 自动重新登记；`and update --no-register` 不重新登记；验证：测试覆盖两条路径
- [x] 8.5 实现 `and forget --json` 与损坏登记表报错；验证：JSON 含 removed/notFound，损坏退出 1
- [x] 8.6 在 `cli/README.md` 增加 list/forget 用法与“forget 不是排除态”说明；验证：文档示例与实现一致

## 9. 集成验证与迁移文档

- [x] 9.1 跑全量 `npm test`：验证构建通过、全部测试通过、无跳过失败（git 相关 skip 需在报告中说明）
- [x] 9.2 临时目录手工 smoke：`init → update → list → forget → update --all --dry-run → update --all --yes`；验证：dry-run 零写入、第二次 update 项目文件不变、JSON 可解析
- [x] 9.3 验证边界：不写 `D:\code` 项目、不执行 git commit/push、不改 `openspec-*`/`opsx-*`；验证：`git status` 仅含预期文件，测试日志无 git 写命令
- [x] 9.4 按 `./norms/AGENTS-test.md` 落测试计划与测试报告（`dev-notes/test-plans/`、`dev-notes/test-reports/add-andops-install-registry-and-update-all/`）；验证：计划覆盖分层测试，报告记录命令、结果与失败=0
- [x] 9.5 在 `cli/README.md` 完成迁移与回滚段落：存量项目逐个 `and update --repo`、`py-example` 手工 AGENTS 后 init、`go-example` 暂缓、`offline_models` 排除、`and list` / `--all --dry-run` 核对；验证：步骤与 design.md「Migration Plan」一致，命令可照抄执行
- [x] 9.6 检查 README 无“单 worktree 边界”等与新命令面冲突的旧表述；验证：全文搜索 `workspace`/`单 worktree`/`update all` 无残留错误说明

## Workflow follow-up

- 提交前按项目规范完成代码评审与 `openspec validate --strict`。
- 合并后在 `D:\code\andops\cli` 执行 `npm run build`，再按 README 迁移步骤登记 `D:\code` 项目。
- 归档本 change 时将 delta 合入 `openspec/specs/andops-cli/spec.md`；归档前不改主 spec。
- 迁移产生的项目侧 `.opencode/` 变更由用户自行提交；本 change 不执行 git commit/push。
