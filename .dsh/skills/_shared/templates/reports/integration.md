# integration 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`；正文骨架见 `../integration-report.md`。
- 消费者：人 / 审计。

## envelope

按 `report-contract.md` §三；`subject` = 本轮合并 / 归档对象。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：要点 + 各动作小节 + 节尾说明。
- 交接面：合并门禁与合并、变更归档、收口提交与发布、master 集成验证、未合并（原因）的固定列。
- 机器读面：无。

## sections（必填）

1. 要点
2. 合并门禁与合并
3. 三件套语义对齐（AI 判定）
4. 变更归档
5. master 收口提交与发布
6. master 集成验证结果
7. 未合并（原因）
8. 内容面审计
9. 异常

## tables

- 合并门禁与合并：`分支 | 迭代 | change | 计划表态 | 三件套 | 门禁结果 | 合并结果 | 推送`
- 变更归档：`change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库`
- 收口提交与发布：`目录 | commit message | 推送 | 备注`
- 集成验证：`项 | 状态 | 结果`
- 未合并（原因）：`分支 | 迭代 | change | 计划表态 | 未合并原因`

## enums

- 门禁：`过` / `未过(<reasons>)`
- 合并：`已合并(--no-ff, <sha>，形态 ok)` / `未合并` / `冲突停` / `形态异常(<reason>)`
- 验证状态：`已执行` / `未执行(不适用)` / `未执行(待 T2)`

## path

`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`。

## lifecycle

`t1-t2`：T1 骨架（结构 + 门禁/归档/收口判定 + §九 四行 `未执行(待 T2)`）；T2 只填空与追加，[禁止] 改写 T1 判定。

## source_template

`../integration-report.md`。

**最后更新**：2026-11-13
**版本**：2.0
