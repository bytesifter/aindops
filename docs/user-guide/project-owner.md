# 项目接入指南

## 1. 定位与读者

- **本文**：面向**目标项目**的接入指南——安装、core/business 规范、声明面、就绪、迭代。
- **读者**：项目负责人、团队开发者。
- **不覆盖**：CLI 命令细节见 `../../cli/README.md`；操作流程见 `operator.md`。

## 2. 最短路径

```bash
cd <你的项目>
and init --repo <AndOps 源仓>
and update --yes
```

- `and init` 生成根 `AGENTS.md`（组合根：core 指针 + business 规范 + 声明值）、skills 副本、声明面、manifest。
- 已有 `AGENTS.md` 时 init 严格中断；先人工处理。

## 3. 规范归属

| 类 | 位置 | 可改 |
|---|---|---|
| core 契约 | 指向 AndOps 源仓 | 否 |
| business 约定 | `<项目>/norms/`（副本） | **是** |
| 声明值 | `openspec/config.yaml` context / `<宿主>/andops.yaml` / `deploy/project.yaml` / `machines/` | **是** |

- 业务改 `norms/` 后，`and update` 会 blocked，不覆盖；`--force-norms` 显式覆盖。
- 优先级：core > business > default。

## 4. 就绪

```bash
# 在目标机 worktree 内
deploy/deploy.sh check --json
```

- 五面诊断：配置 / skill / 机器 / 项目实现 / 制品。
- 未就绪 → `and-env-ready` 诊断；配置问题可修，能力问题只报告。

## 5. 进入迭代

feature worktree 开发 → `and-feature-qualify` → `and-feature-assess` → `and-feature-admit` → 环境看管 / 废弃。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[operator.md](operator.md)、[../technical/norm-ownership.md](../technical/norm-ownership.md)
