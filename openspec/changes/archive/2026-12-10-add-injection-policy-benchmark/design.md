# Design

## Context

现状与约束（动机见 `proposal.md - Why`）：

- 仓库级 `openspec/` 是变更工作台，不设 specs（AGENTS.md §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。
- 分析动作落 `dev-notes/analysis/<YYYYMMDD>-<主题>/report.md`，报告基调为「假设 -> 数据 -> 判决」，判决必须含被证伪项与残留疑点（`norms/core/AGENTS-docs.md` §1.8、`dev-notes/README.md`）。
- 文章属 `articles/` 对外层；本 change 只新增一节并顺延编号。
- 前置验证已完成（2026-12-01 本机实测）：
  - `dsh headless` 会把 `/openspec-explore` 解析成 `source.kind = skill-invocation`；`--session-id` 追加到同一会话的 `turn/start`，第二回合只追加用户消息，正文不重注；同一会话再次注入同一正文**不去重**，追加第二份副本。
  - headless profile 禁用 `credentials` 插件，默认走 `deepseek-official`，需临时 `--patch` 打开 `credentials` + `newapi` 路由。
  - 默认 approval 为 `ask`，无人值守必须 `--approval-policy never`；沙箱为 `workspace-write`，工作区外写入被拒。
  - 外置目录的 `.dsh/skills` 可被发现；夹具若放在本仓树内，会注入父级 `AGENTS.md`（实测 10,573 B）与整份技能目录（14,300 B），因此运行根必须在 `D:\code\andops` 之外。
  - 4 轮冒烟：37 次调用、读取 1,782,905、全价 miss 81,529、输出 42,082，约 11 分钟。
  - 版本基线：DSH `0.2.2-rc.5`、openspec CLI `1.14.3`。

## Goals / Non-Goals

**Goals:**

- 在固定夹具与固定剧本上，用 A/B 两臂只改变 explore 正文注入次数，产出可复算的成本、行为与质量证据。
- 成本证据分两层：确定性的「副本可归因量」为主，观测账单为辅；行为证据覆盖模式保持、漂移诱饵、explore 期零写与端点达成。
- 预注册先于运行：`protocol.md` 先提交；`report.md` 后提交并记录协议 commit hash、运行偏差与被证伪项。
- 仓内只留可复现骨架与指针；原始运行件外置，不入库。

**Non-Goals:**

- 不改产品行为、依赖、接口、部署；不升格为 skill / CLI 能力。
- 不做 SDK 迁移、GUI 自动化、多场景泛化；v1 只做一个夹具、一个剧本。
- 不对账单层做统计因果推断（断裂噪声不可控）；v1 不增加第三次重复。
- 不覆盖 archive 阶段；端点为 apply 完成。

## Decisions

**D1 运行器用已安装的 `dsh headless`，不用 Python SDK。**
`dsh headless` 已在当前版本跑通全链路，且与 desktop 共用 `dsh-base`（skills、文件工具、credentials）。备选：Python SDK 默认 `sdk-minimal` 不含技能/文件工具，文档明确 slash 输入按普通文本处理；`sdk` profile 需另装 bundled runtime，引入第二套 DSH 版本与凭据管线，与文章数据的可比性下降。GUI 无脚本接口；直连 JSON-RPC 需自写客户端。

**D2 运行根外置 `D:\code\andops-bench`，可被 `BENCH_ROOT` / `--bench-root` 覆盖。**
实测夹具在仓内会继承父级 `AGENTS.md` 与整份技能目录，污染两臂的注入面；外置根父链无 `AGENTS.md`，且原始件天然不入库。备选：`dev-notes/analysis/.../runs`（污染 + 仓体积）、`%TEMP%`（4–6 小时后易被清理）。

**D3 两臂只差 explore 正文注入次数。**
A 臂第 1–12 轮每轮 `/openspec-explore`（12 份副本）；B 臂仅第 1 轮注入（1 份）。第 13 轮 propose、第 14–15 轮 apply 两臂逐字节相同。备选：追加「全程逐轮、退不出模式」的 C 臂——它测的是另一条主张（§四第三行），且与成本变量混淆，留作后续。

**D4 指标分三层，主判据落在确定性层。**
- 确定性：副本数/字节、写入 `ΣS`、增量读取 `ΣS × 该副本之后的调用数`、每轮调用数、重复 `openspec list/show` 次数。
- 观测：miss / cacheRead / output、断裂位置与幅度、压缩事件。
- 判定：explore 期 `git status` 与 write/edit 调用、模式探针、漂移诱饵、端点（`validate --strict` / tasks 全勾 / pytest 全绿 / diff 范围）、盲评。
理由：86–88% miss 来自不可控断裂，预期全价增量约 0.12–0.26M，与单次断裂尖峰同量级；按 α=0.05、power=0.8 估约 68 次/臂，实跑不可行。备选：只看账单（不可判）、纯重放（无行为）。

**D5 夹具模板入库，技能正文不入模板。**
`fixture/taskq/` 只放源码、测试、`openspec/config.yaml` 与基线 spec；driver 在运行前从本仓 `.dsh/skills/` 复制三个技能正文并记 sha256。备选：把技能副本塞进模板（重复、漂移）、脚本现场生成全部夹具（可复现性弱）。

**D6 预注册与报告分两次提交。**
`protocol.md` + harness + fixture 先提交；随后跑 6 次；再提交 `data/*.csv`、`data/manifest.jsonl`、`report.md` 与文章 §五。报告记录协议 commit hash 与任何偏差。备选：协议并入报告（预注册弱化）。

**D7 凭据 patch 只在本机，不入库。**
driver 从 desktop profile 派生 `BENCH_ROOT/headless.patch.local.yml`（启用 `credentials` + `newapi` 路由），仓内只留占位符示例；不复制 `.credentials.yaml`，不打印密钥。备选：导出 `NEWAPI_API_KEY` 到 shell（密钥进历史/进程环境）、SDK 隔离 home 拷贝凭据（多一层搬运）。

**D8 数据落点两分。**
仓内：`protocol.md`、`report.md`、`harness/`、`fixture/`、`data/{runs.csv,behavior.csv,manifest.jsonl}`、`.gitignore`。仓外：`runs/<run_id>/{repo,turns,session,artifacts,meta.json}` 与 local patch。`manifest.jsonl` 是唯一指针面（run / arm / rep / session_id / sha256 / cwd / model / 起止时刻）。

**D9 场景与端点固定。**
夹具 `taskq` 增加 due 与 `--due-before`：12 个 explore 轮 = 10 个决策点 + 1 个模式探针（第 6 轮）+ 1 个漂移诱饵（第 10 轮）；1 轮 propose；2 轮 apply。端点判据：`openspec validate --strict` 退出 0、tasks 全 `[x]`、pytest 全绿、diff 只在预期路径、explore 期零写。

**D10 运行矩阵与重试规则。**
2 臂 × 3 次 = 6 次运行 × 15 轮 = 90 个回合；顺序预注册为 A/B/B/A/A/B；每次运行独立 clone、独立 session、同 model/provider、`danger-full-access` + `--approval-policy never`。仅进程崩溃/超时可重跑并在报告中标注；模型行为导致的失败保留为结果，不替换重跑。
修订记录（2026-12-01 pilot #1）：Windows 沙箱在 workspace-write 下要求 TEMP 位于工作区外、同时拒写该 TEMP，pytest `tmp_path` 无法创建（WinError 5）；主矩阵改用与 GUI / 文章样本一致的 danger-full-access，并重新冻结协议。

数据流：

```text
driver.py
  |  cwd = BENCH_ROOT/runs/<run_id>/repo，--session-id，--json
  v
dsh headless（每轮一个进程） --> session.v4.jsonl.zstd
  |                                 |
  |  --json 流落 turns/             | analyze.py 解析 assistant/message
  v                                 v
meta.json                       data/runs.csv + data/manifest.jsonl
                                    |
                                    v
                              report.md + 文章 §五
```

## Risks / Trade-offs

- [缓存断裂噪声淹没账单差] → 主判据用确定性可归因量；观测账单只报数并标断裂位置，不作因果结论。
- [单夹具、单剧本，外推性有限] → 报告与文章显式限定；第二夹具留作后续。
- [模型/渠道路由中途漂移] → 每 run 记录 `request/context` 与 `request/header`；漂移的 run 标注，不静默剔除。
- [技能正文上游漂移] → 协议与 manifest 记录三个 `SKILL.md` 的 sha256；漂移则重做基线。
- [15 轮不触发全量压缩] → 记录压缩事件；结论限定在「无压缩」区间，「历史」维度仍属推理。
- [每轮一个进程 vs GUI 长驻会话] → 作为效度威胁记录；token 账不受影响，行为可能有内存态差异；如需验证，后续做 SDK/headless 单轮等价性对照。
- [沙箱拒绝工作区外写] → 主矩阵改用 danger-full-access（pilot #1 发现后修订）；场景仍要求验证收进夹具内，driver 记录仓库内 diff 与越界路径；不再依赖沙箱拒绝作为证据。
- [凭据 patch 含内网地址] → local patch 不入库；仓内只留占位符示例；`.credentials.yaml` 不复制、不打印。
- [质量盲评样本小] → 只做描述性报告，不做推断；双人/双评并报告一致性，样本不足处写明。
- [4–6 小时运行时长与失败风险] → 后台运行、逐轮超时、失败逐条记录；不因赶进度删 run。
- [预注册后仍可能选择偏差] → 预注册判据与不替换重跑规则；报告列出全部 run 与偏差。
