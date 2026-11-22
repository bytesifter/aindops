# 迭代技术方案：docs-restructure

- 批次：2026.11.22

## 背景与约束

- 三个 change 同一分支承载：模型（A）→ 文档结构（B）→ 产品理念（C），B / C 消费 A 的三部分措辞与 `concepts/` 落点。
- 本轮无运行时代码行为变化：改的是模型声明、文档类型 / 落点、概念文档、CLI 包描述文案；`norms/AGENTS-docs.md` 有规则变更（reference 落点 + 契约落点）。
- 测试单元：`andops`（unit）、`cli`（unit）；static `shell-syntax` 已声明（`deploy/project.yaml`）。
- 目标机 101；环境层按 `deploy/envs/` 装配。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 环三部分命名「调用面 / 执行面 / 判据面」；判据面只放规范 / 契约指针；闭环仍按 charter §五 八项 | 避免与 Z 层「能力 = 格子」同词两义；避免第二套闭环判据 | 用「skill / 能力 / 规范」→ 同词两义，否决 |
| D2 | `docs/README` §2 保留六类行 + 规范类型列；契约族迁 `reference/contracts/` | `check_docs` 的 `DOC_TYPES` 硬断言；§1.2 明写接口契约不属架构 | 换 norms 六类 → 改 checker + test，扩大面，否决 |
| D3 | `technical/` 改 `<topic>/README.md`；windows 手册迁 host 证据 | §1.7 硬规则；手册含主机名 / 内网 IP / 个人路径（§1.4） | 改占位符留 docs → 仍占产品文档位，否决 |
| D4 | 产品理念落 `docs/concepts/product-philosophy/`，`真值锚：精确端`；标题改「可判定的产研活动闭环」 | 坐标会换、判据不变；标题表达活动环 + 可判定，不含身份标签 | 保留旧标题 → 无差异化；AI-native → 回退 3.0 裁决，否决 |
| D5 | 测试口径：unit `needed`（andops / cli），systest / e2e `not_needed` | norms 改动与 checker 回归需 unit 覆盖；无服务 / 入口行为 | 全 `not_needed` → 放弃 norms 回归证据，否决 |
| D6 | 单分支 `feature/docs-restructure` 承载三 change，按 A → B → C 顺序提交 | 迭代与 change 多对多；准入按 change 清单反查 | 每 change 一分支 → 三次收口，成本高，否决 |

## 关键取舍

- 接受 `windows-frontdoor` host 标签暂定：真实 `<hostname>` 未定，先落 host 证据，follow-up 收敛。
- 接受 `charter` 类型待裁决：`docs/README` 标「待裁决」，不在本轮发明类型。
- 接受 `mode-matrix` 路径不动：`check_norms` 的计数断言写死该路径（F-146）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |

**最后更新**：2026-11-22
**版本**：0.1
