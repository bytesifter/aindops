# 分发线

## 1. 定位与读者

- **本文**：分发线的**线契约**——对象、状态、owner、门、证据、缝。系统模型见 [`../system-model.md`](../system-model.md)。
- **读者**：CLI / 安装器 / 目标项目接入者。
- **不覆盖**：CLI 命令细节见 `cli/README.md`；规范归属见 [`../contracts/norm-ownership.md`](../contracts/norm-ownership.md)。

## 2. 对象与状态

```text
源仓 / CLI / 装配面 / manifest / command / installs
未装 -> 安装 -> 更新 -> 漂移 / 退役
```

## 3. Owner 与门

| 阶段 | owner | 门 | 证据 |
|---|---|---|---|
| 安装 / 更新 | `and` CLI（carrier） | dirty source / `--force-agents` / `--force-norms` | manifest / installs.json |
| 装配面 | CLI | 命名空间边界 | command + skills 副本 |
| 漂移 | `check_skill_copy_sync.py` | — | sync check |

## 4. 缝（S5 分发 ↔ 环境）

- CLI 把 core 指针 + skills 副本 + business 规范 + 声明面装配到目标项目。
- `and update` 只刷新未改的 business 规范；已改 → blocked；`--force-norms` 显式覆盖。
- 目标项目根 `AGENTS.md` 是规范组合根（core + business + 声明）。

## 5. 边界

- 不做业务判断；不做合并 / 部署 / 测试。
- 不代提交；项目改动由使用者提交。
- linked worktree 不是安装目标。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)、[../../../cli/README.md](../../../cli/README.md)
