# Tasks

## 0. 前置裁决与基线

- [x] 0.1 记录两项人裁决（2026-12-06）：F-142 同批处理（本 change 存量仓内归档、F-142 未来轮次外置，顺序 F-137 → F-142；同一批 run 目不得各处理一次）与 `norms/core/raw-evidence-contract.md` 纳入触碰集（批准 A，§五 落文字、版本 1.1）。验证 = design.md「Open Questions」两条已写日期与结论。
- [x] 0.2 记录清理前基线：`python skills/_shared/scripts/volume_report.py D:/code/andops`；验证 = 输出 `sections.runs.bytes=20608177`（修复前工作树口径）/ `files=2627` / `budget_bytes=12582912` / `over=true`，原值抄入本任务完成记录与收口报告。完成记录：历史预清理基线 = `runs.bytes=20608177` / `files=2627` / `budget_bytes=12582912` / `over=true`（`dev-notes/governance/20261205-121620/report.md:155`）；清理后值见数据提交 `89667537`。

## 1. 测量口径修正

- [x] 1.1 修预算读取路径：`volume_report.py` 的 `load_budget` 由 `norms/defaults/agents-defaults.yaml` 改到 `norms/agents-defaults.yaml`；验证 = `python -c "import sys,pathlib;sys.path.insert(0,'skills/_shared/scripts');import volume_report as v;b=v.load_budget(pathlib.Path('.'));print(b)"` 输出四个键且非 `None`、`runs_max_bytes=12582912`。
- [x] 1.2 修计量面：`measure` 的「字节 / 件数」改按 `git ls-tree -r -l HEAD` 的 blob 面计算，输出增 `basis`（git 不可用时回退工作树扫描）；验证 = `python skills/_shared/scripts/volume_report.py .` 输出 `basis="git-head"`，`sections.runs.bytes` 不含 `.gitignore` 忽略件（与 `git ls-files` 的 `dev-notes/**/runs/**` 字节和一致）。
- [x] 1.3 修 30 天净增：pathspec 覆盖全部 `runs` 根（含 governance `evidence/runs`），并新增 HEAD 与 30 天前树的 `growth_30d_bytes`（保留修复后的 `growth_30d_lines`）；验证 = `git log --since=30.days --numstat --format= -- 'dev-notes/**/runs/**'` 行数非 0，且 `python -c "import json,subprocess;d=json.loads(subprocess.check_output(['python','skills/_shared/scripts/volume_report.py','.']));r=d['sections']['runs'];print(r['growth_30d_lines'],r['growth_30d_bytes'])"` 两值均非 0（基线期 `growth_30d_bytes` 约 17,360,606）。
- [x] 1.4 新增 `skills/_shared/tests/test_volume_report.py`：覆盖「预算从 YAML 读而非兜底」「忽略件不计入字节 / 件数」「runs 净增面非 0 且覆盖 evidence/runs」三条；验证 = `python -m pytest skills/_shared/tests/test_volume_report.py -q` 全绿（≥3 passed）。
- [x] 1.5 共享测试回归；验证 = `python -m pytest skills/_shared/tests -q` 全绿（无新增 failure）。

## 2. 取值面与契约边界

- [x] 2.1 更新 `norms/agents-defaults.yaml` `volume` 段：`runs_max_bytes` 维持 12582912，删除过期快照值（「现 ~6.8MB / ~4.6MB」），注明超线处置 = 仓内归档压缩 + 台账登记、预算线不因超线上调；验证 = `python -c "import sys,pathlib;sys.path.insert(0,'skills/_shared/scripts');import volume_report as v;print(v.load_budget(pathlib.Path('.')))"` 四键不变，`python -c "print('~6.8MB' in open('norms/agents-defaults.yaml',encoding='utf-8').read())"` 输出 `False`。
- [x] 2.2 编辑 `norms/core/raw-evidence-contract.md`：新增「与 `test-reports/runs` 的边界」小节（raw 只覆盖原始件、runs 不走 raw 外置、runs 外置须另立 change），`版本` 1.0 → 1.1、`最后更新` → 2026-12-05；验证 = `python skills/_shared/tests/check_norms.py .` 返回 0，且 `python -c "print('## 五、与 `test-reports/runs` 的边界' in open('norms/core/raw-evidence-contract.md',encoding='utf-8').read())"` 输出 `True`（标题以实现文本为准）。
- [x] 2.3 生成快照与镜像：`python skills/_shared/sync_core_snapshot.py` 后 `python skills/_shared/local_copy_sync.py`；验证 = `python skills/_shared/tests/check_core_snapshot.py` 返回 0、`python skills/_shared/tests/check_skill_copy_sync.py` 返回 0，`skills/_shared/references/raw-evidence-contract.md` 与 `.dsh/skills/_shared/references/raw-evidence-contract.md` 哈希相等且快照头含新源哈希。
- [x] 2.4 契约与默认值守卫；验证 = `python skills/_shared/tests/check_skill_contracts.py` 返回 0、`python skills/_shared/tests/check_no_loose_defaults.py` 返回 0。

## 3. 存量归档压缩（数据面）

前置：F-142（`relocate-runs-volume`）同批但后置，只处理未来轮次；本组 [禁止] 写 `~/.aindops/evidence` / manifest，F-142 [禁止] 触碰本组已归档的 392 目。

- [x] 3.1 dry-run：按「每个证据根保留最近 3 个 run 目、其余归档」生成清单与预估，不落盘；验证 = 输出 `roots=206 / kept_runs=510 / to_archive_dirs=392 / zip_roots=98 / projected_bytes≈9,989,632`，且 `projected_bytes < 12,582,912`、无证据根被整根删除。
- [x] 3.2 执行归档：逐根把更早 run 目按原相对路径写入 `runs/archive.zip`（固定排序 / 时间戳 / 权限），随后 `git rm -r` 已归档的跟踪目录；验证 = `git status --porcelain` 显示 98 个新增 zip 与 392 个目录删除，`latest/` 与 `raw/` 零改动，忽略件（`*.log`）不进入 zip。
- [x] 3.3 完整性校验：对 98 个 zip 逐个 `zipfile.ZipFile(...).testzip()` 并核对 namelist 覆盖全部被删跟踪文件；验证 = 校验脚本输出 `zips=98 / files=ok / failures=0`，抽 3 个 zip 解压后与 git 历史原文件字节相等。
- [x] 3.4 独立数据提交并复测：验证 = `git show --stat HEAD` 只含 `dev-notes/**/runs/**` 的 zip 与删除；`python skills/_shared/scripts/volume_report.py .` 输出 `sections.runs.over=false`、`basis="git-head"`、`any_over=false`。

## 4. 合流后验收

- [x] 4.1 合流后在 master 工作树复测：`python skills/_shared/scripts/volume_report.py D:/code/andops`；验证 = JSON `sections.runs.over=false` 且 `any_over=false`，`bytes / files` 原值写入收口报告体积预算小节。
- [ ] 4.2 若 master 侧分支点后新增 run 目使 `over=true`：按第 3 组同策略再压一轮并复测；验证 = 再次输出 `any_over=false`，报告记录两轮前后值。
- [ ] 4.3 处置留痕：在收口 / 治理报告体积预算小节写「超线处置 = 仓内归档压缩（volume-runs-budget-trim），预算线 12 MiB 不变」；验证 = 报告含该行，且数值与 4.1 命令输出一致。

## Workflow follow-up

- 归档 change 后由 `aind-feature-admit` 按承接关闭台账 F-137；F-183（证据档案 runs 超预算）复核后关闭或记因。
- F-142（`relocate-runs-volume`）同批后置：本 change 合流并完成数据提交后，F-142 才启用未来轮次外置；[禁止] 两个 change 对同一批 run 目各处理一次。
- 合并后保留 `growth_30d_bytes` 观测；下一治理轮若 `runs` 复超，按台账复议点与 F-142 的结构止损推进，不静默上调预算线。
