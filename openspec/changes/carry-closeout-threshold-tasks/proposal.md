# Proposal

## Why

两个已归档 change 的 **13 条门槛项**至今未勾、且无台账承接行，形成「归档即遗忘」的欠账：

- `closeout-reclaim-channel` 19/27（未勾 1.4 / 5.2 / 5.3 / 6.1 / 6.2 / 7.1 / 9.2 / 9.4）、`closeout-evidence-prevention` 13/18（未勾 4.2 / 4.3 / 6.1 / 6.2 / 6.3）；计数与 `openspec/changes/archive/2026-11-16-*/tasks.md` 实测一致。
- **现状与欠账口径已分叉**（2026-11-29 核实）：`prune` 动词（`deploy/deploy.sh:38` usage / `:2522` 分发 / `:2048` 实现）、`recycle` 两条保护（`:2302` 含 Running pod 的 ns 拒收回、`:2382` `*/runner-*` 保留集）、e2e 契约步 `env -u`（`:1639`）与断言 `(15-a)/(15-b)`（`deploy/tests/entry-contract.test.sh:1407` / `:1410`）**均已落地**，但归档 tasks 仍记未勾；反之，治理侧 `prune` 调用点仍只有散文「经入口 `prune`（入口未暴露 → 记原因）」——`skills/` 全树检索 `prune --scope` / `deploy.sh prune` **零命中**（真缺口）。
- **指针漂移**：归档 tasks 引的 `docs/architecture/contracts/evidence.md` 不存在（实际为 `docs/reference/contracts/evidence.md`）；已关闭行 F-36 / F-46 的关闭依据里 `deploy.sh:1564-1568` / `:1299` 已指向无关内容（当前真实位置 `:2302` / `:2382` / `:1639`）。
- **运行级欠账**：4.2 / 4.3 / 6.1 / 6.2（evidence 侧）、6.1 / 7.1（reclaim 侧）都卡在「需 POSIX bash / 目标机」这一道门槛——本机 `bash` 是 WSL 桩且无已安装分发（`bash -c 'echo BASH_OK'` 退出 1），故这些项不能在本机伪造通过。
- **9.2 演练**：判据已落（`norms/flow/discard-standards.md:143-150` §九：通道 1/2/3 各 ≥1 + 逐对象授权 + 四态 + `path` / `proof` 落 `dev-notes/governance/<ts>/report.md`），但最新两份治理报告（`20261128-223600` / `20261128-234000`）都没有 §九 意义的演练四态账，只有零散真实执行痕迹。

**Why now**：F-65（62 分 / P1）已被本批承接；不把「已落地但未回写」「真缺口」「需目标机」三类分开，欠账会继续以「全部未勾」的形态挂着，既无法关闭也无法执行。

## What Changes

- **13 条逐条定界**（本 change 的核心产物）：按「本地可收口 / 目标机运行级 / 交治理轮」三分，逐条给现状证据、归宿与验收形态，落成判定表；[禁止] 把任何一项记为「已实现」而不给验收证据。
- **补唯一实现缺口（reclaim 6.2）**：治理侧 `prune` 调用点从散文改真实命令形态——`norms/flow/governance-standards.md` §四 / §五 与 `skills/and-env-tidy/SKILL.md` 义务段写「人工确认后 [必须] 以 `prune --scope images|ns|tmp` 形态调用」；保留「入口未暴露 → 记原因」只作降级分支，[禁止] 复述 §3.2 判据正文。
- **文档映射收口与指针修正（evidence 6.3）**：把 `docs/architecture/contracts/evidence.md` 的旧路径修到实况 `docs/reference/contracts/evidence.md`（活跃面才修，归档 change 与历史报告 [禁止] 回改），并按 `./norms/flow/AGENTS-docs-flow.md` §二 映射表逐行核对承接项。
- **运行级批执行清单（不在本机伪造）**：evidence 4.2 / 4.3 / 6.1 / 6.2 与 reclaim 6.1 / 7.1 的运行面统一挂「目标机 base clone 内执行」门槛——目标机 `115` 已声明（`.dsh/machines/active`）、宿主 `ssh` 可用；不可达则记原因，[禁止] 以「本地跑不通」当作通过。
- **9.2 触发点登记（不伪造演练）**：按 §九 判据把演练对象来源、逐对象授权、四态落点写成执行触发点，交 `and-feature-discard` 在治理轮执行；本 change 只交付判据指针与前置清单。
- **9.4 台账状态的机械判定表**：产出「余项落地状态判定表」（逐条：现状证据 / 归宿 / 验收形态），交 master 侧 `and-workitem-close` 按表关闭或更新；[禁止] 在 feature 侧写台账。
- **1.4 评审结论落文本**：把「通道 1 退通道 2 的 fallback + 忽略文件覆盖」与非目标边界写进本 change 的 `design.md`，在本 change 评审时确认（验证形态 = 评审无异议记录）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无——本 change 只做欠账定界、调用点写实与文档映射收口，不改回收判据与四态闭集）

## Impact

- `norms/flow/governance-standards.md`（§四 清理动作 / §五 失败纪律：`prune` 真实调用形态）
- `skills/and-env-tidy/SKILL.md`（义务段同口径，保留降级分支）
- `docs/reference/contracts/evidence.md`（路径指针修正；若有承接项缺口按映射表补）
- `dev-notes/feature/2026.11.16-closeout-chain-hardening/test-reports/qualify-report.md`（只读取证：13 条人判接受记录）
- 台账承接：F-65（本 change）；关联已关闭行 F-38 / F-36 / F-46 / F-51 / F-53 不改内容，行号漂移交 master 侧 `update`
- 归档 change 的 `tasks.md` [禁止] 回勾（历史冻结），完成状态以本 change 的判定表为准

## 上游引用

- 回收三通道与不可逆纪律：`./skills/_shared/references/safety-redlines.md` §三（引用基准 = 仓库根，下列同）
- 废弃标准与 §九 演练判据：`./norms/flow/discard-standards.md` §五 / §九
- 看管与清理义务：`./norms/flow/governance-standards.md` §四 / §五
- 入口清理动词与四态：`./norms/flow/AGENTS-deploy.md` §3.2
- 文档类型与变更-文档映射：`./norms/core/AGENTS-docs.md`（文档类型 / 落点）与 `./norms/flow/AGENTS-docs-flow.md` §二（变更-文档映射表）
- 证据落点与回传：`./norms/core/AGENTS-test.md` §3.2；`./skills/and-feature-qualify/references/verify-standards.md` §六
- 先例：`closeout-reclaim-channel`、`closeout-evidence-prevention`、`add-entry-prune-verb`（prune 实现补全）

## 触碰路径

```text
norms/flow/governance-standards.md
skills/and-env-tidy/SKILL.md
docs/reference/contracts/evidence.md
```
