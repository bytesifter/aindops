# Proposal

## Why

仓库工件与证据**每迭代净增、无回收路径**（D-26，62/P1）。实测（2026-11-20）：

- `dev-notes/` 20.46 MB：`runs/` 6.78 MB / 1067 件、`raw/` 3.71 MB / 41 件，单件最大 `raw/provision-full-115.txt` 3.45 MB；
- `openspec/changes/archive` 288 件 4.58 MB（约 1.7 MB/月）；
- `.git` 18 MB（pack 11.06 MB）；4 棵 worktree 磁盘 94 MB；
- **规范与实践打架**：留档闭集（`AGENTS-test.md:120`，闭集仅 junit / rc / suites.rc / summary 且禁 `*.log`）不含 `raw/`，但实践已留 41 件。

裁决（2026-11-20，与 D-27 同批）：**raw 证据外置 + manifest（B1）**；软预算监控先行；[禁止] 历史重写；`changes/archive` 不动。本 change 是该裁决的落地件。

## What Changes

1. **raw 证据外置通道**：收证时 raw 原始件压缩（zip）落 `~/.andops/evidence/<项目>/`，仓内 `dev-notes/raw/manifest.jsonl` 记 sha256（原始字节）、外置相对路径、原仓内路径、字节量、采集轮次——仓内从「留原件」变「留可校验指针」。
2. **存量迁出**：现存 41 件 raw 外置 + manifest 登记 + `git rm`，守恒校验（外置件解压哈希逐件对拍 manifest）。
3. **体积预算测量**：`agents-defaults.yaml` 增体积预算段（runs / raw+manifest / events / archive 四分项，软线值）；治理轮报告（`governance-report` 模板）增预算分项小节，机械测量（目录字节 + 件数 + 月净增），超线记台账不阻断（软监控）。
4. **红线条款**：[禁止] 以历史重写（filter-repo 等）冒充瘦身——写入 `AGENTS-deploy.md` 或治理标准（落点见 design D4）；「瘦身」只作用于增长面与工作区。
5. **`changes/archive` 不动**：路径是证据锚点，不打包不搬移；仅进预算监控分项。
6. **留档闭集口径**：`AGENTS-test.md:120` 闭集文本的修订以 reclaim 批次归档后的文本为基线（该文件现被在途批次占用）——本 change 只落通道与契约，规范文本修订列为协调任务（tasks 4.x），不与本批合并冲突。

## Capabilities

### New Capabilities

（无——本仓不设 specs（`AGENTS.md` §六.9），`skip_specs: true` 已声明。）

### Modified Capabilities

（无——无 spec 级行为变化。）

## Impact

- **代码 / 脚本**：收证侧外置钩子（`and-feature-qualify` 收证流程或 `_shared` 证据工具）、迁移脚本、预算测量脚本。
- **契约 / 模板**：新增 `dev-notes/raw/manifest.jsonl` 契约（落点 `skills/_shared/references/` 或 dev-notes 契约文件，design D1 裁决）、`governance-report.md` 模板新分项小节、`agents-defaults.yaml` 预算段。
- **标准**：`verify-standards.md` §7.1 收证义务增外置步（与 F-105 的 §7.1 改动同文件不同小节——tasks 显式协调注记，避免与未派发的 F-105 冲突）。
- **数据**：`dev-notes/raw/` 41 件迁出仓；`~/.andops/evidence/<项目>/` 新外置面（本机）。
- **依赖**：软依赖 `ledger-event-store`（超线记台账经 `append`，未落地前临时直写并记因）；F-105（未派发）同文件协调。
- **风险**：外置件本机丢失（缓解：manifest 哈希逐件可校验 + 外置根纳入 `and-localenv-clean` deny-list 保护）；目标机侧 raw 双份（收证回传后即外置，目标机不留第二副本）。
