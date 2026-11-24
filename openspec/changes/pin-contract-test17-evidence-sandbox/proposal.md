# Proposal

## Why

入口契约测试的组 (17)（同名 Job 拒复用契约）在当前树上判据不可复核：目标机 master 集成验证（T2）e2e 层连续两轮整包 `fail`，唯一的失败步就是它（`dev-notes/governance/20261121-104500/evidence/e2e/summary.json` 与 `dev-notes/governance/20261123-213046/evidence/e2e/summary.json` 同值：`status=fail`、`reason=演练步失败：entry-contract`），套件自身汇总为 `pass=230 fail=7 skip=0`。

根因是**证据面失供**，不是契约实现错误：测试脚本顶部把契约证据面钉进一次性沙箱（`deploy/tests/entry-contract.test.sh:57-60`，`SANDBOX="${WORK}/ev-root"`、`export EV_ROOT="${SANDBOX}" EV_LATEST=latest`），但目标机链入口处的主 shell `unset EV_ROOT EV_LATEST`（`:1096-1098`）把这份基座拆掉且不再复位；组 (17) 的调用面（`run_test_async17`，`:1291-1294`）与同步用例（`:1316-1320`）都没有重新钉入。于是入口 `evidence_root`（`deploy/deploy.sh:342-368`）面对合成分支 `contract-<epoch>`（测试脚本 `:46`）既无迭代目录、又无显式双段，走「回落收容已退役」fail-closed 拒跑（文案 `deploy/deploy.sh:364`），`verb_test` 随即 `die`（`:1173`）。

同一缺陷还有第二面危害：场景全部在提交前被拒跑，使组 (17) 的 4 条断言以「拒跑」侥幸通过（(17-a) 非零退出、(17-a) 未再提交、(17-b) 非零退出、(17-d) 非零退出），组内 11 条断言里只有 7 条如实报红——即断言面存在**假绿**，即使以后偶然转绿也无法区分「契约成立」与「根本没跑到被测分支」。

现在处理是因为本迭代（`2026.11.24-entry-contract-convergence`）已把该行派发为 F-131，且同树的 F-162 只覆盖另一侧（断言期望与入口实现漂移）；此缺陷不修则 T2 每轮必红、delivery 档证据面不可用。

## What Changes

- 纠正基座生命周期：把目标机链入口的主 shell `unset EV_ROOT EV_LATEST`（`:1096-1098`）改为对目标机链**逐条入口调用**的 `env -u EV_ROOT -u EV_LATEST`（(6)/(6d-a)/(6d-b)/(6i) 四条 `test` 调用），与同文件既有正例 (6n)（`:878-887`，注释明写「[禁止] 主 shell unset——会拆掉其后离线用例的沙箱基座」）同构；目标机链的子进程语义逐条等价，离线组的沙箱基座恢复全程在位。
- 组 (17) 显式钉入：`run_test_async17` 与 (17-e) 同步调用经 `env EV_ROOT="${SANDBOX}" EV_LATEST=latest` 显式钉双段，使该组证据面不依赖顶部 `export` 的执行位置与组内顺序。
- 补假绿互斥守卫：对组 (17) 每条「非零退出」断言配对「stderr 不含拒跑文案」的互斥断言（拒跑文案闭集 = `缺迭代目录` / `迭代目录解析失败`，权威位置 `deploy/deploy.sh:364` / `:1173`），并前置沙箱自证断言；守卫 [必须] 先于修复落地并确认在缺陷树上为红（红/绿判别按本文件既有 `:1288-1289` 体例）。
- 复跑记录：目标机（kubectl 可用）上复跑套件并要求 `fail=0`；本机（无 kubectl）不构成有效复现环境，见 `design.md` P6。

非目标（边界）：不改入口实现 `deploy/deploy.sh`（拒跑行为本身是正确的 fail-closed）；不改组 (17) 断言的语义期望（文案集合 / 处置指向 / 句柄格式 = F-162 承接 `fix-entry-contract-dup-assertions`）；不动 F-46 的 e2e 契约步 `env -u` 形态（`deploy/deploy.sh:1388-1391`，其源码形态守卫 (15-b) [必须] 保持绿）。

## Capabilities

### New Capabilities

无。本 change 只改测试脚本内部的证据面钉入与断言守卫，不引入新的系统行为。

### Modified Capabilities

无。本仓变更工作台不设 specs（`./AGENTS.md` §六.9），本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`；本 change 不改变任何 spec 级行为声明（入口拒跑语义、`evidence_root` 双段优先语义均保持现状）。

## Impact

- 受影响文件：`deploy/tests/entry-contract.test.sh`（基座段 `:56-60`、目标机链入口 `:1096-1098` 与其内四条 `test` 调用、组 (17) `:1283-1320`）；`deploy/README.md:32`（契约测试覆盖描述补组 (17) 与沙箱钉入口径）。
- 不受影响：`deploy/deploy.sh`（入口语义零改动）、`cli/`、`norms/`、`skills/`、`dev-notes/`（本 change 不落新持久证据）。
- 门禁面：T2 e2e 步（`deploy/deploy.sh:1385-1392`）的 entry-contract 步不再因组 (17) 失供而恒红；该组作为「同名 Job 拒复用」契约的入口侧自证面重新可复核。
- 关联台账行：F-131（本条）、F-162（断言漂移侧，同树另 change）、F-46（e2e 契约步证据面隔离，已关闭）、F-60（同名句柄探测实现，已关闭）。
