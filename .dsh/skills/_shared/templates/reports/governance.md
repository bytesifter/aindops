# governance 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`；正文骨架见 `../governance-report.md`。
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
2. 项目总览
3. 游离态固化
4. 清理审计（只读）
5. 派生残留对账（只读）
6. 会话回收
7. 应用制品 / 缓存占用分析
8. 结果

## tables

- 候选对象（未合并）：`对象 | 类型 | 尖端 SHA | 主要内容 | 建议`
- 已合并载体残留（无主）：`对象 | 尖端 SHA | 归属 | 处置`
- 派生残留（无主）：`ns / 镜像 | 归属分支 | 判据 | 处置`

## enums

- 候选分类：`A 已并入` / `B 有现场` / `C 孤儿`
- 处置：`保留` / `交 discard` / `已回收`

## path

`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`。

## lifecycle

`overview-then-result`：动手前先落总览节，结果节后补。

## source_template

`../governance-report.md`。

**最后更新**：2026-11-13
**版本**：2.0
