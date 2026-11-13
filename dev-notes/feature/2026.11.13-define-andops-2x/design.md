# 迭代技术方案：2026.11.13-define-andops-2x

- 分支：feature/define-andops-2x
- 批次：2026.11.13

## 背景与约束

- 1.x docs / skills / norms 存在四套并行 taxonomy；同一判定、盘点、登记、报告在多处重复。
- 2.x 工作树基于 tag `v1.1`；docs 原地重写，1.x 不并存。
- 本仓 `openspec/` 不设 specs；change 声明 `skip_specs: true`。
- 安全红线：不改部署入口动词、不合并 qualify/admit、不合并 5 审计。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 5 条线 + 8 条缝 | 对象生命周期决定 owner / gate / 证据 | A/B/C 作为环境子线，不作全系统主轴 |
| D2 | 6 档权限 + mode 级类型 | 类型属于 mode，skill 是包 | skill 级二分会误判 machine-manage / tidy |
| D3 | 保留 14 skill，提炼 assessor / ledger，盘点归一 | 消除重复判断与登记 | 全量改名/拆分成本高，不解决根因 |
| D4 | 判定器出建议不出 allowed | 能力不做 gate，流程持放行 | 合并进引擎无法承载语义 |
| D5 | 报告契约族，不建生成 skill | 渲染/校验机械层归脚本 | 生成 skill 是薄壳或 god skill |
| D6 | core 指针 + business 副本 | core 单源，business 可改 | 全量复制 core 会漂移 |
| D7 | docs 6 类、原地重写 | 统一四套 taxonomy | docs/v2 并存会长期双轨 |
| D8 | P0-P7 分阶段 | 大重构需阶段门 | 一把梭风险不可控 |

## 关键取舍

- 不合并 qualify/admit：入口与写权限是安全边界；只提取共享判定器。
- 不合并 5 审计：判据域不同；只共享报告 envelope。
- 环境盘点归一但不删除：tidy / discard 仍按权限分属，只把 observe/assess 收单源。
- CLI business norms 哈希落 `norms/business/.andops-norms.json`（不塞部署 manifest），避免装配面清单混责。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
