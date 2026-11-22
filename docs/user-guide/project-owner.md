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
- 未就绪 → `and-env-diagnose` 诊断；配置问题可修，能力问题只报告。

## 5. 进入定义环 / 实现环

| 环 | 项目入口 | 出口 | 说明 |
|---|---|---|---|
| 定义 | 需求 / 问题 / 能力升级意图；`and-requirement-harvest` 采集；`and-workitem-register` 登记 | 需求 / 方案被接受，或规范 / skill 固化 | 人拍板；定义环暂无独立生产者 skill |
| 实现 | feature worktree 开发 → `and-feature-qualify` → `and-feature-assess` → `and-feature-admit` | master 已集成；临时对象回收 | 收口在实现环内 |
| 环境 | `and-env-diagnose` 就绪；`and-worktree-audit` / `and-env-tidy` 看管 | 就绪，或已回收 | 并行环，不占价值链阶段 |
| 发布 | 发布能力（未实现）；`deploy/deploy.sh` 只覆盖开发 / 测试部署 | 已发布，或已回滚 | 未建；生产发布未实现 |
| 运营 | 监控 / 事故 / 反馈 | 反馈进入定义环 | 未建 |

项目接入后，先走环境环就绪，再进入定义环或实现环；发布 / 运营暂未建，不把测试部署当发布。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[operator.md](operator.md)、[../technical/norm-ownership/README.md](../technical/norm-ownership/README.md)、[../reference/loops.md](../reference/loops.md)
