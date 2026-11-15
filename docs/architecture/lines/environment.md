# 环境线

## 1. 定位与读者

- **本文**：环境线的**线契约**——对象、状态、owner、门、证据、缝。系统模型见 [`../system-model.md`](../system-model.md)。
- **读者**：环境治理、机器、项目接入作者。
- **不覆盖**：部署域规则见 `norms/AGENTS-deploy.md`；回收判据见 `skills/_shared/references/reclaim-contract.md`。

## 2. 对象与状态

```text
机器 / 项目 / worktree / 分支 / 会话 / ns / 镜像 / Job / runtime
裸机 -> 就绪 -> 装配 -> 部署 -> 运行 -> 空闲 -> 残留 -> 回收
```

## 3. Owner 与门

| 阶段 | owner | 门 | 证据 |
|---|---|---|---|
| 机器供给 / 修复 | `and-machine-manage`（能力/流程） | 确认 / G7 | 机器结果 |
| 项目就绪 | `and-env-ready`（能力） | 确认 | 就绪报告 |
| 盘点 | `and-worktree-audit`（能力） | 无 | 环境盘点报告 |
| 看管 | `and-env-tidy`（流程） | 信号 / 人工 | 治理报告 |
| 废弃 | `and-feature-discard`（流程） | 人工 / 复验 | 废弃报告 |
| 本地环境 | `and-localenv-govern`（流程） | 风险 / 提权 | 本地报告 |

## 4. 环境内部缝（S7）

```text
worktree-audit（盘点） --> tidy（看管/固化） --> discard（受控删除）
        |                       |
        +-- 候选清单 -----------+
```

- 盘点读取单源 = `and-worktree-audit`；tidy / discard [禁止] 自行盘点。
- 候选 [必须] 带尖端 SHA / ns / tag；删除前逐条复验。
- `and-env-tidy` 不删除代码对象；`and-feature-discard` 才删除。
- **生命周期边界（A/B/C）**：tidy 只承担 udit（历史 / 孤儿只读盘点，发现当轮未收口记「admit 未收口」、[禁止] 接管）；discard 只承担 delete（经授权孤儿 / 未合并 ephemeral，[禁止] 碰 durable / released）；权威 = ../../../skills/_shared/references/lifecycle-object-contract.md。

## 5. 环境 ↔ 机器缝（S4）

- 机器声明 / 就绪读面归 `and-machine-manage` + `norms/AGENTS-deploy.md`；环境线只消费。
- 环境层 `skip` → 环境线不适用，不部署、不跑环境测试。

## 6. 边界

- 不做合并 / 归档（归交付线）。
- 不做内容审计（归知识线）。
- 不做应用制品生产（归入口）。

**最后更新**：2026-11-15
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)、[../../../skills/and-worktree-audit/SKILL.md](../../../skills/and-worktree-audit/SKILL.md)、[../../../skills/and-env-tidy/SKILL.md](../../../skills/and-env-tidy/SKILL.md)
