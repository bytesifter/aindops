# Proposal

## Why

`articles/skill-invocation-discipline.md` 的核心结论——每轮重注技能正文会在历史里叠加副本、成本可归因、正确用法是「注入点等于状态迁移点」——目前只有观测性证据：一条 560 次调用的会话加 88 个会话的扫描。它证明了副本存在与量级，但没有对照组，回答不了三个可证伪问题：每轮重注到底多付多少、仅迁移注入是否安全、重注是否会诱导重复入口检查。

本 change 提供一套预注册、两臂、可复跑的基准，给文章补上受控证据与可复算账单。

## What Changes

- 新增分析动作 `dev-notes/analysis/20261201-skill-injection-benchmark/`：
  - `protocol.md`：预注册（假设、两臂、15 轮剧本、指标、判据、运行矩阵、预测）；
  - `report.md`：数据与判决（含被证伪项、残留疑点、效度威胁、复算入口）；
  - `harness/`：`driver.py`（headless 驱动）、`analyze.py`、`replay.py`、`prompts.json`、`headless.patch.example.yml`；
  - `fixture/taskq/`：夹具模板（源码 + 测试 + openspec 配置；不含 `.dsh/skills` 副本，运行时从本仓复制并记 hash）；
  - `data/`：`runs.csv`、`behavior.csv`、`manifest.jsonl`（run / session / sha256 指针面）。
- 固定场景：`taskq` 增加 due 与 `--due-before` 过滤；12 轮 explore + 1 propose + 2 apply；两臂只在 explore 正文注入次数不同（A 逐轮 12 次 / B 仅首轮 1 次），其余逐字节相同。
- 仓外运行根 `D:\code\andops-bench`（`BENCH_ROOT` / `--bench-root` 可覆盖）：每 run 的夹具副本、session 日志、`--json` 流、artifacts 落此；仓内只留 manifest 指针，原始件不入仓。
- 文章 `articles/skill-invocation-discipline.md` 新增 §五「对照实验：同一剧本，两种注入策略」，现 §五→§六、§六→§七，并链接到 `report.md`。
- 产出三类证据：确定性指标（副本写入、增量读取、每轮调用数、重复入口检查次数）；观测账单（miss / cacheRead / output；断裂位置与幅度）；行为与质量（explore 期写文件、模式探针、漂移诱饵、端点达成、盲评）。

## Capabilities

### New Capabilities

- 无。本 change 不改变产品行为：产物是分析报告与文章章节；仓库级 openspec 工作台不设 specs（AGENTS.md §六.9）。`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 新增 `dev-notes/analysis/20261201-skill-injection-benchmark/**`（分析动作产物；`harness/` 为一次性分析工具，不升格为产品能力）。
- 修改 `articles/skill-invocation-discipline.md`（新增一节并顺延编号）。
- 仓外运行根 `D:\code\andops-bench`：不入库、不纳入发布；运行需本机 headless 凭据 patch（`newapi` 路由），patch 不入库。
- 不改 `norms/`、`skills/`、`cli/`、`deploy/`、`openspec/specs/`；不改产品接口、依赖与部署。
- 记录性版本基线：DSH `0.2.2-rc.5`、openspec CLI `1.14.3`、三个 skill 正文 hash；若漂移则重做基线。
