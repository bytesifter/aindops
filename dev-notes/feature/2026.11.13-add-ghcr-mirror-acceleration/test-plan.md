# 迭代测试计划：add-ghcr-mirror-acceleration

- 分支：feature/add-ghcr-mirror-acceleration
- 批次：2026.11.13

## 覆盖取舍

- R-1 为本迭代验收核心：其「供给生效 + 端到端拉取」已在观测轮以实拉方式完成并留证（change tasks 3.2 / 3.3：proxy.conf 落盘 + daemon Environment 加载 + 目标镜像 1.8s 拉取 + registry `tags/list` 返回 v1.5.3），本轮测试面收敛为**可复验的静态资产**——守卫测试（R-2）与机器域既有 shell 守卫套件回归（5.1 核验）。
- R-3 为文档证据型需求：判据为文件存在性（115.env 注释段、design D3/D7），不设执行层。
- 取舍依据：本迭代改动面 = 声明面值修正（已实拉验证）+ 新守卫测试（纯静态断言）；零集群对象、零入口（deploy/ 零工作负载）改动，系统内与端到端层无新增被测单位。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: not_needed
    reason: "零集群与零入口改动面；供给生效与代理端到端已在观测轮实拉完成并留证（tasks 3.2/3.3），无需新增系统内执行单元"
  - layer: e2e
    stance: not_needed
    reason: "零入口（deploy/ 零工作负载镜像清单）与集群改动面；代理链路端到端已由 3.3 目标镜像实拉留证"
```

## 通过标准

- unit：`skills/and-machine-manage/tests/proxy-no-proxy-invariant.test.sh` 全绿（对当前实现断言全 PASS）；机器域既有 shell 守卫套件回归零新增失败；`python skills/_shared/tests/check_skill_contracts.py` 退出码 0（5.1 集成核验承载）
- systest：不适用（未激活）
- e2e：不适用（未激活）
