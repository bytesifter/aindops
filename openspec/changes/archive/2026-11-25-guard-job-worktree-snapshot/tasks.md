# Tasks

## 1. 共享快照物化与挂载（design D2 / D3）

- [x] 1.1 契约测试先行：在 `deploy/tests/entry-contract.test.sh` 追加组 (18)（不改既有组号），先落四条断言——① apply 体的 `work` 卷为 `emptyDir` 且新增 `/src` 卷 `readOnly: true` 指向 `_tree/<fp8>`；② apply 前 `_tree/<fp8>/tree.meta` 已存在且 `source` / `sha` / `fp8` / `created_at` 四键齐；③ 容器脚本 args 以 `cp -a /src/. /work/` 起首；④ 一次性域缺快照目录时 `die`「快照缺失」。验证：新增断言先在当前树上判红并留汇总（红行可指认）。
- [x] 1.2 实现路径派生单源：`andops_tmp_root`（`${ANDOPS_HOME:-/root/.andops}/tmp/andops`）、`job_domain_of <ns> <job>` 与 `tree_of_ns_fp8 <ns> <fp8>` 三支纯函数，替换 `job_submit`（`JOB_OUT`）、异步 unit/systest 与 static（经 `job_submit`）、`collect`（一次性域路径）、`runner_rc_of` 与 `sweep_orphans` / `gc_domain` 的根路径；同步 `job_run` 保留 `<job>` 形态（D6「同步路径不动」），只改经 `andops_tmp_root` 取根。验证：`bash -n deploy/deploy.sh` rc=0 且组 (9-b) / (11) 既有一次性域路径断言不回归；`grep -n 'tmp/andops' deploy/deploy.sh` 仅命中 `andops_tmp_root` 函数体内。
- [x] 1.3 实现 `tree_snapshot_to <ns> <期望 fp8>`：pin `git -C "${REPO_ROOT}" rev-parse HEAD` → 若 `<tree>/tree.meta` 已存在且 `sha` 与 pin 一致则复用（不重物化），否则清目录后 `git archive` 流式 `tar -x` 到 `<tree>` → 以 `_fingerprint_compute` 现算指纹比对、写入 `tree.meta`（键值行）→ 再读一次 HEAD 与 pin 比对 → 条目数与 `git ls-tree -r --full-tree <sha>` 相等；任一不符即 `die` 且不产出句柄、不写认领行。验证：目标机组 (18) ②③ 绿；`18-h` 截断桩判红并点名条目数；`18-i` 复用路径 `created_at` 不变（幂等）。
- [x] 1.4 `job_submit` 卷改造：`work` 由 `hostPath ${REPO_ROOT}` 改为 `emptyDir: {}`，新增 `src` 卷 `hostPath` = `tree_of_ns_fp8` 结果且 `readOnly: true`，保留 `/out` 与 `/root/.ssh` 不变；四条提交路径的容器脚本 args 前缀统一加 `cp -a /src/. /work/ &&`（脚本本体零改动、仍以 `/work` 为源码树）。验证：组 (18) ①③ 绿；`grep -n 'path: ${REPO_ROOT}' deploy/deploy.sh` 零命中（实测 0）。
- [x] 1.5 文档：`deploy/README.md` 载体描述改为「Job 以提交时 HEAD 快照为执行源（只读挂载 `/src`，运行前拷贝进 pod 内 `/work`）」；[禁止] 写成「挂载 worktree」。页脚只刷「最后更新」，`版本` 由同批 F-99 一次性提升（见 6.1）。验证：该行含「HEAD 快照」与 `/src`。

## 2. 提交前置：脏树与完整性（design D4）

- [x] 2.1 契约测试先行：组 (18) 增三条——指纹面脏树（未提交改动落在排除段之外）提交即 `die` 并点名首个路径；同样脏树在 `ANDOPS_ALLOW_DIRTY=1` 下可提交（测试缝生效）；排除段内改动（如 `dev-notes/**/test-reports` 下的证据件）不触发 `die`。验证：目标机 `18-e` / `18-f` / `18-g` 三档绿；夹具为测试自造自删的受控脏文件，不依赖调用方工作树是否脏；缺 `dirty_guard` 的旧入口上 `18-e` 的「rc≠0」断言必红（负例语义可判）。
- [x] 2.2 实现脏树判据：`git -C "${REPO_ROOT}" status --porcelain -uall` 取路径，按 `fingerprint.excludes` 排除段过滤（经 `skills/_shared/worktree_merge_check` 的 `FINGERPRINT_EXCLUDES` / `load_fingerprint_excludes` 消费，[禁止] 入口另写排除面），过滤后非空即 `die`（含首个路径与「先固化再取」处置）；`ANDOPS_ALLOW_DIRTY=1` 为唯一旁路（测试缝，[禁止] 进生产路径）。验证：2.1 三条绿，其余组不回归（目标机套件 `pass=294 fail=0`）。
- [x] 2.3 实现完整性判据（`find "<tree>" -type f | wc -l` 与 HEAD 树条目数相等，D4；[禁止] 以关键文件存在性采样替代）；复用已有快照时同样复算。验证：截断桩判红且 stderr 点名「快照不完整」与两侧条目数。
- [x] 2.4 文档：`deploy/README.md`（`test --async` 行）补提交前置两事——「提交前物化共享 HEAD 快照并留 `tree.meta`（`fp8` / `sha`），同 (ns, 指纹) 只物化一份」「指纹面脏树拒提交（先固化再取）」。验证：该行含两处口径。

## 3. 收证三合一与快照清理（design D5 / D6）

- [x] 3.1 契约测试先行：组 (11) 增三档断言——`tree.meta` 缺失即拒收；`tree.meta` 的 `fp8` 与句柄不符即拒收；当前树指纹与句柄不符即拒收且文案含两侧指纹与快照 `sha`；三档失败后快照目录、一次性域与认领行（`.handle`）仍在。同步为 (11) 既有夹具补真实快照（与真实提交形态一致，[禁止] 改既有断言期望值）。验证：目标机 `11-h` / `11-i` / `11-f` 三档绿（含保留断言）；另有 `11-j` 完整性、`11-k` 在途引用两档。
- [x] 3.2 实现 collect 三档判据与文案：读 `<tree>/tree.meta` → 与句柄 `fp8` 比对 → 保留当前树指纹检查（文案改为「执行树已固定为快照，当前树已漂移」并点名两侧与快照 `sha`）；另增判据二「以 `sha` 复算快照条目数」。三档均在摘认领行与清域之前失败。**无兼容窗口（design Q5）**：`tree.meta` 缺失一律拒收，文案点名旧入口版本与 `recycle --ns` 处置。验证：`11-h` / `11-i` / `11-f` 与 `11-j` 绿；(11) 全组不回归。
- [x] 3.3 实现按引用清理：collect 摘完认领行后，若证据面内已无 `.handle` 认领行引用该 `fp8` 即 `rm -rf _tree/<fp8>`；同步 `test` 收尾（verb 尾部，覆盖全部 `job_run` 完成后）同款判定；`sweep_orphans` 扩展为同时清扫 `_tree/*`——只清「年龄 ≥ `JOB_TTL` 且无认领行引用」的目录（注释写明年龄门理由）。验证：目标机 `11-a`（无引用即清）、`11-k`（有在途引用保留）绿；组 (9) / (13) 不回归；G1 两次 collect 后快照清理日志实测。
- [x] 3.4 文档：`deploy/README.md`（collect 行）改写为三合一 + 漂移处置（拒收、域与快照保留、恢复树到快照 sha 后可重收）+ 快照按引用清理；契约测试覆盖补组 (18) 与用例数变化。验证：两处命中且计数与实测一致（组 (18) 12 条；整套件 `pass=294 fail=0 skip=0`）。

## 4. 规范修订（design D8）

- [x] 4.1 `./norms/AGENTS-deploy.md` §三：`test` 与 `test --async` 条增「shared-runner Job [必须] 以提交时 HEAD 树快照为执行源，[禁止] 直接挂实时工作树；同 (ns, 指纹) 只物化一份；快照身份随一次性域留痕」；`test --collect` 条改写为三合一并写漂移处置。验证：`grep -n "执行树" ./norms/AGENTS-deploy.md` 命中新增义务句，且 `python skills/_shared/tests/check_norms.py .` rc=0。
- [x] 4.2 同文件 §五：一次性域条目增**唯一有界例外**（入口为测试 Job 物化的共享执行树快照：路径固定 `tmp/andops/<ns>/_tree/<fp8>/`、按 (ns, HEAD) 共享、随本域清理（无引用即清 / 年龄门清扫 / ns 回收）、[禁止] 供人使用、[禁止] 扩为通用代码副本或长期沙箱；其余「代码副本 / 验证装置」禁令不变）；§八 集群一次性负载条补「（含其执行树快照）」。验证：例外条款含全部四条限定；`check_norms.py .` rc=0。
- [x] 4.3 页脚「最后更新」刷为实施日、版本递增（`AGENTS.md` §六.2）；复跑 `python skills/_shared/tests/check_contracts.py` 与 `python skills/_shared/tests/check_skill_contracts.py`。验证：三支 checker 全 rc=0，且 §五 / §八 既有义务句逐条仍在。

## 5. 集成验证与回归（design D9）

- [x] 5.1 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh`（等同 `deploy/project.yaml:45-48` 的 shell-syntax 声明命令）。验证：rc=0。
- [x] 5.2 目标机跑 `bash deploy/tests/entry-contract.test.sh`：组 (18) 与既有组全绿。实测 `pass=294 fail=0 skip=0`（运行树 ecd43a9b；组 (18) 12 条全绿；含目标机链总耗时约 4 分钟；最终树证据面指纹 `bc20f458…`；快照增时另见 5.5）。`<!-- window -->`
- [x] 5.3 G1 复现回归（目标机真集群）：提交 `andops-unit-andops-bc20f458` 后把工作树 `git reset --hard 8bba241c`（并恢复同版本入口与迭代目录用于 collect）。Job 正常到终态（`Complete`，域内 `runner rc=0`，`wait` 返回终态）；`test --collect` 因判据三拒收并点名两侧指纹（`bc20f458` / `c2515c60`）与快照 `sha 86ccaa4f23a7…`；把工作树恢复到 `86ccaa4f` 后重收成功，`summary.json` 的 `code_fingerprint` = `bc20f458cd8cbddcde138410c277aca6b020fcf45ba7fa1319d8fc8715273459`（与提交时同值）。**注**：随后 merge master（ledger 事件文件计入指纹）使最终码指纹变为 `4409ebe4…`，G1 行为面不受影响；最终树 unit/static/e2e 证据见 5.4。`<!-- window -->`
- [x] 5.4 目标机全层回归：`test --layer unit`（andops / cli）与 `test --layer static`，证据落 `dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/latest/`。实测 unit/andops `pass`（672 例）、unit/cli `pass`（117 例，2 skip）、static `shell-syntax rc=0`、e2e `pass`；同轮各份证据 `code_fingerprint` 同值 `4409ebe4…`（目标机 101，最终合并树 `dae5887f`）。`<!-- window -->`
- [x] 5.5 成本实测（目标机）：首次物化 `1642 ms`；每 Job `cp -a` 约 `499 ms`；宿主磁盘增量 `du -sh` = `50M`（HEAD 树 6413 条 + `tree.meta` 1 件；与本仓原估 6388 条 / 33.7 MB 对照，随树增长）。未设 Q3 硬上限，记录供裁决。`<!-- window -->`
- [x] 5.6 守卫复跑：`python skills/_shared/tests/check_norms.py .` / `check_contracts.py` / `check_skill_contracts.py` / `check_issue_ledger.py`。验证：全部 rc=0。

## 6. 交接（跨域 / 窗口）

- [x] 6.1 同批同文件协调：与 `fix-entry-contract-dup-assertions`（组 (9)/(13) 断言）、`pin-contract-test17-evidence-sandbox`（组 (17) 沙箱钉入）、`document-async-verbs-and-ns-derivation`（`deploy/README.md` 派生口径小节）共享 `deploy/tests/entry-contract.test.sh` 与 `deploy/README.md`——本 change 只追加组 (18) 与四处文档行（载体 / `test --async` / collect / 覆盖计数），[禁止] 改既有断言期望值 / 重编号；页脚 `版本` 不在本 change 递增（由 F-99 一次性提升）。验证：四份 diff 的改动区间互不覆盖，冲突逐条记入交接记录。`<!-- cross-domain -->`
  - 交接记录（2026-11-24）：组 (17) 由 F-131/F-162 维护，本 change 未改其断言；F-99 的「ns 派生与 `--branch` 缺省」节未被改动；F-89 的 `prune` 行未被改动；README 页脚 `版本 1.5` 由 F-99 单点推进。实际未发生 hunk 冲突。原 F-59 新增小节已删除，改为四处行内口径，避免与 norms 正文重复。
- [x] 6.2 skill 侧收证处置口径：`./skills/and-feature-qualify/references/verify-standards.md` §7.1 与 `./skills/and-feature-admit/references/integration-standards.md` §8.3 补一句「collect 因执行树漂移拒收 → 恢复 / 重跑，判定仍只读 `summary.json`，不以 `wait` 退出码作结论」；[禁止] 复述 `./norms/AGENTS-deploy.md` 判据正文（指针引用）。验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0。`<!-- cross-domain -->`

## Workflow follow-up

- 合并后由 master 侧 T2（`./skills/and-feature-admit/references/integration-standards.md` §八）产出集成证据时复核本 change 的 e2e 证据面（T2 的 Job 经同一提交底座自动获快照）。`<!-- window -->`
- 归档阶段由 `and-feature-admit` 按承接反查关闭台账 F-59（依据 = change + merge SHA + 归档路径 + 关闭日），[禁止] 在本 change 内直改台账状态列。`<!-- cross-domain -->`
- design 的 Q1 / Q2 / Q5 / Q6 裁决若改变输入面或覆盖范围，回改本 change 工件或另立 change；Q3 超限则退回「每 Job 独立快照」或另案立互斥租约 change。
