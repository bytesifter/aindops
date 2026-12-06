# Tasks

## 1. 入口根解析与默认值（`deploy/deploy.sh`）

- [ ] 1.1 新增单一 `resolve_aindops_home()`：`AINDOPS_HOME` > 旧名 `ANDOPS_HOME`（读时 stderr 告警一次）> `${HOME:-/root}/.aindops`；`andops_tmp_root()` 改为 `<home>/tmp/${NAMESPACE}`，删除 `andops` 字面量。验证：`env -u AINDOPS_HOME -u ANDOPS_HOME HOME=/root bash -c 'AM_LIB_ONLY=1 source deploy/deploy.sh; andops_tmp_root'` 输出 `/root/.aindops/tmp/aindops`；再以 `AINDOPS_HOME=/tmp/ah` 与仅 `ANDOPS_HOME=/tmp/legacy` 各跑一次，分别输出 `/tmp/ah/tmp/aindops` 与 `/tmp/legacy/tmp/aindops`（后者 stderr 含旧名告警），三条命令均 rc=0。
- [ ] 1.2 `compose_machine_env` 的机器缺省键从 `andops_home` 改为 `aindops_home`，使 Job env 注入 `AINDOPS_HOME`（值取 `norms/agents-defaults.yaml` 的 `/root/.aindops`）。验证：`MACHINE_ENV=/dev/null bash -c 'AM_LIB_ONLY=1 source deploy/deploy.sh; compose_machine_env' | grep -F 'name: AINDOPS_HOME, value: "/root/.aindops"'` 命中，且同一输出不再含 `name: ANDOPS_HOME`。
- [ ] 1.3 更新 `deploy/tests/entry-contract.test.sh` 的沙箱基座为新名 `AINDOPS_HOME`（含 `path18` 的 `tmp/aindops`），保留一条只设 `ANDOPS_HOME` 的兼容用例。验证：`bash deploy/tests/entry-contract.test.sh 2>&1 | tail -n 1` 输出 `fail=0`；`grep -c 'AINDOPS_HOME' deploy/tests/entry-contract.test.sh` 大于 0 且 `grep -c 'ANDOPS_HOME' deploy/tests/entry-contract.test.sh` 仍大于 0（兼容面未被删）。
- [ ] 1.4 在 `norms/flow/AGENTS-deploy.md` §五 增目标根默认值与兼容期条款：默认 `${HOME:-/root}/.aindops`；`AINDOPS_HOME` 可覆盖；旧名 `ANDOPS_HOME` 与旧根 `/root/.andops` 仅兼容读一个部署周期（带旧名 / 兼容标记）；同步文件尾 `最后更新` / `版本`（§六.2）。验证：`python skills/_shared/tests/check_norms.py .` rc=0 且 `grep -n 'AINDOPS_HOME' norms/flow/AGENTS-deploy.md` 命中 §五 条款，`tail -n 8 norms/flow/AGENTS-deploy.md | grep -c '最后更新\\|版本'` 输出 `2`。

## 2. 引擎目标机根字面量（`skills/_shared/worktree_inventory.py`）

- [ ] 2.1 新增 `TARGET_HOME_ROOT = "~/.aindops"`，`fetch_target_side` 的 repo / worktree 根与 `fetch_target_stashes` 的 repo 根均经该常量取根；删除两处 `~/.andops` 字面量与 docstring 的「旧根保留兼容」句（旧根解释改由 §五 兼容期条款承载）。验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q` 全绿；`grep -c '~/.andops' skills/_shared/worktree_inventory.py` 输出 `0`。
- [ ] 2.2 补一条根字面量单测：monkeypatch `_remote_read` 捕获脚本，断言 `fetch_target_side` / `fetch_target_stashes` 传给 ssh 的脚本含 `~/.aindops/repos/` 且不含 `~/.andops/repos/`。验证：`python -m pytest skills/_shared/tests/test_worktree_inventory.py -q -k target_root` 通过。
- [ ] 2.3 同步 `.dsh/skills/_shared/worktree_inventory.py` 镜像（按仓内 `local_copy_sync` 机制，不手改副本）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0，且 `cmp -s skills/_shared/worktree_inventory.py .dsh/skills/_shared/worktree_inventory.py && echo SAME` 输出 `SAME`。

## 3. 目标机存量收敛（机主授权的一次性迁移）

- [x] 3.0 机主授权（2026-12-06）：完整迁移到 `10.126.126.1`（115）；冻结窗口、基准树重建与 tmp 清理按 3.1 / 3.5 逐项确认后执行。验证 = 本任务与 design「Migration Plan」授权记录一致。

- [ ] 3.1 迁移前置重盘：冻结 andops / myagent / mynewapi 入口写动作，ssh 重列两根规模、三仓、`worktree list`、tmp 与用户级文件，与 D-47 基线逐项对账并写入迁移报告。验证：`ssh root@10.126.126.1 'du -sh /root/.andops /root/.aindops; find /root/.andops/repos -mindepth 1 -maxdepth 1 -type d; git -C /root/.andops/repos/andops.git worktree list; git -C /root/.aindops/repos/andops.git worktree list'` 输出与迁移报告基线表一致；差异项带因记录后才可继续。
- [ ] 3.2 全量备份两根：`tar` 到 `/root/aindops-home-backup-<ts>/old-root.tar` 与 `new-root.tar`，记录 `sha256` 与文件数；空间预检不够即停。验证：`ssh root@10.126.126.1 'cd /root/aindops-home-backup-<ts> && sha256sum -c SHA256SUMS && tar -tf old-root.tar | wc -l && tar -tf new-root.tar | wc -l'` rc=0，且行数与迁移报告记录一致。
- [ ] 3.3 预清理：经 `aind-feature-discard` 回收已合并 / stale 目标机树；把 `~/.andops/tmp/andops` 中需留存证据归档到 `~/.aindops/evidence/andops/`，其余按年龄门与 Job 认领检查清理；未过门或仍有认领的对象留原处并记因。验证：`ssh root@10.126.126.1 'du -sh /root/.andops/tmp/andops 2>/dev/null; ls /root/.aindops/evidence/andops 2>/dev/null | head; kubectl get jobs -A -o jsonpath="{range .items[*]}{.metadata.namespace}/{.metadata.name} {.status.active}{end}"'` 中无 Running Job 引用待清域，旧 tmp 体积下降或只剩带因保留项。
- [ ] 3.4 并仓：逐项目按 design D2 选保留仓（`master` 祖先关系择新，分叉即停交人），迁入缺失 heads 与 tags，迁出仓整仓归档不删。验证：`ssh root@10.126.126.1 'for r in andops myagent mynewapi; do echo "== $r"; git -C /root/.aindops/repos/$r.git for-each-ref --format="%(refname) %(objectname)" refs/heads refs/tags; done'` 输出三仓 heads / tags 与备份记录一致，且 `git -C /root/.aindops/repos/<repo>.git rev-parse master` 与迁移报告记录的保留尖端一致。
- [ ] 3.5 迁树与重建基准：在用 worktrees 移入新根后逐棵 `git worktree repair <新路径>`；`worktrees/andops/master` 按 design D3 在备份与机主确认后按 `origin/master` 重建，不原样搬脏态。验证：`ssh root@10.126.126.1 'for r in andops myagent mynewapi; do git -C /root/.aindops/repos/$r.git worktree list; done; git -C /root/.aindops/worktrees/andops/master status --porcelain -uall | wc -l'` 输出路径全部以 `/root/.aindops/` 开头、无 `/root/.andops/`，且基准树 `status` 行数为 `0`。
- [ ] 3.6 切别名：旧根剩余空壳移入备份目录后 `mkdir -p /root/.aindops/tmp/aindops` 并 `ln -s /root/.aindops /root/.andops`、`ln -s aindops /root/.aindops/tmp/andops`。验证：`ssh root@10.126.126.1 'readlink -f /root/.aindops/tmp/aindops; readlink -f /root/.andops; readlink -f /root/.andops/repos/andops.git; ls -ld /root/.andops'` 三条 `readlink` 均落在 `/root/.aindops` 内（`tmp/andops` 解析到 `/root/.aindops/tmp/aindops`），`ls -ld` 显示 symlink 而非目录。
- [ ] 3.7 迁移验收：在重建后的基准树执行入口只读面与一次性幂等烟测，三仓 / 用户级文件与备份清单对账，确认只剩一个物理根。验证：`ssh root@10.126.126.1 'cd /root/.aindops/worktrees/andops/master && bash deploy/deploy.sh check --json'` 输出 `{"overall":"pass"}`；再以一次性分支执行 `bash deploy/deploy.sh up --env test --branch migrate-smoke-<ts>` 与 `bash deploy/deploy.sh recycle --env test --branch migrate-smoke-<ts>`，两条 rc=0 且 `recycle` 复核 ns 消失；迁移报告逐项对账无未解释差异。

## 4. 回归与规范一致性

- [ ] 4.1 静态检查：`bash -n deploy/deploy.sh deploy/tests/entry-contract.test.sh` rc=0。验证：命令自身 rc=0。
- [ ] 4.2 规范与副本守卫：`python skills/_shared/tests/check_norms.py . && python skills/_shared/tests/check_skill_copy_sync.py && python skills/_shared/tests/test_product_name_residue.py`。验证：三条命令均 rc=0，`check_norms` 的 `errors=0`。
- [ ] 4.3 引擎回归：`python -m pytest skills/_shared/tests/test_worktree_inventory.py skills/_shared/tests/test_env_inventory_contract.py -q`。验证：0 failed；若环境契约测试因目标机不可达记 skip，skip 原因须与迁移窗口一致并写入迁移报告。

## Workflow follow-up

- 与 `fix-target-face-probe-path` 同一部署周期落地后，跑一轮 `aind-env-tidy`：目标机三面 `source=observed`，候选路径只出现新根；对照 `dev-notes/governance/20261128-223600/report.md` 的 100 条基线记录差异。
- 兼容窗口（一个部署周期）结束后，另起 change 移除 `~/.andops` symlink、旧名 `ANDOPS_HOME` 读取与 `tmp/andops` 别名；机器域脚本（`aind-machine-*` / floor guards / `common.sh`）的 `ANDOPS_HOME` 旧名同批收敛。
- 迁移报告落 `dev-notes/governance/<ts>/report.md`，归档时在本 change 的归档说明中引用；myagent / mynewapi 的入口升级单独登记，不并入本 change。
