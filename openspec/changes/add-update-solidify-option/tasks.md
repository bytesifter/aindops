# Tasks

## 1. git 机械面（`cli/src/git.ts`，TDD 配对）

- [ ] 1.1 编写 `cli/test/solidify.test.mjs` 单元用例（真 git 仓 fixture，helpers.mjs `initGit` / `git`；无 git 环境经 `gitAvailable()` 显式 skip 并记因）：`branchCurrent` 主干判定（master / main / feature 分支 / detached HEAD 四态）、`solidifyCommit` 范围语义（staged + unstaged + untracked 全部入提交、`.gitignore` 忽略件排除）与提交信息模板（`chore(aindops): pre-update <源短SHA>` / `chore(aindops): update <CLI版本>`）；验证：`node --test test/solidify.test.mjs` 新用例先红
- [ ] 1.2 实现 `cli/src/git.ts`：`branchCurrent`（`branch --show-current`，输出空 = detached 视为非主干）、`solidifyCommit`（`add -A` + `commit -m`，带超时与 maxBuffer，风格同 `gitDirty`）、`pushCurrent`（推当前分支至 upstream；无 upstream 返回可警告的失败态）；`checkTargetDirty` 改签名接受检查面路径集（由调用方传入 AGENTS.md + 现存宿主装配面，design D5），`gitDirty` 保持通用；文件头注释「永不 commit/push」改写为固化档语义；验证：1.1 用例全绿 + `npm run build` rc=0

## 2. 参数面（`cli/src/args.ts`）

- [ ] 2.1 `cli/src/args.ts`：`ParsedArgs` 增 `solidify`（默认 true）与 `push`（默认 false）；`BOOL_FLAGS` 增 `--solidify` / `--no-solidify` / `--push`；`ALLOWED.update` 增三者（init 给出即 usage 错）；usage（:288-292）与 help（:315 附近）文案同步；验证：`cli/test/cli.test.mjs` 增参数解析断言（`--no-solidify` → solidify=false、`--push` → push=true、`init --push` 报 usage 错）绿

## 3. 命令流（`cli/src/commands.ts` + `cli/src/opencode.ts` 挂钩）

- [ ] 3.1 单项目 `aind update`：脏检查处改为固化决策——检查面扩齐（AGENTS.md + 现存宿主装配面，design D5）、预检预告文案（主干检出含「固化将提交检出上全部未提交内容（含在途改动）」组合语义提示，design D2）、确认后按 design D1 时序挂 pre-commit → `applyUpdate` → post-commit，降级矩阵按 design D8（非主干跳过 + 手工指引警告、pre-commit 失败 blocked、`--no-solidify` 回退现状、非 git 降级警告）；验证：§4 对应用例绿
- [ ] 3.2 `aind update --all`：逐项同 3.1 语义；汇总报告逐项「固化跳过（非主干）/ 已固化（commit 短SHA）/ push 结果」，stdout 与 `--json` 输出同步增字段；验证：§4 的 --all 用例绿 + dry-run JSON 含固化预告字段
- [ ] 3.3 `cli/src/opencode.ts`：`applyUpdate` 本体不改写面，核对返回值 `status` / `actions` / `warnings` 已承载命令层挂钩所需信息（缺则补类型不改行为）；验证：`npm run build` rc=0 + 现有 `test/opencode.test.mjs` 全绿

## 4. 固化端到端用例（`cli/test/solidify.test.mjs` 扩充，真 git 仓 + bare 远端 fixture）

- [ ] 4.1 master 检出双 commit：制造现场（改动 + untracked）后 update，断言 `git log` 恰新增两提交且顺序、前缀、源 SHA / CLI 版本占位正确，升级产物全部入后件；验证：该用例绿
- [ ] 4.2 无现场单 commit：干净 master 检出且 apply 有写入，断言只新增一个 `chore(aindops): update` 提交；验证：该用例绿
- [ ] 4.3 非 master 检出跳过：feature 分支检出制造现场后 update，断言零 commit、警告含手工提交指引、apply 结果正常；验证：该用例绿
- [ ] 4.4 `--no-solidify` 档：同 4.1 现场加 `--no-solidify`，断言零 commit 且出现现状警告文案；验证：该用例绿
- [ ] 4.5 `--push` 档：主干检出 + 本地 bare 远端作 upstream，断言 push 后远端 SHA 前进至 post-commit；无 upstream / push 失败时断言警告入输出且 update status 不变；验证：该用例绿
- [ ] 4.6 非 master `--push` 不推：feature 分支 + 可用远端 + `--push`，断言零 commit 且远端 SHA 不动、警告复述闸门；验证：该用例绿
- [ ] 4.7 `--all` 批量固化：登记两个项目（一 master 一非 master），断言 master 项固化、非 master 项入汇总跳过报告且 stdout 与 `--json` 字段一致；验证：该用例绿
- [ ] 4.8 新测试文件加入 `cli/package.json:16` test 串联清单；验证：`node --test test/solidify.test.mjs` 与全量 `npm test` 均绿

## 5. dist 重建、行为契约同步与集成回归

- [ ] 5.1 `cli/README.md` 行为契约同步（README 为行为契约权威，与实现冲突时以核对结论回改一方）：选项表（:69 附近增 `--solidify` / `--no-solidify` / `--push` 三行）、update 行为段（:90-112 增固化时序与降级矩阵要点）、安全边界段（:227「仅警告」与 :229「不提交、不推送」改写为固化档语义，明示组合语义与默认不 push）；验证：人工逐段核对三处与实现一致
- [ ] 5.2 `npm run build` 重建 `cli/dist/`（dist 只由 build 产出，不手改）；验证：构建 rc=0 且 `git status` 中 dist 变更均为重建产物
- [ ] 5.3 全量回归：`npm test`（build + 全部用例）rc=0；验证：贴输出 rc=0
- [ ] 5.4 冒烟：对真实登记表跑 `aind update --all --dry-run`（零写入），断言汇总含固化预告且非主干项（如有）入跳过报告；验证：dry-run 输出可见对应字段

## Workflow follow-up

- 归档走 `aind-feature-qualify` → `aind-feature-admit` 主链；台账 D-52 关闭交接归 admit 归档阶段复核。
- design D3 主干名闭集（master/main）与 D4 `--all --push` 批量授权口径如有复议，改一行常量 / 文案并回写 design 记因。
- 若实装发现 applyUpdate 写面与 design Context 所列全集有出入，以实现为准回写 design 与 README 契约。
