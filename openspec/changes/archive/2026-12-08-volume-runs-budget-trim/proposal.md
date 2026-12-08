# Proposal

## Why

`runs` 分项自 2026-11-21 起连续超体积软线，处置却一直停在「登记观察」：首测 13,374,446 B / 1,934 件（超 6.3%，台账 F-137 首轮证据），2026-11-23 复测 14,605,435 B / 2,039 件（超 16.1%，`dev-notes/governance/20261123-091116/report.md:110-121`）；本 change 于 2026-12-05 按同一命令（`python skills/_shared/scripts/volume_report.py D:/code/andops`）复测为 **20,608,177 B / 2,627 件**，超预算 12,582,912 B 的 **63.8%**（+8,025,265 B）；其余三分项 16,149 / 524,338 / 6,136,918 B 均未超。台账 F-137 的复议触发点（连续超线且幅度 ≥10%）已命中，本 change 将「登记观察项」转为一次可执行的存量瘦身。

问题不会自愈，有两层缺口：

1. **测量口径失准**：`skills/_shared/scripts/volume_report.py:81` 的预算读取仍指旧路径 `norms/defaults/agents-defaults.yaml`，现行权威文件是 `norms/agents-defaults.yaml`——实测 `load_budget()` 返回 `None`、静默回退内置兜底（现值恰好同为 12 MiB，缺陷暂时隐形）；`volume_report.py:39` 的 30 天净增 pathspec `dev-notes/**/test-reports/**/runs` 在 git 下命中 0 行，治理报告连续记录的「30 天净增 0 行」是测量假象（同窗口 git 树字节差实为 +17,360,606 B）。此外工作树扫描把 `.gitignore` 忽略的本机残留也计入（`.log` 等 694,238 B），「字节」与「已入库」两个事实不一致。
2. **无回收路径**：`runs` 是「每轮收证即入库」的净值增长面，体积由 `junit.xml` 主导（554 件 / 18,944,923 B，占跟踪口径分项 95.1%）；现存 902 个 run 目、206 个证据根，只增不减。

判据 = `norms/agents-defaults.yaml:410` 的 `volume` 段 + `skills/_shared/references/raw-evidence-contract.md`（只覆盖 raw 原始件，未覆盖 `runs`）。红线 = 瘦身只作用于增长面（外置 / 归档 / 清理），[禁止] 历史重写（`norms/flow/AGENTS-deploy.md:278`）。

## What Changes

1. **口径修正（`skills/_shared/scripts/volume_report.py`）**：预算读取路径改到 `norms/agents-defaults.yaml`；四分项「字节 / 件数」改按 `git` 跟踪面（HEAD 树）计量，排除忽略残留；30 天净增修正 pathspec 覆盖面（含 governance `evidence/runs`），并新增按树字节差的 `growth_30d_bytes` 供预算判断；保留 `growth_30d_lines` 与报告模板表头不变。
2. **存量瘦身（数据面）**：对每个证据根的 `runs/` 保留最近 3 个 run 目原样，更早轮次压入同根 `runs/archive.zip`（无损、保留原相对路径、确定性打包），再 `git rm` 已归档目录。以 2026-12-05 的跟踪面数据试算：392 个旧 run 目 → 98 个 zip，保留 7,918,168 B + 实测压缩 2,071,464 B = **9,989,632 B（9.53 MB）**，低于 12,582,912 B 约 20.6%。
3. **预算线不因超线上调（`norms/agents-defaults.yaml` `volume` 段）**：`runs_max_bytes` 维持 12 MiB；替换段内过期快照值（「现 ~6.8MB / ~4.6MB」）与措辞，注明超线处置 = 仓内归档压缩 + 台账登记，而非放宽软线。
4. **边界成文（`norms/core/raw-evidence-contract.md` 及生成快照）**：新增「与 `test-reports/runs` 的边界」——本契约只覆盖 raw 原始件；runs 留档件不适用 raw 外置通道；把 runs 原件外置到 `~/.aindops/evidence/` 属另一方案（F-142），须人裁决并另立 change，本契约不为其授权。
5. **不做 / 非目标**：不实施 F-142 的原始件外置；不改收证闭集与回传义务（`norms/flow/AGENTS-test-flow.md` §1.2、`skills/aind-feature-qualify/references/verify-standards.md` §7.1）；[禁止] 历史重写；不上调预算线以消音；不清理闭集外的历史残留件（另案）。

## Capabilities

### New Capabilities

- 无 spec 变更（`skip_specs: true`）：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 无 spec 级行为变化。

### Modified Capabilities

- 无。

### 行为落点（非 spec）

- `skills/_shared/scripts/volume_report.py`（+ `.dsh` 镜像）：预算读取路径、跟踪面计量与 30 天净增覆盖。
- `norms/agents-defaults.yaml` `volume` 段：预算值维持与处置说明。
- `norms/core/raw-evidence-contract.md`（权威源）、`skills/_shared/references/raw-evidence-contract.md`（生成快照）、`.dsh/skills/_shared/references/raw-evidence-contract.md`（镜像）：raw / runs 边界。
- `dev-notes/**/test-reports/**/runs/**`、`dev-notes/governance/**/evidence/runs/**`：一次性归档压缩（数据面；不改留档闭集，不改 `latest/`）。

## Impact

- **代码 / 脚本**：`volume_report.py` 三处口径修正；新增 `skills/_shared/tests/test_volume_report.py` 固化回归。
- **取值面 / 契约**：`agents-defaults.yaml` `volume` 段注释更新（值不变）；核心层契约新增 §五（版本 1.0 → 1.1）；快照与 `.dsh` 副本由 `sync_core_snapshot.py` / `local_copy_sync.py` 再生，[禁止] 手改。
- **数据**：392 个旧 run 目移入 98 个 `archive.zip`；902 → 510 个原样 run 目；`latest/`、`summary.json` / `report.md` 与 `raw/` 全部不动。
- **范围扩展（已获准）**：2026-12-06 人裁决批准把契约权威源 `norms/core/raw-evidence-contract.md`（`skills/_shared/references/` 侧是生成快照）与新增测试文件补入触碰集（见 design D4）。
- **同批边界（已裁决）**：F-142（`relocate-runs-volume`）同批承载，但按「存量 vs 增量」分工——本 change 只做当前存量的仓内归档，F-142 只做本 change 合流后的未来轮次外置；顺序 F-137 → F-142，同一批 run 目不得被两者各处理一次（design D3）。
- **风险**：zip 使旧证据需解压读取；归档新增约 1.9 MB git 对象，克隆体积不降反增（历史不可重写）；预算线维持后若按近 30 天速率增长会复超（由同批 F-142 的结构止损承接 / 台账复议）。
