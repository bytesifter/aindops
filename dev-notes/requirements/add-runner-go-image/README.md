# 迭代需求：add-runner-go-image

> 迭代（feature）`add-runner-go-image` 的需求总览。本迭代在一条分支上携带四个 change：
> `add-capability-unit-selection`、`add-runner-go-image`、`align-runner-image-ownership`、`unify-base-image-naming`。
> 落地层契约见 `openspec/changes/<change>/`（引用层）；本文件是迭代层权威。

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 | 关联 change |
|------|------|--------|----------|-------------|
| R-1 | `and-machine-manage` 支持**能力单元选择**：供给 / 修复可按 `--only <单元>` 窄路径执行，选择集按 `pre` 前置闭包展开，risk 档门禁生效 | P0 | 窄选择集执行的单元集合 = 指名单元 ∪ 其 pre 闭包；risk=env 单元未经确认不执行（`capabilities.tsv` 声明驱动） | `add-capability-unit-selection` |
| R-2 | 供给共享测试 runner 镜像新增 **go 栈**：`RUNNER_GO_BASE` / `RUNNER_GO_IMAGE` 可配置，三栈镜像在本地 registry 可拉取，「测试runner镜像」就绪判定覆盖三栈 | P0 | defaults machine 段三栈六键齐备；`check.sh` 就绪判定逐 tag 判定三栈；`prepare-runner-images.sh` 三段 `build_runner`（go 段走 GOPROXY 不装 golang） | `add-runner-go-image` |
| R-3 | runner 镜像在**规范层有归属**：定性为平台服务层的平台件（机器域供给）、不属应用制品清理口径，入口对机器域平台件的依赖在 §二.2 登记为只读消费 | P1 | `norms/AGENTS-deploy.md` §十 机器半枚举含 runner；§八 有平台件口径 + §4.14 指针；glossary 三词条 | `align-runner-image-ownership` |
| R-4 | norms 内「应用构建基座」概念**唯一写法**为「基础镜像」，旧写法 `base 镜像` 入旧名台账防回潮 | P1 | `check_skill_contracts.py` 旧名扫描 0 命中；`check_norms.py` errors=0 | `unify-base-image-naming` |

## 非目标

- 不改 `carrier` 声明面语义（栈维度缺口留 Open Question）。
- 不改入口 `deploy/deploy.sh` 的两栈枚举（注入 / 就绪门槛 / 回填 / `job_image_for`）——入口对齐归另一案。
- 不做制品「二分改三分」结构变更。

## 下游承接项

无。本迭代的产物（机器域 skill 能力、规范条文、默认值键）均随本仓分发或为本仓内部口径，不产生下游项目的契约修改义务；`agents-defaults.yaml` 新键为**可迭代默认值**（`norms/agents-defaults.yaml`），消费方缺省继承、无需改造。
