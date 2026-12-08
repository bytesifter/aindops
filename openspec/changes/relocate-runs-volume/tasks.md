# Tasks

## 0. 前置确认

- [x] 0.1 确认 F-137（`volume-runs-budget-trim`）数据提交已合流、契约 §五已落笔；本 change 的前置 = 存量 392 目 / 98 个 zip 已入库，`runs` ≈9,989,632 B。验证 = `git log --oneline -- dev-notes/**/runs` 含 F-137 数据提交，`python skills/_shared/scripts/volume_report.py .` 输出 `sections.runs.over=false`。
- [x] 0.2 记录基线：`git ls-tree -r -l HEAD -- dev-notes` 统计 `runs` 根 / 目录 / 字节数，写入本任务完成记录（预期 206 根 / 510 目 / ≈9,989,632 B）。验证 = 数字与 F-137 收口报告一致，差异逐项记因。

## 1. 外置工具与测试

- [x] 1.1 新增 `skills/_shared/scripts/runs_evidence.py` 的 `externalize`：扫描 `dev-notes/**/runs` 根，按 `--keep 3` 保留 `latest/` 与最近 3 个 run 目；更早的**跟踪** run 目按 `D4` 确定性 zip 到 `~/.aindops/evidence/<namespace>/runs/<root-key>-<ts>.zip`，逐件 `sha256` 写同根 `runs/manifest.jsonl`，随后 `git rm -r`；`--dry-run` 只出清单 / 预估；跳过 `archive.zip` / `manifest.jsonl` / 非目录。验证 = 新增单测：4 个 run 目 → 1 目外置、manifest 行数 / 字段正确、`git status` 只含 manifest 与删除。
- [x] 1.2 新增 `verify`：按 manifest 复核外置 zip 存在、逐件 `sha256` / bytes；输出 `roots / files / ok / failures`；失败 rc=1 且不删原目录、不写 manifest。验证 = 篡改 zip 内一个字节后 `verify` rc=1 并列出该 path；恢复后 rc=0。
- [x] 1.3 幂等与失败停：重复 `externalize` 对已外置 path 报 duplicate 不重写；zip 写失败 / hash 不符时原目录保留。验证 = 单测构造重复与坏 zip 两用例，断言 `git status` 无删除、manifest 无新增。
- [x] 1.4 工具 docstring 与 `--help` 写明 keep 窗口、外置根、manifest 位置、跳过面与与 F-137 的边界。验证 = `python skills/_shared/scripts/runs_evidence.py --help` 含 `--keep` / `--dry-run` / `--evidence-root`，文本含「archive.zip 不动」。

## 2. 标准与契约

- [x] 2.1 `norms/flow/AGENTS-test-flow.md` §1.2 增「`runs/` 保留窗口与外置指针」：每根保留 `latest/` + 3 轮、更早可外置到 `~/.aindops/evidence/`、同根 `runs/manifest.jsonl`、`runs_evidence.py` 唯一入口、[禁止] 历史重写 / [禁止] 与 raw manifest 混账。验证 = `grep -n "runs_evidence\|保留窗口\|manifest.jsonl" norms/flow/AGENTS-test-flow.md` 命中，`python skills/_shared/tests/check_norms.py .` rc=0。
- [x] 2.2 `skills/aind-feature-qualify/references/verify-standards.md` §7.1 增时机：门 11 通过后、证据提交前执行 `runs_evidence.py externalize`；当前轮 run 目在窗口内保留，`git status` 复核当前轮未动。验证 = 段内含 `runs_evidence` 与「门 11 后 / 提交前」；`python skills/_shared/tests/check_skill_copy_sync.py` 最终 rc=0。
- [x] 2.3 `skills/aind-feature-admit/references/integration-standards.md` §八 增 T2 同款时机：收证回传完成后、证据提交前执行；历史治理档案袋按同一窗口。验证 = 段内含 `runs_evidence` 与「T2 证据提交前」。
- [x] 2.4 `norms/core/raw-evidence-contract.md` §五（F-137 落笔）追加：`runs` 外置走 `runs_evidence.py` + `runs/manifest.jsonl`，[禁止] 混入 `dev-notes/raw/manifest.jsonl`；raw 契约不为 runs 授权。验证 = `grep -n "runs_evidence\|runs/manifest" norms/core/raw-evidence-contract.md` 命中，`python skills/_shared/tests/check_norms.py .` rc=0。
- [x] 2.5 再生快照与镜像：`python skills/_shared/sync_core_snapshot.py` → `python skills/_shared/local_copy_sync.py`；验证 = `check_core_snapshot.py` / `check_skill_copy_sync.py` rc=0，`skills/_shared/references/raw-evidence-contract.md` 与 `.dsh` 副本哈希一致。

## 3. 实仓试跑与收口接入

- [x] 3.1 当前仓 dry-run：`python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3 --dry-run`；预期每根恰好 3 轮 → 待外置 0 目。验证 = 输出 `roots=206 / kept=510 / to_externalize=0 / existing_archives=98`，且 `archive.zip` 不在待外置清单。
- [x] 3.2 构造第 4 轮验证：在临时证据根造 4 个 run 目（不落主仓）→ `externalize` → 断言只移最旧 1 目、manifest 1 行、`verify` rc=0。验证 = 临时目录与单测通过，主仓 `git status` 不变。
- [x] 3.3 首次实仓接入：下一轮 `aind-feature-qualify` 在门 11 后、证据提交前执行 `externalize`；当前轮保留、更早轮次外置；证据提交只含 manifest 与删除。验证 = `git show --stat <证据提交>` 只含 `dev-notes/**/runs/**`（manifest + 删除），当前轮 run 目仍在。完成记录：2026-12-08 本轮执行 `externalize --repo . --keep 3`，`roots=208 / kept=516 / to_externalize=1 / zips=1 / manifest_rows=2`；外置对象 = `2026.12.05-converge-session-lifecycle` 的 1 个历史 run 目，当前轮 5 个 run 目未入 HEAD 故原样保留；外置提交 `81c01a38` 仅含 manifest 与删除。
- [ ] 3.4 治理侧接入：下一轮 `aind-feature-admit` 的 T2 收证回传后、证据提交前执行同一命令；历史档案袋按窗口。验证 = T2 证据提交含 manifest / 删除，当前 T2 run 目保留；`docs_triad` / 门禁不受影响。

## 4. 集成检查与回归

- [x] 4.1 单测：`python -m pytest skills/_shared/tests/test_runs_evidence.py -q` 全绿；`python -m pytest skills/_shared/tests -q` 无新增 failure。
- [x] 4.2 守卫：`python skills/_shared/tests/check_norms.py .`、`check_core_snapshot.py`、`check_skill_copy_sync.py`、`check_skill_contracts.py` 全 rc=0。
- [x] 4.3 体积复核：实仓接入一轮后 `python skills/_shared/scripts/volume_report.py .` 输出 `sections.runs.over=false`，`bytes` 不高于 F-137 收口值 + 本轮窗口增量；`any_over=false`。
- [x] 4.4 边界复核：`git diff --name-only` 只含本 change 触碰集；`git diff -- dev-notes/**/runs/**/archive.zip` 为空（F-137 的 98 个 zip 不动）；`grep -rn "raw_evidence" skills/_shared/scripts/runs_evidence.py` 0 命中（不借 raw 通道）。
- [x] 4.5 OpenSpec 收口：`openspec status --change relocate-runs-volume --json` 与 `openspec validate relocate-runs-volume` 通过。

## Workflow follow-up

- 本 change 与 F-137 同迭代、串行：F-137 先（存量 + 契约 §五），本 change 后（未来轮次外置）；[禁止] 两者对同一批 run 目各处理一次。
- 归档后由 `aind-feature-admit` 按承接关闭台账 F-142；F-137 仍按自身承接关闭。
- 外置根 `~/.aindops/evidence/` 的保护沿用 raw 契约；若发现 Linux deny-list 缺条目，登记到 `aind-localenv-clean` 的后续 change，不在本 change 造第二套地板。
- 外置不改变「克隆每轮仍增一次」的事实；报告如实写 HEAD 稳定与历史不重写，不宣称克隆体积下降。
