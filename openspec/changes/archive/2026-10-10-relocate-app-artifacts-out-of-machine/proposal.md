# Proposal

## Why

机器域 skill `and-machine` 当前承载了两处**应用域内容**，违反自身"机器面只装机器作用域参数"的判据（`machine-standards.md` §三 / design D14 Q2：换一个项目即变 → 项目面）：

1. **应用构建基础镜像的 seed**：`scripts/lib/baseline.env` 的 `BASE_IMAGES` 实为项目 Dockerfile 的 `FROM` 集（python/golang/alpine/bun/nginx），机器据其拉取并 seed 进本地 registry，且由 `configure-runtime.sh` 从同一清单派生 containerd 源域 mirror 映射——机器因此在供给期"知道并生产应用制品"。
2. **制品销毁（`purge`）选择性删除应用镜像**：以"命名空间首段不在机器基线清单"为判据删除 registry 镜像，会把应用的镜像 tag 一并扫射（`library/*` 搭便车留存、`oven/*` 被删），且 `orphans.sh` 明确把"有 tag 的应用镜像"甩给 `purge`——机器因此在回收期"清理应用制品"。D14 alpha 只把硬编码前缀 `myagent-` 换成了判据，**没有改变"机器删应用镜像"这个动作本身**。

两处同源：由"`and-machine` 仅本仓、非 andops 项目无法向机器声明"的约束导出，形成机器↔应用耦合。现决定把这两处应用域内容**移出机器面**，并把"生产与清理同源、跨域只传只读信息"确立为显式原则。

## What Changes

- **机器不再 seed 应用基础镜像**：删 `BASE_IMAGES`、`prepare-base-images.sh`、`configure-runtime.sh`/`prepare-runtime.sh` 的源域→本地 registry mirror 映射；`provision` 步骤表、`machine.sh`/`SKILL.md`/`machine-standards.md` 措辞同步。
- **机器不再选择性删应用镜像**：`purge` 收窄为**只清二进制缓存**（机器自证制品）；"非基线命名空间即删"判据作废；悬空镜像（无 tag）仍归 `orphans`（客观垃圾、机器自证）。[禁止] 再按命名空间启发式删应用镜像。
- **机器只读画像（可选）**：机器可产出 registry **占用画像**（非基线命名空间 × tag 数 × 占用），**命名空间中立、不带项目标签、不改任何对象**；经**线下报告**供项目参考，不建程序化通道。
- **应用侧生产（warm，可选）**：基础镜像预热归 `and-qualify` / `and-admit`，经项目声明入口驱动。
- **应用侧清理（prune）**：应用制品 / 缓存清理归 `and-tidy`，经项目声明入口驱动；治理报告新增"应用制品 / 缓存占用"分析节（人工确认后执行）。`and-tidy` **不承担预热**。
- **规范与红线**：`AGENTS-deploy.md` §二/§六/§八 去"基础镜像"、明确"应用制品生产/清理归应用侧"、补"机器↔应用跨域只传只读信息"；`AGENTS-glossary.md` 机器域定义去基础镜像；`_shared/references/safety-redlines.md` §二/§五 同步（机器供给去基础镜像、应用制品清理经入口归看管）。
- **BREAKING（语义）**："机器就绪即可离线 build"的保证由机器转为**应用自预热**保证（机器供给不再产出应用基础镜像；离线可构建由应用最后一次有网预热兜底）。
- **外仓（myagent）单列 change**：入口 `warm` / `prune` 抓手、Dockerfile `FROM` 参数化、README —— 不在本仓实施。

## Capabilities

### New Capabilities

无（本次为归属收敛 / 移除，不引入新的对外能力）。

### Modified Capabilities

- `and-machine`: 采用声明更新——供给去"基础镜像 seed"；回收口径改（制品销毁收窄为"清机器自证制品缓存"，[禁止] 选择性删应用镜像）。
- `and-tidy`: 职责范围扩——新增"应用制品 / 缓存占用分析（报告节）"与"经入口的制品清理（prune，人工确认后执行）"。
- `and-qualify`: 部署驱动扩——新增"可选预热（warm）：入口暴露预热抓手时于构建前驱动"。
- `and-admit`: 集成验证部署扩——新增"可选预热（warm）"，与 `and-qualify` 同口径。

## Impact

- **机器 skill**：`skills/and-machine/scripts/lib/baseline.env`、`scripts/provision/prepare-base-images.sh`（删）、`scripts/provision/configure-runtime.sh`、`scripts/provision/prepare-runtime.sh`、`scripts/provision/provision.sh`、`scripts/reclaim/purge.sh`、`scripts/reclaim/orphans.sh`、`scripts/machine.sh`、`references/machine-standards.md`、`SKILL.md`（+ `.opencode/skills/and-machine/**`、`.opencode/commands/and-machine.md` 同步）。
- **应用 skill**：`skills/and-qualify/`（SKILL.md + references/verify-standards.md）、`skills/and-admit/`（SKILL.md + references/integration-standards.md）、`skills/and-tidy/`（SKILL.md + references/governance-standards.md）。
- **共享**：`skills/_shared/references/safety-redlines.md`、`skills/_shared/templates/governance-report.md`。
- **机器声明面**：`.opencode/machines/101.env`（`CACHE_DIR` 去项目字面量）、`.opencode/machines/README.md`（键清单补齐）。
- **规范**：`norms/AGENTS-deploy.md`、`norms/AGENTS-glossary.md`。
- **spec**：`openspec/specs/{and-machine,and-tidy,and-qualify,and-admit}/spec.md`（归档时合入 delta）。
- **外仓依赖**：myagent（入口 warm/prune + Dockerfile 参数化）由另一 change 承接；本仓侧无跨仓硬门控（接口语义对齐）。
- **非目标**：不改机器供给的其余部分（runtime/k8s/监控/buildkit）；不引入机器→项目的程序化通道；不迁移 101 上既有 `/var/cache/myagent-prep`（随外仓 change）。
