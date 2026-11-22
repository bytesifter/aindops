# Proposal：收口证据链闭合（C 表闭集 / static 回传 / unit 隔离 / 报告体例）

## Why

收口链（准出 → 准入 → 归档）的证据面有四处结构性缺口，每一处都在本轮或前几轮实测发生，且都会让「证据」变成不可复核的文书：

- **C 表不满足契约闭集**：迭代 C 表 9 行共产 18 处违规——`object_type` 用 A 表外值 `evidence`、`job` 行 owner 写 `repo`（A 表 = `machine`）、`state` 用自由词（`ready` / `committed` / `collected` / `pushed` / `unhandled`）、`next_action` 写自由文本；`check_lifecycle_object_list.py` **rc=1 却不在准出门禁面**，准出照过、由 admit 手改才转绿（前两迭代同样由 admit 重写）。C 表是报告与审计的唯一下游输入（契约 §四），自由词使「admit 后 ephemeral 必须终态」只能靠人读（F-98）。
- **static 原始件未回传**：`test --layer static` 的 `runs/` 0 文件，目标机工作树留 3 批次 6 件未跟踪（本轮由 admit 手动 `scp` 补回，否则回收即唯一副本丢失）；`verify-standards.md` §7.1 只写层证据与 systest/e2e 口径，**没有 static 批次**的收证义务（F-105）。
- **T2 unit 段与常驻部署抢同一台机器**：`integration-standards.md` §8.3 序列（ensure-ready → unit → build → up）未要求 unit 前拆掉目标 ns 上一轮部署；同一份代码 T2 侧 unit 墙钟被 master ns 常驻负载支配（582s vs feature 侧 390s），耗时不可解释、不可当基线（F-101）。
- **报告骨架与 schema 三处漂移**：schema 声明 7 必选节（第 7 = 实施发现 + 去向 / 待登记清单），正文骨架缺该节、另多「阶段耗时与目标」「图例」两节且插乱节序；同一「内容面审计」表 schema 5 列、骨架 4 列；`report-contract.md` 声明的 validator 从未执行，漂移无守卫（F-66）。

四条同属「收口链证据」且文件面集中在 `verify-standards.md`、`integration-standards.md`、`templates/`、`check_lifecycle_object_list.py`——一次改完才能让「准出产出即合规」，而不是每轮由 admit 返工。

## What Changes

- **C 表按契约闭集产出**：`verify-standards.md` 增「C 表按契约 §4 闭集产出」判据；**准出前置接线 `check_lifecycle_object_list.py`（红即不放行）**；模板示例值改闭集词表（[禁止] 自由词示例）。
- **static 批次纳入收证**：`verify-standards.md` §7.1 明文把 `static` / `checks` 批次纳入回传义务；准出前置断言「`runs/` 与目标机集合相等」（文件名集合 + 逐件 blob，判据同 §7.1 ③），不等即红。
- **unit 段环境隔离**：`integration-standards.md` §8.3 增「unit 前经入口 `down` 拆上一轮部署（只拆服务、不删 ns）」；无法 `down`（含入口未暴露该动词）→ 记「竞争环境」并标注该轮耗时不可作基线；不改证据形状 / 指纹 / 门禁判据。
- **报告骨架对齐 schema**：`templates/qualify-report.md` 骨架对齐 schema 三处（补第 7 必选节、删/降两节、审计表列数一致）；`report-contract.md` 的 validator **要么真实接线到准出前置、要么删掉 `[必须]` 声明**（二者择一留痕）。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改收口证据与报告体例，属实现面，无 spec 级行为声明）。

### Modified Capabilities

- 无。

## Impact

- **标准**：`skills/and-feature-qualify/references/verify-standards.md`（§7 C 表闭集与 static 批次、§7.1 回传断言、闸门接线）、`skills/and-feature-admit/references/integration-standards.md`（§8.3 序列 + 一处 §8.3 重号需顺手修）、`skills/_shared/references/report-contract.md`。
- **模板**：`skills/_shared/templates/qualify-report.md`（三处对齐）。
- **引擎 / 检查器**：`skills/_shared/tests/check_lifecycle_object_list.py`（接线面与断言口径）、`skills/_shared/tests/test_*`（新增用例）。
- **入口**：`deploy/deploy.sh`（`test --layer static` 的 `--collect` 回传路径核验；若缺动词则按 §7.1 记缺口而非改契约）。
- **台账**：F-98、F-105、F-101、F-66（本批已锁定，承接 `2026.11.22-skill-evidence-engine`）。
- **风险**：C 表接线到准出前置会让现存违规件立刻红——本轮迭代本身要先补 C 表才能自洽；目标机不可用时 static 回传断言只能记 `not_executed`（如实记录，不伪造绿）。
