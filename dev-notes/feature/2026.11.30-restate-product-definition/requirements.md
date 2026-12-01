# 迭代需求：2026.11.30-restate-product-definition

- 分支：dsh-b04e8bb3-1166
- 批次：2026.11.30

## 需求清单

- R-1 产品定义重述：首屏定义句改为「AINDops 把团队的研发规范和 AI 执行能力装进项目，让产品迭代从需求跑到交付。」；五环主语钉死为 AINDops 自身；运营环对象 = AINDops 在所有安装处的使用行为（不含宿主产品线上运营）。
- R-2 产品更名：产品名 `AINDops`（展开 `AI Native DevOps`）；正文 / 机器面 / 环境变量前缀 / 声明文件 / 主目录 / npm 包名按 D4 闭集迁移。
- R-3 旧名读兼容：旧声明文件、旧环境变量、旧主目录保一个版本窗口的读兼容并告警；写一律新名；主目录迁移做守恒核对。
- R-4 历史面与保留面：历史文本不回改；协议 token 与目标机机制品保留；活跃产品面旧名残留由静态守卫守。
- R-5 迁移指引：项目接入指南与安装页给出旧装配面升级自查清单。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 产品身份与五环主语是后续所有文档 / 指标的共同前提；不定义则运营环归属持续歧义 |
| R-2 | P0 | BREAKING 载体改名，越晚迁移成本越高（下游五仓 + 本机声明面） |
| R-3 | P0 | 无读兼容会直接打断存量安装与在途目标机对象 |
| R-4 | P1 | 历史面回改会污染证据与审计面；守卫防回流 |
| R-5 | P1 | 下游升级依赖指引，缺失会造成窗口期误操作 |

## 判据摘要

- R-1：`check_docs.py` 绿；README / charter §一 首屏含定义句且不含「可判定」「闭环」；charter / system-model / loops 的运营环对象为使用行为。
- R-2：活跃产品面旧名残留守卫零命中；`cli npm test` 全绿；`check_norms` errors=0；`check_skill_contracts` 零命中；`check_core_snapshot` 绿。
- R-3：旧声明文件读兼容用例通过（`opencode.test.mjs`）；旧环境变量 / 旧主目录回退用例通过（`installs.test.mjs`）；主目录迁移文件数与字节数守恒。
- R-4：守卫对临时旧名文件报红、对历史面与兼容行不报红（`test_product_name_residue.py`）。
- R-5：`project-owner.md` §6 与 `installation.md` 迁移段存在且命令可按文执行（dry-run 口径）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent / myllm-example / mynewapi / worknotebook / myknowledge | `and update` 升级装配面（旧声明迁移、manifest 刷新） | 是（声明文件名 / 包名 / 环境变量） | 各仓自身 follow-up 迭代 |
| AINDops 发布面 | `@aindops/cli` 首发、`@andops/cli` 标 deprecated | 是 | D-03 发布域（不在本 change） |
