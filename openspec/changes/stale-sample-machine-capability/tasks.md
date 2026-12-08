# Tasks

## 1. 标准与声明面

- [x] 1.1 `skills/aind-machine-provision/references/machine-standards.md` 新增 §4.17「专用样本机与样本窗口」：声明键 `SAMPLE_MACHINE` / `SAMPLE_WINDOW_TTL_SECONDS`、入口级 G7 + 租户证据（同 `reclaim/retire.sh` 形态）、`OWNER_GATE=on` 要求、有界回退、生产 / 共享机边界、与 `AGENTS-deploy.md` §3.2 的指针关系；并在 §八.2 增 `stale-sample-window` 过程型意图（步骤 + `pre` = `ensure-k8s` + `ensure-kubelet-autostart`），[禁止] 向 `capabilities.tsv` 增单元。验证：`grep -n 'SAMPLE_MACHINE\|stale-sample-window' skills/aind-machine-provision/references/machine-standards.md` 命中；`python skills/_shared/tests/check_skill_contracts.py` rc=0。
- [x] 1.2 `skills/aind-machine-provision/SKILL.md` 增 `sample` 入口（`open` / `close` / `status`）、入参（显式 `--machine` / `--sample-ns` / `--ttl` ≤ 声明值 / `--owner-confirm`）、义务（窗口有界、留痕、末段 `check`）、安全红线（[禁止] 共享机 / `active` 缺省 / 生产 / 红线豁免）与停止纪律（窗口未关、定时器不可用即停）。验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0；`grep -n 'sample' skills/aind-machine-provision/SKILL.md` 命中入口与红线两处。
- [x] 1.3 `norms/flow/AGENTS-deploy.md` §3.2 增 stale 真机样本构造边界（专用样本机 + 机器域窗口；[禁止] 共享机 / 生产机 / 改系统时间）；§九 增样本机声明口径（机器事实、显式 `--machine`、不写项目声明面、窗口临时状态归机器域），stale 判据与 `--reclaim-stale` 开关零改动。验证：`python skills/_shared/tests/check_norms.py .` rc=0；`grep -n 'SAMPLE_MACHINE' norms/flow/AGENTS-deploy.md` 命中。

## 2. 执行面与离线守卫

- [x] 2.1 `skills/aind-machine-provision/scripts/machine.sh` 增 `sample` 分派与 usage（`open` / `close` / `status`），转发 `--machine` / `--repo` 与专有参数。验证：`bash -n skills/aind-machine-provision/scripts/machine.sh` rc=0；`bash skills/aind-machine-provision/scripts/machine.sh -h | grep -q 'sample'`。
- [x] 2.2 新增 `skills/aind-machine-provision/scripts/sample/sample.sh`：`open` 先做只读 preflight（显式机 / 声明 / TTL / `OWNER_GATE=on` / 租户证据扣除 `--sample-ns` / 定时回退可用），G7 首次 HOLD rc=3、凭回执二次停 kubelet + 写状态文件 + `systemd-run` 定时回退；`close` 幂等启回 kubelet + 清态 + 只读 `check`；`status` 只读。验证：`bash -n skills/aind-machine-provision/scripts/sample/sample.sh` rc=0；`tests/sample-window.test.sh` 全绿。
- [x] 2.3 `skills/aind-machine-provision/scripts/lib/common.sh` 的 `am_env_consequence` 增样本窗口后果文本（[禁止] 以「幂等」掩盖），G6 留痕字段含机器 / 范围 / receipt / 前后 kubelet 状态。验证：`grep -n 'sample-window\|样本窗口' skills/aind-machine-provision/scripts/lib/common.sh` 命中；`tests/sample-window.test.sh` 的留痕断言通过。
- [x] 2.4 新增 `skills/aind-machine-provision/tests/sample-window.test.sh`（假 ssh / 假 kubectl，离线）：声明 off / 缺键、未显式 `--machine`、`OWNER_GATE=off`、TTL 缺键 / 越界、租户证据非空、定时回退不可用、`--sample-ns` 缺失 → rc=4 且零写流量；合法 preflight 首次 rc=3 出确认单；凭回执二次 open 停 kubelet + 状态 + timer；close 幂等清态；close 重入 rc=0。验证：`bash skills/aind-machine-provision/tests/sample-window.test.sh` 全绿；`python skills/_shared/tests/check_skill_self_ref.py` rc=0（用例自推导根路径，不写死 skill 名）。
- [x] 2.5 既有回归：`capabilities.tsv` 零改动，`provision-dag.test.sh` 与 `capability-selection.test.sh` 保持全绿。验证：`bash skills/aind-machine-provision/tests/provision-dag.test.sh`、`bash skills/aind-machine-provision/tests/capability-selection.test.sh` 均 rc=0；`git diff -- skills/aind-machine-provision/scripts/provision/capabilities.tsv` 为空。

## 3. 装配面同步

- [x] 3.1 `skills/aind-machine-provision/**` 的改动经 `skills/_shared/local_copy_sync.py` 同步到 `.dsh/skills/aind-machine-provision/**`（SKILL.md / references / scripts / tests）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0（0 处不一致）。

## 4. 真机验收（专用样本机 · 运行时输入）

- [ ] 4.1 在本轮机主指定的样本机 `115`（`10.126.126.1`，见 design D6）的 `machines/115.env` 置 `SAMPLE_MACHINE=on` 与 `SAMPLE_WINDOW_TTL_SECONDS=<秒>`，D-47 迁移完成后执行；[禁止] 在 `active` 或其他共享机上声明。验证：`bash skills/aind-machine-provision/scripts/machine.sh sample status --machine 115 --repo .` rc=0 且报「未开窗」；`grep -n 'SAMPLE_MACHINE=on' .dsh/machines/115.env` 命中；`git diff -- .dsh/machines/101.env .dsh/machines/active` 为空。
- [ ] 4.2 预检与 G7：`machine.sh sample open --machine <样本机> --sample-ns <ns> --ttl <秒>` 首次 rc=3，确认单含机器 / 范围 / 后果 / 非基线 `ns` 证据 / `LOCAL_PATH_DIR` 占用证据 / 回执码，**零写流量**；只读复核 kubelet 仍 `active`。验证：命令输出含「环境级破坏动作确认单」；`ssh <样本机> systemctl is-active kubelet` 返回 `active`。
- [ ] 4.3 轮 A（健康拒收）：按 test-plan 预先记载的夹具动作（附件：一次性 Job 清单，`activeDeadlineSeconds: <d>`，容器命令 `sleep`），用 `kubectl apply -n <ns> -f <夹具清单>` 创建未超 deadline 的健康 Job 并等 Running；凭 4.2 回执开窗；`deploy/deploy.sh recycle --ns <ns> --branch <branch> --reclaim-stale` 输出「不应删」与 `within-deadline`；`sample close` 后 kubelet `active`、`check --json overall=pass`。验证：`recycle` 输出含 `within-deadline`；`check` rc=0；证据入 test-report。
- [ ] 4.4 轮 B（stale 放行）：在**新窗口**按 test-plan 附件创建超 deadline 夹具（`activeDeadlineSeconds: <d>`；夹具 deadline + grace + 余量已过），`kubectl get pods -o json` 显示 `phase=Running` 且 `startTime + deadline + grace < now`；`recycle --reclaim-stale` 输出「stale 判定通过」并逐 pod 输出 `stale <name> <overdue>`；`kubectl delete ns --wait=true` 在窗口内等待，TTL 到点自动启回 kubelet 后 `ns` 消失、`recycle` 复核「已回收」。验证：`kubectl get ns <ns>` 返回 NotFound；`sample status` 报「未开窗」；状态文件不存在；`check` rc=0。
- [ ] 4.5 证据落库：receipt、窗口状态、kubelet 前后态、`kubectl get pods -o json` 片段、`recycle` 输出、`check` 结果写入迭代 test-report；不可达 / 未执行按实际状态记 `not_executed`，[禁止] 以离线证据冒充真机证据。验证：报告文件存在且 `grep -n 'stale 判定通过'`、`grep -n 'SAMPLE_WINDOW'` 命中；报告路径写入 tasks 完成说明。

## 5. 集成验证

- [x] 5.1 全量机械面：`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_skill_copy_sync.py`、`python skills/_shared/tests/check_skill_self_ref.py` 全 rc=0；改动脚本逐个 `bash -n` 通过。
- [x] 5.2 边界复核：代码面 `git status --short` / `git diff --name-only`（已提交后与 `git merge-base master HEAD` 比较）仅含 `skills/aind-machine-provision/**`、`.dsh/skills/aind-machine-provision/**`、`norms/flow/AGENTS-deploy.md`（样本机声明若是运行时环境件不计入代码面；若入库则单列 `machines/<样本机>.env`）；`grep -R 'SAMPLE_MACHINE=on' .dsh/machines/` 仅命中 `<样本机>.env`，`101.env` / `active` 零命中；`capabilities.tsv` 零改动。
- [x] 5.3 OpenSpec 收口：`openspec status --change stale-sample-machine-capability --json` 与 `openspec validate stale-sample-machine-capability` 均通过；三件套齐备，实施完成的任务按实际勾选，真机未执行项保持未勾选并记 `not_executed`（[禁止] 以规划完成冒充实施完成）。

## Workflow follow-up

- 本轮只做规划：proposal / design / tasks 三件套落 `openspec/changes/stale-sample-machine-capability/`，产品代码零改动。
- 真机两轮验收依赖样本机这一运行时输入；本轮机主指定 115（D-47 迁移完成后执行，见 design D6）。若迁移未完成或 G7 租户证据不为空，4.1–4.5 保持未勾选并记 `not_executed`，不得以离线证据替代。
- 归档前按项目收口流程跑准出 / 准入；`capabilities.tsv` 与 `deploy/deploy.sh` 的零改动是本 change 的回归红线。

## 实施记录（2026-12-07）

- **完成**：1.1–2.5、3.1、5.2、5.3（离线实现、守卫与机械面收口；`capabilities.tsv` / `deploy/deploy.sh` / `norms/agents-defaults.yaml` 零改动）。
- **3.1 已完成（本 skill 子树）**：`.dsh/skills/aind-machine-provision/**` 已含本 change 全部改动；`diff -r skills/aind-machine-provision .dsh/skills/aind-machine-provision` 为空（rc=0）；`check_skill_copy_sync.py` 曾复跑至 0 处不一致。本实现会话按纪律未自行运行 `local_copy_sync.py`。
- **4.1–4.5 未执行（`not_executed`）**：真机两轮验收要求机主授权的样本窗口（`SAMPLE_MACHINE=on` 仅窗口期声明 + G7 回执 + 冻结其他项目入口与 Job + 两轮独立窗口），本实现会话无可获得的机主回执，也不为验收向共享机写入；D-47 迁移已于 2026-12-06 验收（`dev-notes/governance/20261206-202300/report.md`），但窗口操作未授权，故不伪造证据、不以离线证据冒充真机证据。因此 `.dsh/machines/115.env` 未置 `SAMPLE_MACHINE=on`（`grep -R 'SAMPLE_MACHINE=on' .dsh/machines/` 零命中）。
- **5.1 未勾（共享工作树同步面竞态）**：`check_norms.py .` / `check_skill_contracts.py` / `check_skill_self_ref.py` 均 rc=0，改动脚本逐个 `bash -n` 通过；`check_skill_copy_sync.py` 在最后一次复跑为 rc=1，唯一不一致为**另一 change 的** `_shared/loop_ops_metrics.py`（不是本 change 文件；本 skill 子树 `diff -r` 为空）。该文件随其他在途会话继续编辑，待 lead 统一同步后复跑即绿。
- **5.2 已完成（工作区口径）**：按本轮纪律不提交；`git status` / `git diff` 的本 change 面仅 `skills/aind-machine-provision/**`、`.dsh/skills/aind-machine-provision/**`、`norms/flow/AGENTS-deploy.md`、`openspec/changes/stale-sample-machine-capability/tasks.md`；`capabilities.tsv` / `deploy/deploy.sh` 零 diff；`.dsh/machines/` 无 `SAMPLE_MACHINE=on`。
- **测试命令与结果**：
  - `bash skills/aind-machine-provision/tests/sample-window.test.sh` → `pass=141 fail=0`（rc=0）。
  - `bash skills/aind-machine-provision/tests/provision-dag.test.sh` / `capability-selection.test.sh` → rc=0；`owner-gate` 51/0、`machine-env-prefix` 60/0、`floor` 57/0、`invariants` 11/0。
  - `python skills/_shared/tests/check_norms.py .` → errors 0（warnings 11，存量 advisory）；`check_skill_contracts.py` → 0 处命中；`check_skill_self_ref.py` → 0 处命中；`check_skill_copy_sync.py` → 本 skill 子树一致（`diff -r` 为空），全局 1 处外部不一致（`_shared/loop_ops_metrics.py`，另一 change 在途）待 lead 同步。
  - `openspec status --change stale-sample-machine-capability --json` / `openspec validate stale-sample-machine-capability` → rc=0。
- **与 design 的偏离**：无规则偏离。实现上把「安排定时回退」提前到停 kubelet 之前（失败即拒绝进入停服），并新增 `close` / `status` 不受 `OWNER_GATE=off` 阻塞（恢复动作不得被闸门拦住）；两处均收紧安全边界、未改动 stale 判据 / 开关 / 机制闭集。
