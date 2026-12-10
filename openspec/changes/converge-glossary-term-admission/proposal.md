# Proposal

## Why

术语面三处对撞 / 自违约（F-192）：

1. **词表 §四 自违约**：`AGENTS-glossary.md` §四 明定「新增同义自造词 [禁止]；确需新术语时 [必须] 先在本表登记」，却只把五个限定词（执行载体 / 承载形态 / 承接态 / 行为面 / 迭代载体）写成示例句，表内无对应行——规则首日样本即违自设纪律。
2. **「通道」双义**：`safety-redlines.md` §三 同节内，「选定一个通道」指删除执行方式（git vs 宿主入口），「三条删除通道」指内容可还原性路径；两套分类同词，读者无法判定所指。
3. **`CARRIER` 与「执行载体」对撞**：`readiness-standards.md` 把机器键 `CARRIER` 括注为「执行载体属应用 runtime」，而词表「执行载体」专指测试 runner——两个命名空间的词被混用。
4. **「承载形态」双义**：`system-model.md` §3 用「承载形态」指三部分落点（skill / 机制 / 判据），§7 又用它指 skill / entry / CLI；§2 还说三部分是「内部载体结构」，把机制脚本 / 规范也算成「载体」，与 §3 禁令相冲。

## What Changes

- `AGENTS-glossary.md` §四 增**限定词表**（5 行：术语 / 类型 / 一句话辨识 / 权威），把五个限定词正式登记；纯导航引用加「本地完整表述」注记，避免新增跨层 advisory。
- `safety-redlines.md` §三：「选定一个通道」改为「选定一种删除执行方式」，与「三条删除通道」（可还原性路径）分开。
- `readiness-standards.md`：`CARRIER` 括注改为「应用运行物载体，属应用 runtime；[禁止] 与测试「执行载体」混用」。
- `system-model.md`：§3 表列「承载形态」改「落点」，§2/§3 的「内部载体结构 / 内部载体」改「内部结构」；「承载形态」专指 §7 的 skill / entry / CLI。
- 相关页脚刷新；`safety-redlines.md` 核心快照再生 + `.dsh` 镜像同步。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；术语索引与文档表述修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上。）

## Impact

- `norms/core/AGENTS-glossary.md`、`norms/core/safety-redlines.md`、`norms/flow/readiness-standards.md`、`docs/architecture/system-model.md`。
- `skills/_shared/references/safety-redlines.md`（生成快照）、`.dsh/` 镜像。
- 无代码 / checker 改动；`check_norms` 保持 0 error / 12 warning（未新增 advisory）。

## 触碰路径

```text
norms/core/AGENTS-glossary.md
norms/core/safety-redlines.md
norms/flow/readiness-standards.md
docs/architecture/system-model.md
skills/_shared/references/safety-redlines.md
```
