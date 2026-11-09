# 迭代需求：relocate-app-artifacts-out-of-machine

> 本迭代把**应用制品**（构建基础镜像 / 应用镜像）的生产与清理从**机器域**（`and-machine`）移出，归**应用侧**：基础镜像 seed 从机器供给移除；`purge` 收窄为只清机器自证制品缓存（[禁止] 选择性删应用镜像）；预热归 `and-qualify` / `and-admit`、清理与占用分析归 `and-tidy`（经入口）。固化原则：**生产与清理同源；机器 ↔ 应用跨域只传只读信息**。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `relocate-app-artifacts-out-of-machine` 引用本文档。
> 最后更新：2026-10-09

## 一、外仓承接项（myagent）

> 本 change 只改 andops 侧（规范 / 共享块 / skill 行为标准 / 机器声明面）；以下属 `D:\code\myagent`（外仓）的实现范围，供其自身 change 承接。

- **入口新增可选抓手**：`myagent/deploy/deploy.sh` 暴露 `warm`（基础镜像预热，供收口 / 准入 skill 构建前驱动）与 `prune`（应用制品 / 缓存清理，供看管 skill 人工确认后驱动）；未暴露时 andops 侧按「不适用」处理。
- **镜像构建 `FROM` 参数化**：六个 Dockerfile 的 `FROM` 改为可参数化（`ARG BASE`），使预热缓存可被命中（落点 A/B 属外仓工程取舍：共享 registry 专属命名空间 vs 构建机本地 store）。
- **文档同步**：`deploy/README.md` 说明预热 / 清理与"离线可构建由应用自预热保证"。
- **归属**：`myagent` 外仓。本 change 与其无跨仓硬门控（接口语义对齐；未兑现时机器侧已解耦、不阻断）。

## 二、非目标

- 不改机器供给其余部分（runtime / registry / k8s / 监控 / buildkit / age）。
- 不引入机器 → 项目的程序化通道（机器只读观测经**线下报告 + 人**交付）。
- 不迁移 101 上既有 `/var/cache/myagent-prep`（随外仓 change）。
- 不实现机器占用画像（可选、可延后）。

## 三、引用关系

- 本文档为迭代层权威需求（`norms/AGENTS-docs.md` §1.8）。
- openspec change `relocate-app-artifacts-out-of-machine` 的 `proposal.md` / `design.md` 引用本文档。
- 部署接口权威：`norms/AGENTS-deploy.md`（§二 分工、§三 入口契约、§八 清理归属）。
- 机器域行为标准：`skills/and-machine/references/machine-standards.md`。
