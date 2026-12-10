# 项目接入指南

## 1. 定位与读者

- **本文**：面向**目标项目**的接入指南——安装、四层规范（core / flow / team / project）、声明面、项目特例、就绪、迭代。
- **读者**：项目负责人、团队开发者。
- **不覆盖**：CLI 命令细节见 `../../cli/README.md`；操作流程见 `operator.md`。

## 2. 最短路径

```bash
cd <你的项目>
aind init --repo <AINDops 源仓>
aind update --yes
```

- `aind init` 生成根 `AGENTS.md`（组合根：core / flow / team 指针 + `norms/project/` 目录指针 + 声明值）、skills 副本、声明面、manifest。
- 已有 `AGENTS.md` 时 init 严格中断；先人工处理。

## 3. 规范归属（四层）

| 层 | 位置 | 项目能改吗 |
|---|---|---|
| core（AINDops 原则与契约） | `{{AINDOPS_REPO}}/norms/core/`（项目根 `AGENTS.md` 指针） | 否（无偏离） |
| flow（AINDops 内置流程） | `{{AINDOPS_REPO}}/norms/flow/`（同一指针） | 步骤不改；取值经声明面覆盖 |
| team（团队约定） | `{{AINDOPS_REPO}}/norms/team/`（同一指针） | 团队整份改；项目只能声明特例 |
| project（项目特例） | `<项目>/norms/project/`（随项目走） | **是**（项目自定） |
| 声明值 | `openspec/config.yaml` context / `<宿主>/aindops.yaml` / `deploy/project.yaml` / `machines/` | **是** |

- 层定义、成员与偏离权以根 `AGENTS.md` §二 为唯一权威；本表只是接入视角的投影。
- 团队层与 core / flow 一样住 AINDops 仓、经指针送达；[禁止] 把规范正文复制进项目。

### 3.1 写项目特例

1. 在 `<项目>/norms/project/` 下建 `AGENTS-<主题>.md`，文件头写 `> 归属：**项目层**（项目特例）`，并写明偏离的是哪条团队约定 / 流程取值。
2. 只写偏离与自定，不复制团队正文；与团队约定冲突时以项目特例为准，但 [必须] 在此显式声明。
3. `aind update` 不写该目录；**存量项目升级**时，旧的 `norms/business/`、`norms/defaults/` 副本会由 `aind update` 一次性迁移：未改动副本删除、已改动副本移入本目录（内容不改），`--dry-run` 可预览迁移清单。

## 4. 就绪

```bash
# 在目标机 worktree 内
deploy/deploy.sh check --json
```

- 五面诊断：配置 / skill / 机器 / 项目实现 / 制品。
- 未就绪 → `aind-env-diagnose` 诊断；配置问题可修，能力问题只报告。

## 5. 进入定义环 / 实现环

| 环 | 项目入口 | 出口 | 说明 |
|---|---|---|---|
| 定义 | 需求 / 问题 / 能力升级意图；`aind-requirement-harvest` 采集；`aind-workitem-register` 登记 | 需求 / 方案被接受，或规范 / skill 固化 | 人拍板；定义环暂无独立生产者 skill |
| 实现 | feature worktree 开发 → `aind-feature-qualify` → `aind-feature-assess` → `aind-feature-admit` | master 已集成；临时对象回收 | 收口在实现环内 |
| 环境 | `aind-env-diagnose` 就绪；`aind-worktree-audit` / `aind-env-tidy` 看管 | 就绪，或已回收 | 并行环，不占价值链阶段 |
| 发布 | 发布能力（未实现）；`deploy/deploy.sh` 只覆盖开发 / 测试部署 | 已发布，或已回滚 | 未建；生产发布未实现 |
| 运营 | 监控 / 事故 / 反馈 | 反馈进入定义环 | 未建 |

项目接入后，先走环境环就绪，再进入定义环或实现环；发布 / 运营暂未建，不把测试部署当发布。

## 6. 旧装配面升级（andops → AINDops）

本版起产品更名 **AINDops**，装配面随迁；旧名保留一个版本窗口的读兼容（写一律新名）：

| 旧 | 新 | 处置 |
|---|---|---|
| `andops.yaml` | `aindops.yaml` | `aind upgrade` 迁移并移除旧件（备份保留） |
| `.andops-manifest.json` | `.aindops-manifest.json` | `aind upgrade` 迁移；新 CLI 读旧写新一版 |
| `and-*` skill / `and-*.md` 命令 | `aind-*` skill / `aind-*.md` 命令 | `aind upgrade` 重建并删除旧目录 / 旧命令 |
| `.andops-norms.json`（退役台账） | 删除 | 备份后删除，不重命名 |
| `@andops/cli`（旧名） | `@aindops/cli` | 重新安装新包；旧包标 deprecated（发布动作） |
| `ANDOPS_REPO` / `ANDOPS_HOME` | `AINDOPS_REPO` / `AINDOPS_HOME` | 新名优先；旧名回退读取并告警 |
| `~/.andops`（登记表 / 外置证据 / tmp） | `~/.aindops` | `aind upgrade --home` 守恒迁移；删除旧根（备份保留） |

**自查清单**：① 先 `npm i -g @aindops/cli` 得到 `aind`；② `aind upgrade --all --dry-run` 预览；③ `aind upgrade --all --yes` 执行；④ 确认（旧名迁移）`<宿主目录>/aindops.yaml`、`.aindops-manifest.json` 存在，旧名 `andops.yaml` / `.andops-manifest.json` / `and-*` / `and-*.md` 已删除（备份除外）；⑤ `aind list` 与 `aind --version` 正常；⑥ 业务脚本中的 `and ...` 按升级报告改 `aind ...`。

**保留面（不随更名迁移）**：命令 `aind`；协议 token `<!-- andops:pointer -->` 与 `<!-- andops:snapshot`（本 change 暂不改）；目标机机制品（`/var/lib/andops`、`andops_buildkit_*` 指标、`andops-` Job 句柄、Grafana `andops-*`）。

**最后更新**：2026-11-30
**版本**：1.3.0
**相关文件**：[operator.md](operator.md)、[../technical/norm-ownership/README.md](../technical/norm-ownership/README.md)、[../reference/loops.md](../reference/loops.md)
