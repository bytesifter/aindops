# Design

## Context

动机与分工见 `proposal.md`。本设计只回答「未来轮次怎么外置、什么时候外置、怎么复核」。事实与约束（2026-12-06 复核）：

- **存量与增量**：F-137 合流后 `runs` 约 9,989,632 B / 510 个原样 run 目（206 个证据根，每根 3 轮）+ 98 个 `archive.zip`；本 change 之后每轮新增 1 个 run 目/根，若不外置，HEAD 树按每轮增长。
- **门禁寻址**：合并门禁只扫迭代 `test-reports/latest/**`（`norms/flow/AGENTS-test-flow.md` §1.2），不扫 `runs/`；`runs/` 是留档面。
- **收证回传门 11**：比较本轮目标机与迭代侧 `runs/` 的文件名集合与逐件 blob（`skills/aind-feature-qualify/references/verify-standards.md` §7.1）；只涉及当前轮，历史轮次外置不影响。
- **raw 外置形态**：`raw_evidence.py externalize` 做 zip + 解压回读 sha256 + `dev-notes/raw/manifest.jsonl`（`norms/core/raw-evidence-contract.md` §一–§三）；外置根 `~/.aindops/evidence/` 在 `aind-localenv-clean` 的 deny-list（§四）。
- **F-137 的同一对象**：F-137 已把 392 个旧 run 目压成 98 个 `runs/archive.zip`；本 change [禁止] 触碰这些目录与 zip（见 D1）。
- **证据闭集**：`runs/` 只允许 `junit.xml` / `rc.txt` / `suites.rc` / `summary.json`（`AGENTS-test-flow.md` §1.2）；`*.log` 不入留档，外置只处理 `git` 跟踪面。

## Goals / Non-Goals

**Goals**

- 把每个证据根的 `runs/` HEAD 树稳定在「`latest/` + 最近 3 个 run 目」；更早轮次外置到 `~/.aindops/evidence/`，仓内只留 manifest 指针。
- 外置件可复核：逐件 `sha256`、字节数、zip 可解压回读；`verify` 失败不删原目录。
- 放在门 11 之后、证据提交之前执行，当前轮证据与门禁判定零影响。
- 与 raw 外置分开记账，[禁止] 混 manifest。

**Non-Goals**

- 不处理 F-137 已归档的 392 目 / 98 个 zip；不做历史重写。
- 不改取证闭集、回传义务、门 11 判定、`latest/`、`summary.json` / `report.md`。
- 不改新证据的收集路径：新 run 目仍先入仓，门 11 后再按龄外置。
- 不新建核心契约文件；不引入硬门禁；不改 `raw_evidence.py`。

## Decisions

**D1 与 F-137 的分工：存量 vs 未来轮次，串行不重叠。**

- F-137 一次性处理当前 392 个旧 run 目（仓内 zip）；本 change 从 F-137 合流后的下一轮取证起生效，只处理「超出最近 3 轮」的 run 目。
- 前置：F-137 的数据提交已合流；本 change 的 `externalize` 不扫描 / 不删除 F-137 的 `archive.zip` 或已归档目录。
- 备选：两边都搬同一批存量——双份 zip / manifest 对不上，否决。

**D2 保留窗口：每证据根保留 `latest/` + 最近 3 个 run 目，与 F-137 同窗口。**

- 依据：F-137 的 K=3 已按实测选定（K=4 含压缩约 13.14 MB 超线）；本 change 沿用 3，保证两 change 对「保留」的口径一致。
- 当前轮（最新 run 目）必须在窗口内；`--keep` 只影响更早轮次。
- 备选：每根保留 2 轮——可减少约 2 MB，但对照轮次过少；保留 4 轮——F-137 实测超线，否决。

**D3 外置时机：门 11 通过后、证据提交前。**

- 顺序：收证回传 → 门 11（文件名集合 / 逐件 blob / 目标机工作树干净）→ `runs_evidence.py externalize` → `git add` manifest + 删除改动 → 提交 / 推送。
- 门 11 只看当前轮，历史轮次外置不影响其断言；若先外置再跑门 11，当前轮仍在窗口内（K=3 含当前轮），也不影响，但统一在门 11 后执行，避免外置失败污染门 11 证据。
- 治理侧 T2 同理：`integration-standards.md` §八 的收证回传完成后、证据提交前执行。
- 备选：收集时就外置——要改收证路径与门 11 两侧，超出本 change；否决。

**D4 外置形态：每根一个确定性 zip + 同根 `runs/manifest.jsonl`。**

- zip：只收 `git` 跟踪的 run 目文件；按相对路径排序、固定时间戳 / 权限、`ZIP_DEFLATED`；保留原相对路径；CRC 由 zip 自带。
- manifest 行：`{"path": "<原仓内相对路径>", "sha256": "<原字节哈希>", "bytes": <n>, "archive": "<外置相对路径>", "root": "<证据根>", "round": "<时间戳>-<指纹前7位>", "ts": "<ISO>"}`；`sha256` 对**原始文件字节**，不是 zip 字节；幂等键 = `path + archive`。
- 落点：外置 zip 放 `~/.aindops/evidence/<namespace>/runs/<root-key>-<ts>.zip`；manifest 放原证据根 `runs/manifest.jsonl`（随仓提交，供审计定位）。
- 守恒：逐件写 zip → 解压回读 → `sha256` 对拍 → 追加 manifest → `git rm` 原目录；任一步失败即停，不删原目录、不写 manifest。
- 备选：外置 raw 目录（不 zip）——文件多、传输 / 审计成本高；复用 `raw_evidence.py`——raw manifest 语义与 runs 不同，混账，否决。

**D5 与 raw 的边界：独立工具、独立 manifest、共用外置根。**

- `runs` 外置只经 `skills/_shared/scripts/runs_evidence.py`；[禁止] 写 `dev-notes/raw/manifest.jsonl`、[禁止] 调用 `raw_evidence.py` 冒充 runs 通道。
- `norms/core/raw-evidence-contract.md` §五（F-137 落笔）追加一句：runs 外置走本 change 的独立通道；raw 契约不为 runs 授权。
- 外置根沿用 `~/.aindops/evidence/` 与既有 deny-list；本 change 不新增保护面（若 Linux 侧 deny-list 缺条目，由 `aind-localenv-clean` 的 catalog / 声明面后续补，不在本 change 造第二套地板）。

**D6 工具形态：`runs_evidence.py` 两态，不扩展 `raw_evidence.py`。**

- `externalize --repo <root> --evidence-root <dir> --keep 3 [--dry-run]`：扫描 `dev-notes/**/runs` 根，列目录、算哈希、写 zip / manifest、`git rm`；`--dry-run` 只出清单与预估。
- `verify --repo <root> --evidence-root <dir>`：按 manifest 复核外置 zip 存在、逐件 hash / bytes；输出 `roots / files / ok / failures`。
- 退出码：0 成功 / 1 校验失败 / 2 参数错误 / 3 幂等跳过（全部在窗口内）；实现按仓内脚本惯例。
- 备选：把外置逻辑塞进 `volume_report.py`——测量器变写工具，职责混乱，否决。

**D7 契约落点：流程层 + raw 边界一句，不新建核心契约。**

- `AGENTS-test-flow.md` §1.2 增「`runs/` 保留窗口与外置指针」：窗口 3 轮、外置根、manifest、[禁止] 历史重写、[禁止] 与 raw manifest 混账。
- `verify-standards.md` §7.1 与 `integration-standards.md` §八 只加「何时执行」一句，不改门 11 / T2 判定。
- `raw-evidence-contract.md` §五由 F-137 落笔，本 change 合流后追加 runs 通道边界（同文件串行，F-142 后）。
- 备选：新建 `norms/core/runs-evidence-contract.md`——增加核心层文件与快照面，收益低于流程层条文，否决。

**D8 不改变门禁与证据寻址。**

- 合并门禁仍只扫 `latest/**`；`runs/` manifest 不进指纹排除面，仍是证据树的一部分（新增 manifest 字节极小）。
- `summary.json` 的 `code_fingerprint` 不受影响；外置发生在提交前，证据树最终形态 = 保留窗口 + manifest。
- 备选：把外置件也纳入门禁寻址——门禁无需历史轮次，扩大读取面，否决。

## Risks / Trade-offs

- [外置 zip 丢失 / 损坏] → `verify` 按 manifest 逐件复核；外置根 deny-list 保护；[禁止] 删除前未写 manifest；保留最近 3 轮原样作为本机冗余。
- [manifest 与 zip 漂移] → 幂等键 `path + archive`；重复外置报 duplicate 不重写；`verify` 失败即停，不静默。
- [外置发生在证据提交前，导致当前轮证据被误移] → 窗口含当前轮；`--keep 3` 只移更早；门 11 后执行且 `git status` 复核当前轮未动。
- [克隆体积仍会增长] → 本 change 只稳定 HEAD 树；每轮当前轮仍入 git 历史，历史不重写（红线）；报告如实写「HEAD 稳定、克隆每轮一次增量」。
- [F-137 已归档 zip 与未来 manifest 混放] → `runs_evidence` 跳过 `archive.zip` / `manifest.jsonl`；F-137 的 392 目不进入本 change 清单。
- [治理档案袋跨轮外置误删 T2 证据] → 只在 `integration-standards` §八 的收证回传完成后执行；当前轮窗口内保留；`verify` 失败即停。
- [Linux / Windows 外置根差异] → 外置根由 `--evidence-root` 显式传入，缺省取 `~/.aindops/evidence`；deny-list 沿用 raw 契约，不新增第二套。

## Migration Plan

1. **前置确认**：F-137 数据提交已合流；记录当前 `runs` 根 / 目录数 / 字节数（应为 206 根 / 510 目 / ≈9,989,632 B）。
2. **工具与测试**：新增 `runs_evidence.py` + `test_runs_evidence.py`；临时仓库构造 4 个 run 目，断言 keep 3 后 1 目外置、manifest 可 `verify`、幂等 / 失败不删。
3. **标准与契约**：改 `AGENTS-test-flow.md` §1.2、`verify-standards.md` §7.1、`integration-standards.md` §八、`raw-evidence-contract.md` §五；快照与镜像由生成器同步；跑 `check_norms` / `check_core_snapshot` / `check_skill_copy_sync`。
4. **实仓 dry-run**：对当前仓跑 `--dry-run`，预期 0 个待外置（每根恰好 3 轮）；构造第 4 轮后复跑，确认只列 1 目/根。
5. **收口接入**：在下一轮 qualify 的收证回传后、证据提交前执行；T2 同理；证据提交与普通代码提交分开。
6. **回滚**：删除 manifest 行 / zip，`git checkout <删除提交>^ -- <路径>` 恢复原目录，删 manifest；外置根零副作用；工具可整体 revert。

## Open Questions

无。分工、窗口、时机、形态、契约落点与验收均已在 D1–D8 定档；具体执行窗口由下一轮 qualify / admit 的自然节奏决定，不需要额外裁决。
