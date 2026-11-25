# Proposal

## Why

**观测事实**（本树 2026-11-24 实读）：`docs/architecture/system-model.md:133` 的 deploy port「稳定契约」列是五动词闭集——`build / up / check / smoke / recycle` + 就绪状态 + 证据；而同一 Port 的 adapter 实况动词面是 **8 个分发分支**（`deploy/deploy.sh:1909-1919`：build / up / check / smoke / test / wait / recycle / prune），且 `test` 另有同步 / `--async`（`deploy/deploy.sh:1160`）/ `--collect`（`deploy/deploy.sh:1161`）三形态、`--layer static` 亦已落地（usage `deploy/deploy.sh:30` 已列 `static`，执行路径见 `deploy/deploy.sh:1410`）。契约投影比实况少 `test` / `wait` / `prune` 三个动词（含 `test` 的异步与收证两个子形态），且未区分必备与可选。

**为什么这构成缺陷**：`docs/architecture/compatibility.md:15` 把 Port 定义为「稳定的接口契约（动词、输入、输出、证据、能力、失败态）」；`docs/README.md:111` 又把五环 / 对象登记 / 6 权限 / 环间接口 / 扩展缝的**唯一维护点**钉在 `system-model.md`，其余文档只做投影。两条叠加后，§八 的「稳定契约」列被下游读成**动词面权威**——但它不配这个位置：它既不完整，也没有指向真正的跨项目权威 `./norms/AGENTS-deploy.md` §三（:80-94 已含全部动词，其中 `warm` / `prune` 标可选）。后果有两个：新 adapter（`docs/architecture/compatibility.md:33` 的 Compose / Helm / Terraform / 云 CI 候选）按该列对齐，必然缺异步族与清理通道；F-53 的 prune 判据（`./norms/AGENTS-deploy.md` §3.2:149-153 三条 + 四态报告）在契约表上**无挂靠点**。

**不是单一文件落后，而是同一主题多口径且各口径缺的动词互不相同**（均为闭集或近似闭集）：

| 位置 | 现状 | 缺什么 |
|---|---|---|
| `docs/architecture/system-model.md:133` | 五动词 | `test`（含异步 / 收证）/ `wait` / `prune`；必备与可选未分 |
| `docs/architecture/compatibility.md:26` | 五动词 | 同上 |
| `docs/reference/skill-map.md:180` | 「build / up / check / smoke / recycle 等」 | 名义有「等」兜底，实际仍按旧五动词序列举 |
| `deploy/README.md:22-30` | 九行动词表（已含 `wait`:28 与 `test --collect`:27） | **缺 `prune` 行** |
| `deploy/deploy.sh:26-33`（usage） | 七行动词表（含 `prune`:33） | `wait` / `test --collect` 在 `--help` 不可见 |

**为什么现在做**：迭代 `2026.11.24-entry-contract-convergence`（`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:3-5`）本轮即把「入口动词契约」列为首要收敛对象；跨项目权威与项目落点（README 表）已基本追平，只剩**架构投影层**落后。此刻不追平，后续每轮以该列为口径的审计 / 新 adapter 评估都会沿用旧五动词，缺口被反复复制。本条台账编号 F-89（`dev-notes/issues.md:56`），派发承接见同表「承接」列。

## What Changes

- **§八 稳定契约列改为「权威指针 + adapter 暴露差异」**：动词面指向 `./norms/AGENTS-deploy.md` §三（必备 7 / 可选 2），列内只保留本 adapter 的独有事实——暴露 8 个分发动词、例外 `prune`（已暴露 · 判据待补）/ `warm`（未暴露）——外加既有的「就绪状态 + 证据」。`[禁止]` 在架构层誊写动词名清单：那会成为与 §三 并存的第二份权威（`AGENTS.md` §六.7 / `docs/README.md:113`）。
- **确立权威指针、不复制判据正文**：§八 表只声明「动词 + 就绪状态 + 证据」这一层，动词语义、`--branch` 派生、退出码词汇与回收 / 清理判据一律指向 `./norms/AGENTS-deploy.md` §三 / §3.2（`docs/README.md:110-113` 的一文件一主题与不复制规则；`AGENTS.md` 体系元规则禁止复述，见 `AGENTS.md` §六.7）。
- **同主题投影同批对齐**：`docs/architecture/compatibility.md:26` 的 deploy port 动词行按同一口径改写（否则两份架构文档互相矛盾，比单处错误更难判定）。
- **把 prune 的准确形态写进契约表**：`prune` = 可选动词、已可调用但**判据未落地**（`deploy/deploy.sh:1648-1651` 自述「候选判据（§3.2 四步）尚未落地」，当前只输出「未执行 / 不应删（判据不可得）」）；archive 侧状态为 `openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:37-38`（6.1 部分完成、6.2 未勾）。契约表 [必须] 让读者读到「可选 + 判据待补」，[禁止] 呈现为已闭环的回收通道（`./norms/AGENTS-deploy.md` §八）。
- **记录行号漂移**：台账证据指针 `docs/architecture/system-model.md:116` 在本树已漂到 `:133`（文件由 1.2 代模型改写后行号位移）；本条 [必须] 带**当前行号**回写台账，不改台账正文语义。

**非目标（本 change 明示不做）**：

- 不实做 prune 候选判据（`./norms/AGENTS-deploy.md` §3.2 四步 / 三条）——归 F-53（`dev-notes/issues.md:35`）承接的 change；本条只负责契约表与文档口径。
- 不改 `deploy/deploy.sh` 的 usage / 分发 / 实现，[禁止] 顺带补 `wait` / `test --collect` 的 `--help` 可见性与 detached 树 `--branch` 口径——归 F-99（`dev-notes/issues.md:59`）承接的 `document-async-verbs-and-ns-derivation`。
- `deploy/README.md:22-30` 动词表只补 `prune` 行（与 §八 契约表同批，属本 change 的动词面投影对齐，避免两份投影再度分叉）；该表其余行（`wait` / `test --collect` 已由 `ef9cb066` 落地）与派生口径小节 `:34-38` 不动——后者归 F-99 的 change（见 tasks 4.1 交接）。
- 不改 `./norms/`、`./skills/`、`deploy/`、`cli/`、`dev-notes/` 中的任何正文；[禁止] 新建 spec 或在 `openspec/` 建 `specs/` 目录（`AGENTS.md` §六.9）。

## Capabilities

### New Capabilities

无。本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`：改的是架构文档的契约投影与口径，不产生新的 spec 级行为（`AGENTS.md` §六.9 本仓不设 specs）。

### Modified Capabilities

无（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 系统模型 | `docs/architecture/system-model.md:131-133`（§八 扩展缝表的 deploy 行：权威指针 + 暴露差异；同文件元数据 `:157-158` 的「最后更新」） |
| 扩展与兼容 | `docs/architecture/compatibility.md:26`（§3.1 deploy port 动词行同口径）；`:30` 能力声明 / `:92` 一致性测试最小集是否连带调整 —— 待裁决 |
| 参考层 | `docs/reference/skill-map.md:180`（动词族投影行，同口径改写） |
| 项目落点 | `deploy/README.md:22-30`（补 `prune` 行，与 §八 契约表同口径；派生口径小节 `:34-38` **不改**，归 F-99） |
| 入口 | `deploy/deploy.sh:26-33`（**不改**；`wait` / `test --collect` 的 `--help` 可见性归 F-99） |
| 规范 | `./norms/AGENTS-deploy.md` §三 / §3.2（**不改**；作为本 change 的权威来源与判据指针目标） |
| 台账 | `dev-notes/issues.md:56`（F-89 关闭依据：本 change + 契约表对拍结果）、`:35`（F-53 状态联动）、`:59`（F-99 交接） |
| 守卫 | `python skills/_shared/tests/check_docs.py .`（docs 元数据 / 链接 / 旧 taxonomy，rc=0）；`openspec validate sync-deploy-port-verbs --strict`（当前 rc=0，`skip_specs` 已生效） |

关联台账：**F-89**（本条主症）、**F-53**（prune 判据四步，跨窗口交接）、**F-99**（异步族文档口径，同文件交接）、**F-162**（`dev-notes/issues.md:101`，同批入口契约断言漂移，仅作批次背景）。
