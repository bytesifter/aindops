# governance 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义**交接契约**（必填节 / 可选节 / 三张交接表列）；envelope / 生命周期 / 校验见 `../../references/report-contract.md`；**人读长尾节的结构权威在正文骨架** `../governance-report.md`，本文件不追其增删。
- 消费者：`aind-feature-discard` / 人。

## envelope

按 `report-contract.md` §三；`subject` = 项目 / 治理轮次。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：结论页（5 秒扫读）+ 各动作小节。
- 交接面：稳定小节 `候选对象（未合并）` / `已合并载体残留（无主）` / `派生残留（无主）` 的固定列。
- 机器读面：无。

## sections（必填）

1. 要点
2. 总览
3. 候选对象（未合并）
4. 派生残留（无主）
5. 已合并载体残留（无主）
6. 结果

## sections（可选）

- 残区
- 目标机分支残留（无主）
- 已归档会话（可删候选）
- 幽灵会话（工作树已不在磁盘）
- 目标机游离工作树（detached / 非工作树目录）
- stash 残留
- 生命周期对象清单
- 体积预算（测量 · 软监控）
- 动作结果（证据）

- 可选节由正文骨架与 `aind-env-tidy` 内部标准决定增删，本 schema 不强制、不校验其顺序。

## tables

- 候选对象（未合并）：`对象 | 类型 | change | 未合并原因`
- 派生残留（无主）：`对象 | 归属分支 | 判定依据 | 丢失清单摘要`
- 已合并载体残留（无主）：`对象 | 类型 | 尖端 SHA | 未收敛项`

- 三张表是 `aind-feature-discard` 的消费契约：[禁止] 改表名或列语义。候选表含会话等非 git 对象，故不设「尖端 SHA」列。

## enums

- 候选分类：`A 已并入` / `B 有现场` / `C 孤儿`
- 处置：`保留` / `交 discard` / `已回收`

## path

`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`。

## lifecycle

`overview-then-result`：动手前先落总览节，结果节动手后补落；结果节非空为报告完成前置（`../../references/report-contract.md` §五）。

## source_template

`../governance-report.md`

**最后更新**：2026-12-09
**版本**：2.1
