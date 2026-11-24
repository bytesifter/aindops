# Design

## Context

**观测事实（本树 2026-11-24 实读，逐条可指认）**

| 事实面 | 证据 | 状态 |
|---|---|---|
| deploy port 动词面权威 | `./norms/AGENTS-deploy.md` §三:80-94 —— 必备 **7 个动词**（`build`:82、`up`:83、`check`:84、`test`:85-87 / 89（含 `--layer static`:86、`--async`:87、`--collect`:89 三形态）、`wait`:88、`smoke`:90、`recycle`:91-92），可选 **2 个**（`warm`:93、`prune`:94） | 已完整 |
| 入口分发实况 | `deploy/deploy.sh:1909-1919` 八个分支：build / up / check / smoke / test / wait / recycle / prune | 已实现 |
| 入口 `--help` 可见面 | `deploy/deploy.sh:26-33` 七行（build / up / check / test / smoke / recycle / prune）；`--help` 走 `:1902` → `usage` | 缺 `wait` 与 `test --collect` 两形态（归 F-99） |
| `test` 子形态 | 同步 `verb_test`:1153；`--async`:1160；`--collect`:1161-1265；e2e 拒 `--async`:1168 | 已实现，离线用例覆盖见 `deploy/tests/entry-contract.test.sh:646,:658,:762,:1013` |
| `wait` 可用性 | `verb_wait`:1504，rc 词汇 0/1/2/3 与 NotFound 分型 `:1552-1563` | 已实现；本轮**未实跑**（本机无 POSIX bash，见 `openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:37`），可用性判定取「有实现 + 有离线用例」 |
| `prune` 状态 | `verb_prune`:1623-1653；候选为空集 → `not_applicable`（`:1638-1641`）；候选非空 → 显式「未执行 / 不应删（判据不可得）」（`:1648-1651`） | **可选动词已暴露、判据四步未落地**；archive 侧 6.1 部分完成 / 6.2 未勾（`openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:37-38`） |
| `warm` 形态 | `deploy/deploy.sh` 全文无 `warm`（grep 零命中）；`deploy/project.yaml:11` 生产镜像清单为空 | 端口级可选动词，**本 adapter 未暴露**（`./norms/AGENTS-deploy.md` §三 亦标可选） |
| 架构投影落后 | `docs/architecture/system-model.md:133`（五动词）、`docs/architecture/compatibility.md:26`（五动词） | 落后于上述实况 |
| 台账行号漂移 | 台账 F-89 证据指针写 `docs/architecture/system-model.md:116`（`dev-notes/issues.md:56`），实为 `:133` | 指针漂移，语义不变 |

**约束（决定改法，不是动机）**

- `docs/README.md:111`：[必须] 单一模型——五环 / 对象登记 / 6 权限 / 环间接口 / 扩展缝只在 `docs/architecture/system-model.md` 维护，其余文档做投影。
- `docs/README.md:110-113`：一文件一主题、不复制规则；`docs/README.md:24`：architecture 只回答系统模型与扩展边界，**不写逐步操作与代码级细节**。
- `docs/README.md:120` + `./norms/AGENTS-docs.md` §1.4:91：`docs/**` 页脚 [必须] 含「最后更新」与「版本」，版本写生效的**产品版本**（当前 1.3.0）。
- `docs/architecture/compatibility.md:15`：Port 的稳定契约含**动词**、输入、输出、证据、能力、失败态——动词是 Port 契约的一等要素，故它必须有可枚举、可对拍的表述。
- `AGENTS.md` §六.7：同一主题规则正文只在唯一权威文件维护；`AGENTS.md` §六.9：本仓 `openspec/` 不设 specs。

## Goals / Non-Goals

**Goals:**

- §八「稳定契约」列成为**指针 + 差异**形态：动词面唯一权威指向 `./norms/AGENTS-deploy.md` §三:80-94，列内只保留 adapter 层独有事实（暴露数量与例外动词状态）；[禁止] 在架构层出现第二份动词名清单。
- 同一主题在架构层的两份文档（`docs/architecture/system-model.md:133`、`docs/architecture/compatibility.md:26`）**同一口径**，不留互相抵消的第二说法。
- 契约表对 `prune` / `warm` 的状态**诚实**：区分「端口级可选」与「本 adapter 已暴露 / 未暴露 / 已暴露但判据待补」，[禁止] 呈现为已闭环回收通道（`./norms/AGENTS-deploy.md` §八）。
- 权威指针明确：§八 只声明「动词面权威指针 + 本 adapter 暴露差异 + 就绪状态 + 证据」这一层，语义 / 派生 / 退出码 / 判据指向 `./norms/AGENTS-deploy.md` §三 / §3.2。

**Non-Goals（设计层边界，超出 proposal 非目标的部分）:**

- [禁止] 在 `docs/architecture/` 展开动词语义（退出码词汇、`--branch` 派生规则、句柄格式）——那是规范与 `deploy/README.md` 的职责，展开即触犯 `docs/README.md:24` 与一文件一主题。
- [禁止] 在本 change 引入新的动词分类维度（如「消费面 / 运维面」）——无权威来源，见 Decisions D2 与 Open Questions。
- [禁止] 为动词面新建守卫脚本：本轮只做一次性对拍验收（风险见下），建守卫属代码变更且不在 F-89 落地方向。

## Decisions

### D1 「稳定契约」列改为「权威指针 + adapter 暴露差异」，不誊写动词清单

列内文本由三部分组成：① 动词面权威指针（`./norms/AGENTS-deploy.md` §三）与计数（必备 7 / 可选 2）；② 本 adapter 的暴露事实（分发动词 8 个 + 例外逐条：`prune` 已暴露 · 判据待补、`warm` 未暴露）；③ 既有「就绪状态 + 证据」两要素。

**提议形态**（示意，落地时按表格宽度裁剪）：

```text
动词面以 ./norms/AGENTS-deploy.md §三 为唯一权威（必备 7 / 可选 2）；
本 adapter 暴露 8 个分发动词，例外 = prune（已暴露 · 判据待补）/ warm（未暴露）；+ 就绪状态 + 证据
```

备选与取舍：

- 备选 A（列全 7 必备 + 2 可选的动词名）：**弃**。架构层会存第二份动词名单，每增删一个动词需改两处，与 `AGENTS.md` §六.7「同一主题规则正文只在唯一权威维护」直接张力；`docs/README.md:113` 亦要求不复制。
- 备选 B（只写「动词面见 §三」一句、不带任何 adapter 事实）：**部分采用**——指针是主体，但完全去掉计数与暴露差异会让 §八 失去 Port 速览价值，且丢失「本 adapter 缺 warm / prune 半成品」这一架构层独有事实。
- 采用：指针 + 计数 + 暴露差异。理由：无第二份清单（`AGENTS.md` §六.7 相容），且 adapter 事实仍可机械对拍（计数与例外逐条可验）。

### D2 强度分档采用权威自身的维度：必备 / 可选（不引入新分类）

分档依据 = `./norms/AGENTS-deploy.md` §三 的既有模态：`warm`:93 / `prune`:94 明标「可选」，其余为 [必须]。本 change 只以**计数**（必备 7 / 可选 2）与**例外动词**引用该分档，[禁止] 在 §八 逐名罗列。

备选：区分「消费面动词」（`check` / `test` / 证据类）与「运维面动词」（`prune` / `recycle` 等）→ **不在本 change 采用**。理由：① 该划分在 `./norms/` 无权威来源（未验证是否已有口径）；② 一个动词可同时被消费面与运维面使用（`recycle` 既被准出 / 准入消费、又是回收动作），边界不可判定；③ 引入新维度需改规范，属跨域且超出本条落地方向。该备选经 2026-11-24 裁决否决（见 Open Questions Q1）。

### D3 `prune` 标注「端口级可选 + 已暴露 + 判据待补」，且不提前宣称闭环

依据：`deploy/deploy.sh:1648-1651` 的自述（判据四步未落地，输出「未执行 / 不应删（判据不可得）」）与 archive `tasks.md:37-38`（6.1 部分完成、6.2 未勾）。

备选：等 F-53 判据落地后再一次性写 → **弃**。F-53 不在本迭代派发集（`dev-notes/feature/2026.11.24-entry-contract-convergence/README.md:5` 锁定 F-59 / F-131 / F-162 / F-99 / F-89），等待会使 F-89 与 F-53 互相阻塞；且「契约表追实况」本就是 F-89 的交付面。

### D4 `compatibility.md` §3.1 动词行与本 change 同批对齐

理由：`docs/README.md:110` 一文件一主题的推论——同一主题的多份投影若只改一处，读者面对的是两份互相矛盾的「权威」，判定成本高于单处错误。

范围限制：只改 `docs/architecture/compatibility.md:26` 一行；`:30` 能力声明（`build`/`deploy`/`smoke`/`recycle`/`rollback`）与 `:92` 一致性测试最小集属**能力协商词汇**与**最小覆盖集**（原文为「至少覆盖」），是否连带调整见 Open Questions Q2，本轮不动。

### D5 `docs/reference/skill-map.md:180` 按同一口径改写动词族列举

现状「入口动词族（build / up / check / smoke / recycle 等）」（`docs/reference/skill-map.md:180`）：有「等」兜底，但列举顺序与旧五动词一致，读者仍按旧集理解。本 change 按 D1 的口径改写该行的动词族部分（不改该表其他行、不动 `:138` 的另一行表述）。

### D6 与 F-99 的边界：`deploy/README.md` 动词表与 `--help` 均不由本 change 修改

- `deploy/README.md:22-30` 的九行动词表缺 `prune` 行，`deploy/deploy.sh:26-33` 的 usage 缺 `wait` / `test --collect`——同一动词面的两份投影各有缺口，但**归属按段落切分，不按文件切分**：README 动词表缺的 `prune` 行由本 change 补（与 §八 契约表同批，保持两份投影同步）；usage 的 help 可见性与 `--branch` 派生口径归 F-99 的 change（`document-async-verbs-and-ns-derivation`，`dev-notes/issues.md:59`）。
- 配对约束（防「两边都推给对方」的循环交接）：本 change [禁止] 改写 README 派生口径小节 `:34-38` 与 usage；F-99 [禁止] 改 README `:22-30` 动词表。两条约束成对写入两 change 的 tasks 交接点（本 change tasks 4.1）。
- 观测事实（供 F-99 复用）：F-99 落地计划中「动词表补 `wait` / `test --collect` 两行」的前提**已部分不成立**——该两行已在 `deploy/README.md:27-28` 存在；F-99 待补的是 usage 侧的 help 可见性与 `--branch` 派生口径，`prune` 行由本 change 承担。该结论 [必须] 随本 change 回写台账，[禁止] 在 change 内直接改 F-99 的台账行语义（归 `and-workitem-register` / 定级流程）。

### D7 文档元数据按 `docs/**` 规则刷新

每个被改的 `docs/**` 文件页脚：`最后更新` 刷为该次内容变更日期；`版本` 写**生效产品版本**（本树实读 `docs/README.md:124` 与 `docs/architecture/system-model.md:158` 均为 1.3.0；语义见 `./norms/AGENTS-docs.md` §1.4:91）。只有本次内容确实变更的文件才刷页脚，[禁止] 顺手刷未改文件。

## Risks / Trade-offs

- [Risk] 追平后仍会再次漂移（当前无守卫断言该单元格与 `./norms/AGENTS-deploy.md` §三 的口径一致）→ Mitigation：在 `tasks.md` 固化一次性对拍——指针可解析 + 必备 / 可选计数与 §三 相等 + adapter 暴露计数与分发实况相等 + 例外逐条可指认，作为台账关闭依据；「未建常驻守卫」作为已知缺口记在 Open Questions Q4，不擅自扩域。
- [Risk] 改为指针形态后，读者在 §八 看不到动词名，须跳一次 `./norms/AGENTS-deploy.md` §三 → Trade-off：接受。架构文档的职责是界定 Port 与 adapter 边界，不是誊写跨项目契约；计数与例外已保留「一眼可见」的部分。
- [Risk] 在 §八 单元格写作「计数 + 暴露数 + 例外」四要素后，表格可读性下降 → Mitigation：动词名保持简记形式、状态注记只用一个括号短语；若超宽则改为「分号 + 两行」形态，仍不展开语义。
- [Risk] `prune` 标「可选」可能被读成「入口可选、故可不实现」→ Mitigation：D3 的措辞同时给出「已暴露」与「判据待补」两事实，并在 tasks 中要求对拍 `./norms/AGENTS-deploy.md` §三:94 的可选标记原义。
- [Risk] 与 F-99 的交接若在合并顺序上颠倒，可能出现 README / usage 先改而契约表后改的中间态 → Mitigation：契约表改动**不依赖** README / usage 改动（两者各自独立可合）；交接只涉及同一事实的两处表述，不涉及同一文件。
- [Risk] 台账证据指针漂移（`:116` → `:133`）若只在本 change 内修正，其他在途 change 的同类指针仍会漂 → Trade-off：本轮只修 F-89 指针（归口纪律：一次一条），系统性指针治理不属本条。

## Migration Plan

纯文档变更，无部署动作；回滚 = 逐文件 `git revert`。

1. 改 `docs/architecture/system-model.md:133`（§八 deploy 行）与同文件页脚。
2. 改 `docs/architecture/compatibility.md:26` 与同文件页脚（`:139` 最后更新）。
3. 改 `docs/reference/skill-map.md:180` 与同文件页脚（`:201`）。
4. 每步后跑 `python skills/_shared/tests/check_docs.py .`（元数据 / 相对链接 / 旧 taxonomy 残留），rc≠0 即停。
5. 末步对拍：§八 单元格含 `./norms/AGENTS-deploy.md` §三 指针，且必备 / 可选计数与 §三 相等；adapter 暴露计数 = `deploy/deploy.sh:1909-1919` 的分发分支数（8）；例外（`prune` 判据待补 / `warm` 未暴露）逐条与实况一致；旧串 `build / up / check / smoke / recycle` 在三份文档零命中；`openspec validate sync-deploy-port-verbs --strict` rc=0。

## Open Questions

- **Q1（已裁决 2026-11-24，采纳 B）**：「稳定契约」列采用「权威指针 + adapter 暴露差异」，不列全动词名，亦不引入「消费面 / 运维面」分族（理由见 D2）。原待裁决项关闭；若后续要分族，须另立 change 并同步改 `./norms/AGENTS-deploy.md` §三 的模态分组。
- **Q2（人裁决）**：`docs/architecture/compatibility.md:30` 能力声明（`build` / `deploy` / `smoke` / `recycle` / `rollback`）与 `:92` 一致性测试最小集是否要随动词面扩展？本轮判断为「不动」（能力协商词汇 ≠ 动词面；`:92` 原文为「至少覆盖」）。
- **Q3**：`docs/architecture/system-model.md:137` 的「观察项：… `test` …」与 deploy port 的 `test` 动词是否需要在 §八 加一句消歧（观察项 = 独立的测试维度 Port，deploy 的 `test` = 证据产出的载体动词）。当前未加，属可后补的表述优化。
- **Q4**：是否建立常驻守卫（断言 §八 稳定契约列与 `./norms/AGENTS-deploy.md` §三 动词集相等）——本 change 明确不建，理由见 Risks 第 1 条。
