# 迭代需求：rebind-andops-machine-101-temp（临时改绑回 101）

- 分支：feature/rebind-andops-machine-101-temp
- 批次：2026.11.08

## 需求清单

- R-1 andops 缺省目标机过渡期落 101：`.opencode/machines/active` 指针 115 → 101，声明面（指针 ↔ `101.env` ↔ 键 schema）自洽过校验，入口 / and-machine-manage / 三件套缺省目标机随指针落 101
- R-2 临时改绑说明成文：`dev-notes/analysis/20261108-temp-rebind-machine-101.md` 四要素——① 动机（115 可用性过渡）② 回归条件（115 可用性恢复并验证后翻回）③ 盲区口径（过渡期 115 非缺省，看管 / 观测 115 显式 `--machine 115`）④ 回程义务（对称小 change：指针翻回 + 101 派生对象对账清理）
- R-3 声明面暴露核查：全仓静态检索硬编码 `active=115` / `192.168.31.115` 假设并逐条按意图裁决留痕；本分支全量测试套件在目标机（101）经标准入口执行并全绿

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 115 可用性不稳直接阻断交付节奏（治理台账 `dev-notes/governance/20261108-161940.md`），改绑是本轮主目标 |
| R-2 | P0 | 临时态无成文说明会失忆：回归条件与回程义务不成文则过渡期无限延长、派生对象无主 |
| R-3 | P1 | 质量门：改绑是声明面变更，须实证消费路径（实现面检索 + 目标机套件）无机器耦合假设残留 |

## 判据摘要

- R-1：`.opencode/machines/active` 文件内容为 `101`；and-env-ready 配置面 C1（声明面）/ C2（机器声明面）对 `101.env` PASS，`BASE_DOMAIN` 退役键不出现
- R-2：说明文件四要素齐备，与 change `openspec/changes/rebind-andops-machine-101-temp/design.md` Decisions 2 / 5 / 6 一致
- R-3：检索留痕 `dev-notes/analysis/20261108-rebind-101-hardcode-sweep.md`（实现面零命中、保留件逐条裁决）；套件五层（static / unit×2 / systest / e2e）同代码指纹全绿，机器寻址清单核对（addressing 套件）过校

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无（回程翻转与 101 派生对象清理已在 change tasks.md Workflow follow-up 登记为流程义务，非契约变更） |

**最后更新**：2026-11-08
**版本**：1.0
