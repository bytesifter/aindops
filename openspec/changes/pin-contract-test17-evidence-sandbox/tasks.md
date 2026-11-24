# Tasks

## 1. 假绿守卫（测试先行）

- [x] 1.1 编写组 (17) 假绿守卫测试断言 7 条，编号 (17-f)～(17-h)：沙箱自证 1 条（`EV_ROOT` 与 `EV_LATEST` 均非空，置于组头、首个场景调用之前）；拒跑文案互斥 5 条（(17-a)/(17-b)/(17-d)/(17-e) 各一条、(17-c) 正例一条，判据 = `grep -q -e '缺迭代目录' -e '迭代目录解析失败' "${N17_ERR}"` 取反）；主 shell 拆基座源码形态守卫 1 条（`grep -nE '^\s+unset EV_ROOT EV_LATEST' "${BASH_SOURCE[0]}"` 零命中）。互斥断言 [必须] 紧跟各自场景调用、在 `reset_lib` 与下一次调用之前（`N17_ERR` 为逐场景覆写的同一文件，`deploy/tests/entry-contract.test.sh:1290`）。验证：`grep -nE '\(17-[f-h]\)' deploy/tests/entry-contract.test.sh` 逐条命中，且每条的判据与 `design.md` P3 列出的四件一一对应（自证 / 互斥 / 顺序纪律 / 形态）。
- [ ] 1.2 在缺陷树上确认守卫全部判红并留汇总。验证：在 kubectl 可用、`deploy/envs/test.env` 可达的目标机迭代工作树内执行 `bash deploy/tests/entry-contract.test.sh`，汇总 [必须] 为 `pass=230 fail=14 skip=0`（既有 7 红 + 新增 7 红），且新增互斥断言的失败原因可见 `缺迭代目录` 字样；若新增断言有任一条未红，则该守卫不成立，回到 1.1 修正判据。**计数口径**：本数只在「本条单独落地、F-162 尚未改 17 系断言」的时刻成立；同批 F-162（`fix-entry-contract-dup-assertions`）会改写 / 新增同组断言，其后复跑 [必须] 以套件实测汇总为准，不以此数为验收断点。`<!-- window -->`

## 2. 证据面钉入（实现）

- [x] 2.1 实现沙箱基座生命周期纠正：删除 `deploy/tests/entry-contract.test.sh:1098` 的主 shell `unset EV_ROOT EV_LATEST`，对四条受该块管辖的入口调用（`:1137` (6) e2e、`:1154` (6d-a) static、`:1164` (6d-b) static、`:1177` (6i) e2e）逐一加 `env -u EV_ROOT -u EV_LATEST` 前缀；同步改写 `:1096-1097` 注释为「逐调用摘除，[禁止] 主 shell unset——会拆掉其后离线用例的沙箱基座（(6n) `:882-883` 同纪律）」。验证：`grep -c 'env -u EV_ROOT -u EV_LATEST' deploy/tests/entry-contract.test.sh` ≥ 5（新增 4 处 + 既有 (6n) 1 处），且 `grep -nE '^\s+unset EV_ROOT EV_LATEST' deploy/tests/entry-contract.test.sh` 零命中。
- [x] 2.2 实现组 (17) 双段显式钉入：`run_test_async17`（`deploy/tests/entry-contract.test.sh:1291-1294`）与 (17-e) 同步调用（`:1316-1320`）经 `env EV_ROOT="${SANDBOX}" EV_LATEST=latest` 钉入，不依赖 `:60` 顶部 `export` 的执行位置；组头 `:1284-1289` 的红/绿判别注释补记「钉入前该组全部场景在入口解析阶段拒跑，(17-a)/(17-b)/(17-d) 的非零退出以拒跑侥幸通过」这一事实。验证：`sed -n '1283,1330p' deploy/tests/entry-contract.test.sh` 可见两处双段钉入且无裸调用；运行时转绿由 2.3 承接。
- [ ] 2.3 转绿确认：目标机复跑套件，既有 7 红与新增 7 条守卫断言 [必须] 全部转绿。验证：套件汇总 [必须] 为 `pass=244 fail=0 skip=0`（237 条基线 + 7 条新增）；(17-a)～(17-e) 11 条断言无 FAIL 行。**计数口径**：同上（本数只在 F-162 落地前成立；F-162 落地后按套件实测汇总验收）。`<!-- window -->`

## 3. 文档同步

- [x] 3.1 更新文档 `deploy/README.md:32` 的契约测试覆盖描述：补「同名 Job 拒复用（组 (17)）」与「契约沙箱经测试自身显式钉入、拒跑文案互斥守卫」两项口径，并记用例数变化（237 → 244、组内 11 → 18）；若与既有句式冲突取最小改动，[禁止] 复述 `norms/` 规则正文。页脚 [必须] 只刷「最后更新」（`:57`），`版本` 保持 1.4 不动——1.5 由同批 F-99 的 change一次性提升（三 change 同改此文件，版本号只由一处推进）。验证：`grep -n '组 (17)' deploy/README.md` 命中，且该行描述的断言条数与 `sed -n '1283,1330p' deploy/tests/entry-contract.test.sh` 的断言清单逐项对齐（人工对照一次）；`git diff deploy/README.md` 的页脚 hunk 不含 `版本` 行。

## 4. 集成核对（窗口外依赖）

- [ ] 4.1 迭代内 e2e 证据核对：在迭代工作树内经入口 `test --layer e2e --env test --branch feature/entry-contract-convergence` 驱动（契约套件由该步以 `env -u` 形态反向调用，`deploy/deploy.sh:1388-1391`）。验证：`dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/latest/e2e/summary.json` 的 `status` = `pass`、`reason` 为空，并在核对记录中写出执行机、`kubectl` 可用性、`code_fingerprint` 三项环境事实（无 kubectl 的执行结果不作验收依据，见 `design.md` P6）。`<!-- window -->`
- [ ] 4.2 残余差交接（条件任务）：若 2.3 或 4.1 仍有非零红，按「不得在本 change 扩大改动面」纪律逐条记因，交本轮 F-162 承接 change（`fix-entry-contract-dup-assertions`）的断言对拍面，登记走台账通道；[禁止] 在本 change 内改 (17) 既有断言的期望值或改入口实现。验证：残余差逐条有承接记录（台账行或该 change 的工件引用），且本 change 的改动面仍限于 `deploy/tests/entry-contract.test.sh` 与 `deploy/README.md`。`<!-- cross-domain -->`
