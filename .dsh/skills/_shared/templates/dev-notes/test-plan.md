# 迭代测试计划模板（dev-notes/<迭代>/test-plan.md）

本模板是**迭代测试计划（test-plan）结构的唯一权威**——`./norms/flow/AGENTS-test-flow.md` §1.1 只声明义务与判据口径 + 指针，不复述本节小节清单；准出与合并门禁按本文件骨架的二级标题集合与占位判定。

引用基准：AndOps 仓库根（规范引用按仓库根解析）。

**三段契约**：

1. 本段（fence 外）为说明与填写规则，**不参与判据**；
2. 骨架 fence 内为骨架，门禁只取其中的二级标题（`## `）集合；
3. `<占位>`（角括号）表示**未填**——某节去掉纯占位行后为空，即判该节未填（视同空壳，门禁阻断）。

**嵌套 fence 约定**：骨架自身含 `test-stances` 表态段 fence，故**外层骨架 fence 用 4 个反引号**（````markdown）。解析只认顶层 fence——关闭行必须是**恰好 4 个反引号**，内层 3 个反引号不构成关闭。**抄写时只复制骨架内层内容，不要复制外层这 4 个反引号。**

[必须] 「分层表态」节内含 §1.3 机器读表态段（` ```test-stances `），三层逐层表态；`not_needed` 必须带非空理由（空理由视同 `needed`）。

**受众面**（三面定义见 `norms/AGENTS-writing.md` §11.1）：**机器读面** = 骨架 fence（`docs_triad` 门禁机械读取：二级标题集合与占位判定；含 `test-stances` 机器读表态段）；**人读面** = 正文各节；交接面 = 无。声明行 [必须] 置于 fence 外（不扰动判据）。

````markdown
# 迭代测试计划：<迭代名>

- 分支：<feature/全 ref>
- 批次：<YYYY.MM.DD>

## 覆盖取舍

- <按「验证成本 x 风险」决定各层范围与取舍依据>

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
  - layer: systest
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
  - layer: e2e
    stance: <needed / not_needed>
    reason: "<理由；not_needed 必填>"
```

## 通过标准

- <每层「通过」的可判定标准，先于实现锁定>
````

## 填写规则

- **覆盖取舍**：写清为什么这样分层的取舍，不复述表态段。
- **分层表态**：唯一被门禁机器读的节；三层都要表态，`not_needed` 带非空理由。整节 [禁止] 留占位。
- **通过标准**：每层给可判定标准（命令 / 计数 / 阈值），先于实现锁定。
- 文档 / 规范型迭代只需表态段三层 `not_needed`（各带非空理由），不要求测试设计正文。

**最后更新**：2026-11-08
**版本**：0.1
