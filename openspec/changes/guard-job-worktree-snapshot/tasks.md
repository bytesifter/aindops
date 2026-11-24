# Tasks

## 1. 共享快照物化与挂载（design D2 / D3）

- [x] 1.1 契约测试先行：在 `deploy/tests/entry-contract.test.sh` 追加组 (18)（不改既有组号），先落四条断言——① apply 体的 `work` 卷为 `emptyDir` 且新增 `/src` 卷 `readOnly: true` 指向 `_tree/<fp8>`；② apply 前 `_tree/<fp8>/tree.meta` 已存在且 `source` / `sha` / `fp8` / `created_at` 四键齐；③ 容器脚本 args 以 `cp -a /src/. /work/` 起首；④ 一次性域缺快照目录时 `die`「快照缺失」。验证：新增断言先在当前树上判红并留汇总（红行可指认）。
- [x] 1.2 实现路径派生单源：`andops_tmp_root`（`${ANDOPS_HOME:-/root/.andops}/tmp/andops`）、`job_domain_of <ns> <job>` 与 `tree_of_ns_fp8 <ns> <fp8>` 三支纯函数，替换 `job_submit`（`JOB_OUT`）、异步 unit/systest 与 static（经 `job_submit`）、`collect`（一次性域路径）、`runner_rc_of` 与 `sweep_orphans` / `gc_domain` 的根路径；同步 `job_run` 保留 `<job>` 形态（D6「同步路径不动」），只改经 `andops_tmp_root` 取根。验证：`bash -n deploy/deploy.sh` rc=0 且组 (9-b) / (11) 既有一次性域路径断言不回归；`grep -n 'tmp/andops' deploy/deploy.sh` 仅命中 `andops_tmp_root` 函数体内。
- [ ] 1.3 实现 `tree_snapshot_to <ns> <期望 fp8>`：pin `git -C "${REPO_ROOT}" rev-parse HEAD` → 若 `<tree>/tree.meta` 已存在且 `sha` 与 pin 一致则复用（不重物化），否则清目录后 `git archive` 流式 `tar -x` 到 `<tree>` → 以 `_fingerprint_compute`（`:371`）现算指纹比对、写入 `tree.meta`（键值行，与 `parallelism.txt` 同形 `:1310`）→ 再读一次 HEAD 与 pin 比对 → 条目数与 `git ls-tree -r --full-tree <sha>` 相等；任一不符即 `die` 且不产出句柄、不写认领行。验证：组 (18) ②③ 转绿；以截断桩（少拷文件）确认「快照不完整」判红；复用路径下 `created_at` 不变（幂等）。
- [ ] 1.4 `job_submit` 卷改造：`work` 由 `hostPath ${REPO_ROOT}`（`:850`）改为 `emptyDir: {}`，新增 `src` 卷 `hostPath` = `tree_of_ns_fp8` 结果且 `readOnly: true`，保留 `/out`（`:852`）与 `/root/.ssh`（`:854`）不变；四条提交路径的容器脚本 args 前缀统一加 `cp -a /src/. /work/ &&`（脚本本体零改动、仍以 `/work` 为源码树）。验证：组 (18) ①③ 绿；`grep -n 'path: ${REPO_ROOT}' deploy/deploy.sh` 零命中（`local_run` 文本不属 apply 体）。
- [x] 1.5 文档：`deploy/README.md` 载体描述改为「Job 以提交时 HEAD 快照为执行源（只读挂载 `/src`，运行前拷贝进 pod 内 `/work`）」；[禁止] 写成「挂载 worktree」。页脚只刷「最后更新」，`版本` 由同批 F-99 一次性提升（见 6.1）。验证：该行含「HEAD 快照」与 `/src`。

## 2. 提交前置：脏树与完整性（design D4）

- [ ] 2.1 契约测试先行：组 (18) 增三条——指纹面脏树（未提交改动落在排除段之外）提交即 `die` 并点名首个路径；同样脏树在 `ANDOPS_ALLOW_DIRTY=1` 下可提交（测试缝生效）；排除段内改动（如 `dev-notes/**/test-reports` 下的证据件）不触发 `die`。验证：三条先判红并留汇总。
- [ ] 2.2 实现脏树判据：`git -C "${REPO_ROOT}" status --porcelain -uall` 取路径，按 `fingerprint.excludes` 排除段过滤（经 `skills/_shared/worktree_merge_check` 的 `FINGERPRINT_EXCLUDES` / `load_fingerprint_excludes` 消费，[禁止] 入口另写排除面，纪律同 `:376`），过滤后非空即 `die`（含首个路径与「先固化再取」处置）；`ANDOPS_ALLOW_DIRTY=1` 为唯一旁路（测试缝，[禁止] 进生产路径）。验证：2.1 三条转绿，其余组不回归。
- [x] 2.3 实现完整性判据（`find "<tree>" -type f | wc -l` 与 HEAD 树条目数相等，D4；[禁止] 以关键文件存在性采样替代）；复用已有快照时同样复算。验证：截断桩判红且 stderr 点名「快照不完整」与两侧条目数。
- [x] 2.4 文档：`deploy/README.md`（`test --async` 行）补提交前置两事——「提交前物化共享 HEAD 快照并留 `tree.meta`（`fp8` / `sha`），同 (ns, 指纹) 只物化一份」「指纹面脏树拒提交（先固化再取）」。验证：该行含两处口径。

## 3. 收证三合一与快照清理（design D5 / D6）

- [ ] 3.1 契约测试先行：组 (11) 增三档断言——`tree.meta` 缺失即拒收；`tree.meta` 的 `fp8` 与句柄不符即拒收；当前树指纹与句柄不符即拒收且文案含两侧指纹与快照 `sha`；三档失败后快照目录、一次性域与认领行（`.handle`）仍在。同步为 (11) 既有夹具补 `tree.meta`（与真实提交形态一致），[禁止] 改既有断言期望值。验证：新增三档先判红，既有 (11-a)～(11-d) 仍绿。
- [ ] 3.2 实现 collect 三档判据与文案（`deploy/deploy.sh:1176-1266`）：读 `<tree>/tree.meta` → 与句柄 `fp8` 比对 → 保留 `:1216-1217` 的当前树指纹检查（文案改为「执行树已固定为快照，当前树已漂移」并点名两侧）；三档均在摘认领行（`:1249`）与清域（`:1254`）之前失败。**无兼容窗口（design Q5）**：`tree.meta` 缺失一律拒收——包括旧入口版本提交的在途 Job，文案 [必须] 点名「本 Job 由旧入口版本提交（无快照身份）：[禁止] 收证；请 `recycle --ns <ns>` 清域后按本轮入口重新提交（合法路径要求收证先于合并，跨版本存活视为弃单 / 调试遗留）」。验证：3.1 三档转绿；(11) 全组不回归；对「无 `tree.meta` 的旧形态 Job」桩须判红且 stderr 含上述处置句。
- [ ] 3.3 实现按引用清理：collect 摘完认领行后，若 ns 内已无 `.handle` 认领行引用该 `fp8` 即 `rm -rf _tree/<fp8>`；`job_run`（同步）完成后同款判定；`sweep_orphans`（`:954-973`）扩展为同时清扫 `_tree/*`——只清「年龄 ≥ `JOB_TTL` 且无认领行引用」的目录，并在注释写明年龄门的理由（避免误删另一进程在跑 Job 的源树）。验证：契约断言覆盖「无引用即清」与「有在途引用不清理」两条；组 (9) / (13) 不回归。
- [ ] 3.4 文档：`deploy/README.md:27`（collect 行）改写为三合一 + 漂移处置（拒收、域与快照保留、恢复树到快照 sha 后可重收）+ 快照按引用清理；`:32` 契约测试覆盖补组 (18) 与用例数变化。验证：两处命中且计数与实测一致。

## 4. 规范修订（design D8）

- [x] 4.1 `./norms/AGENTS-deploy.md` §三：`test` 与 `test --async` 条增「shared-runner Job [必须] 以提交时 HEAD 树快照为执行源，[禁止] 直接挂实时工作树；同 (ns, 指纹) 只物化一份；快照身份随一次性域留痕」；`test --collect` 条改写为三合一并写漂移处置。验证：`grep -n "执行树" ./norms/AGENTS-deploy.md` 命中新增义务句，且 `python skills/_shared/tests/check_norms.py .` rc=0。
- [x] 4.2 同文件 §五：一次性域条目增**唯一有界例外**（入口为测试 Job 物化的共享执行树快照：路径固定 `tmp/andops/<ns>/_tree/<fp8>/`、按 (ns, HEAD) 共享、随本域清理（无引用即清 / 年龄门清扫 / ns 回收）、[禁止] 供人使用、[禁止] 扩为通用代码副本或长期沙箱；其余「代码副本 / 验证装置」禁令不变）；§八 集群一次性负载条补「（含其执行树快照）」。验证：例外条款含全部四条限定；`check_norms.py .` rc=0。
- [x] 4.3 页脚「最后更新」刷为实施日、版本递增（`AGENTS.md` §六.2）；复跑 `python skills/_shared/tests/check_contracts.py` 与 `python skills/_shared/tests/check_skill_contracts.py`。验证：三支 checker 全 rc=0，且 §五 / §八 既有义务句逐条仍在。

## 5. 集成验证与回归（design D9）

- [x] 5.1 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh`（等同 `deploy/project.yaml:45-48` 的 shell-syntax 声明命令）。验证：rc=0。
- [x] 5.2 目标机跑 `bash deploy/tests/entry-contract.test.sh`：组 (18) 与既有组全绿。实测 `pass=294 fail=0 skip=0`（组 (18) 12 条全绿；目标机 101，指纹 `c7ac2cd9…`；含目标机链总耗时约 4 分钟，快照增时另见 5.5）。`<!-- window -->`
- [ ] 5.3 G1 复现回归（目标机真集群）：`test --async --layer unit --branch <迭代分支>` 提交后，在 Job 运行期把目标机工作树 `git reset --hard <另一 sha>`；Job 须正常跑到终态（不再读撕裂树）、`wait --job <句柄>` 返回终态；`test --collect --job <句柄>` 须因判据三拒收并点名两侧指纹与快照 `sha`；把工作树恢复为 `tree.meta` 的 `sha` 后重收，`summary.json` 的 `code_fingerprint` 须与提交时同值（全 64 位值一并记录）。`<!-- window -->`
- [ ] 5.4 目标机全层回归：`test --layer unit --branch <迭代分支>`（andops / cli）与 `test --layer static`，证据落 `dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/latest/`，同轮各份证据的 `code_fingerprint` 同值。`<!-- window -->`
- [ ] 5.5 成本实测（目标机）：首次物化耗时、每 Job `cp -a` 耗时、宿主磁盘增量（每 (ns, HEAD) 一份，与本仓 HEAD 树 6388 条 / 约 33.7 MB 对照）；超 design Q3 上限则记录并提请裁决（不擅自改方案）。`<!-- window -->`
- [x] 5.6 守卫复跑：`python skills/_shared/tests/check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_issue_ledger.py`。验证：全部 rc=0。

## 6. 交接（跨域 / 窗口）

- [ ] 6.1 同批同文件协调：与 `fix-entry-contract-dup-assertions`（组 (9)/(13) 断言）、`pin-contract-test17-evidence-sandbox`（组 (17) 沙箱钉入）、`document-async-verbs-and-ns-derivation`（`deploy/README.md:34-38`）共享 `deploy/tests/entry-contract.test.sh` 与 `deploy/README.md`——本 change 只追加组 (18) 与四处文档行（`:26` / `:27` / `:32` / `:42`），[禁止] 改既有断言期望值 / 重编号；页脚 `版本` 不在本 change 递增（由 F-99 一次性提升）。验证：四份 diff 的改动区间互不覆盖，冲突逐条记入交接记录。`<!-- cross-domain -->`
- [x] 6.2 skill 侧收证处置口径：`./skills/and-feature-qualify/references/verify-standards.md` §7.1 与 `./skills/and-feature-admit/references/integration-standards.md` §8.3 补一句「collect 因执行树漂移拒收 → 恢复 / 重跑，判定仍只读 `summary.json`，不以 `wait` 退出码作结论」；[禁止] 复述 `./norms/AGENTS-deploy.md` 判据正文（指针引用）。验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0。`<!-- cross-domain -->`

## Workflow follow-up

- 合并后由 master 侧 T2（`./skills/and-feature-admit/references/integration-standards.md` §八）产出集成证据时复核本 change 的 e2e 证据面（T2 的 Job 经同一提交底座自动获快照）。`<!-- window -->`
- 归档阶段由 `and-feature-admit` 按承接反查关闭台账 F-59（依据 = change + merge SHA + 归档路径 + 关闭日），[禁止] 在本 change 内直改台账状态列。`<!-- cross-domain -->`
- design 的 Q1 / Q2 / Q5 / Q6 裁决若改变输入面或覆盖范围，回改本 change 工件或另立 change；Q3 超限则退回「每 Job 独立快照」或另案立互斥租约 change。
