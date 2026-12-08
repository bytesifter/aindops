# Proposal

## Why

同批 F-137（`volume-runs-budget-trim`）只解**当前存量**：把 392 个旧 run 目压入 98 个仓内 `archive.zip`，`runs` 从 19,913,939 B / 2,597 件降到约 9,989,632 B（预算 12,582,912 B 的 79.4%）。但 `runs` 的增长机制没变——每轮 qualify / admit 的新证据仍按「取证即入库」写入 `dev-notes/**/runs/`，HEAD 树会继续线性增长（近 30 天 +17.36 MB，含派发批次）；按该速率，余量约 2.5 MB 很快再次超线。F-137 的 design 已把结构性止损交给本条（F-142）。

台账 F-142 的落地方向 = 「`runs` 原始件按龄归档 / 外置到 `~/.aindops/evidence` 对齐 raw 外置机制 + manifest 记账，[禁止] 历史重写瘦身」。本 change 承接该方向，但只处理 **F-137 合流后的未来轮次**——F-137 已归档的 392 个 run 目与 98 个 zip 归 F-137，本 change 不碰，避免同一批字节被两个 change 各处理一次。

事实约束：

- 合并门禁只扫 `test-reports/latest/**` 定位证据（`norms/flow/AGENTS-test-flow.md` §1.2），不扫 `runs/`；`runs/` 是留档面，不是门禁寻址面。
- 收证回传门 11 比较的是**本轮**目标机与迭代侧 `runs/` 文件名集合与逐件 blob（`skills/aind-feature-qualify/references/verify-standards.md` §7.1），只涉及当前轮；更早轮次外置不影响该比较，但必须发生在门 11 通过之后。
- raw 外置已有成熟形态：`raw_evidence.py externalize` 做 zip + 守恒对拍 + manifest（`norms/core/raw-evidence-contract.md`）；外置根 `~/.aindops/evidence/` 已在 `aind-localenv-clean` 的 deny-list。`runs` 需要同构但**独立**的通道，不能混入 raw manifest。

## What Changes

1. **新增 `skills/_shared/scripts/runs_evidence.py`（只读 + 外置两态）**：
   - `externalize`：逐证据根保留 `latest/` 与最近 3 个 run 目，更早 run 目按确定性 zip 打包到 `~/.aindops/evidence/<namespace>/runs/<root-key>-<ts>.zip`，逐件原字节 `sha256` 写入该根 `runs/manifest.jsonl`（append-only），随后 `git rm -r` 已外置的跟踪目录；
   - `verify`：按 manifest 复核外置 zip 存在、`sha256` 与字节数；失败不删原目录、不写 manifest；
   - `--dry-run` 只出清单与预估；`--keep` 缺省 3（与 F-137 的保留窗口一致）；快照键（`latest/`、`summary.json`、`report.md`、F-137 的 `archive.zip`）零改动。
2. **保留策略成文（`norms/flow/AGENTS-test-flow.md` §1.2）**：`runs/` 留档件按证据根保留最近 3 轮；更早轮次可外置到 `~/.aindops/evidence/` 并在同根 `runs/manifest.jsonl` 留指针；外置根受 `aind-localenv-clean` deny-list 保护；[禁止] 历史重写。
3. **准出与集成两个收口面接住外置动作**：
   - `skills/aind-feature-qualify/references/verify-standards.md` §7.1：门 11 通过后、证据提交前执行 `runs_evidence.py externalize`；当前轮 run 目在窗口内保留；
   - `skills/aind-feature-admit/references/integration-standards.md` §八：T2 证据回传后、证据提交前执行同一外置动作；历史治理档案袋按同一保留窗口处理。
   - 不改 `SKILL.md`：义务与时机写在两份标准正文，skill 按标准加载执行。
4. **raw 边界补一句（`norms/core/raw-evidence-contract.md` §五，F-137 合流后追加）**：`runs` 外置走 `runs_evidence.py` + `runs/manifest.jsonl`，[禁止] 混入 `dev-notes/raw/manifest.jsonl`；raw 通道只覆盖 raw 原始件。
5. **不做 / 非目标**：不处理 F-137 已归档的 392 目 / 98 个 zip；不改取证闭集、回传义务、门 11 判定、`latest/` 与 `raw/`；不改收证落点（新证据仍先入仓，门 11 后再按龄外置）；不新建核心契约文件；不引入硬门禁；不重写历史。

## Capabilities

无 spec 变更（`skip_specs: true`）：本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）。本 change 只改留档件的落点与保留策略，不产生能力级 requirement 增量。

行为落点（非 spec）：

- `skills/_shared/scripts/runs_evidence.py`：外置与复核工具（新增）。
- `norms/flow/AGENTS-test-flow.md` §1.2：`runs` 保留窗口与外置指针。
- `skills/aind-feature-qualify/references/verify-standards.md` §7.1、`skills/aind-feature-admit/references/integration-standards.md` §八：外置时机。
- `norms/core/raw-evidence-contract.md` §五（F-137 落笔后追加 runs 通道边界）、生成快照与 `.dsh` 镜像。

## Impact

- **代码 / 工具**：新增 `runs_evidence.py` 与 `test_runs_evidence.py`；不碰 `raw_evidence.py`、`volume_report.py`、收证脚本。
- **规范 / 标准**：`AGENTS-test-flow.md` §1.2；两份收口标准正文；`raw-evidence-contract.md` §五（与 F-137 同文件、串行）；快照与镜像由生成器同步。
- **数据**：F-137 合流后，未来轮次的更早 run 目按窗口外置；当前存量 510 目保持原样（本 change 无一次性数据动作）。
- **契约**：每根 `runs/manifest.jsonl`（schema 见 design D4）；外部 zip 在 `~/.aindops/evidence/<namespace>/runs/`。
- **依赖 / 顺序**：F-137 先（存量归档 + 契约 §五 + 口径），本 change 后（未来轮次外置）；F-142 的数据动作以 F-137 数据提交已合流为前置。
- **风险**：外置件损坏或 manifest 漂移 → `verify` 复检；克隆历史仍会因当前轮入库增长（本 change 只把 HEAD 树稳定在保留窗口内，不重写历史）；治理档案袋跨轮外置需 `aind-feature-admit` 在收口末步执行。
