# 测试计划：windows-nginx-frontdoor

## 总览与决策摘要

本轮为 **Windows 宿主前门**迭代：仓内改动只有 `openspec/changes/windows-nginx-frontdoor/` 与
`docs/user-guide/windows-nginx-frontdoor.md`，`skills/`、`skills/_shared/`、`cli/`、`deploy/` 零改动；
真实改动（`nginx.conf`、NSSM 服务注册、portproxy 删除）是**宿主机状态，不入库**。

需求见 `../../requirements/windows-nginx-frontdoor/README.md`，方案见
`../../proposals/windows-nginx-frontdoor/README.md`。故本轮验收面 = 宿主机实跑（已实施完成并留证），
仓内不产生分层 junit 证据义务。

覆盖映射（需求项 → 验证面）：

- R-1、R-2、R-3、R-4、R-6、R-7：**宿主机实跑**承载——portproxy 已清空、`:80` 由 nginx 持有；
  `.31.4` 前门 200 / 显式 `.56.101` Host 透传 200 / 未知 Host 404；服务 `Running` + `Automatic` + 重启语义；
  日志五件套落地且字段齐备；XFF 覆盖有对照样本（`xff=192.168.31.4` / `incoming_xff=1.2.3.4`）；
  切换按 D7 顺序执行且真实 `nginx -t` 通过。
- R-5：**宿主机实跑**承载——`stream:true` 单请求 121.8s、3865 块、最大块间隔 0.95s、收 `[DONE]`、
  前门 `access.log` 记 `rt=121.745`、全量日志 504 计数 0。
- R-8：手册 `docs/user-guide/windows-nginx-frontdoor.md` 落盘，命令逐条可用。
- 仓内：`openspec validate windows-nginx-frontdoor` 与三方案互引可检，不构成分层证据。

## 机器读表态段

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮未触及任何被测代码单元：skills/、skills/_shared/、cli/、deploy/ 零改动；仓内新增仅 change 产物与运行手册，无新代码路径可单测"
  - layer: systest
    stance: not_needed
    reason: "无仓内运行时产物可集成：deploy/ 为零工作负载入口（空镜像清单），本迭代不改任何仓内构件；新增文件为文档与 change 产物，不影响技能契约与既有测试基线"
  - layer: e2e
    stance: not_needed
    reason: "e2e 的对象（项目运行时在目标环境的部署产物）在本仓不存在（零工作负载）；真实验收面是宿主机前门实跑，已在实施阶段完成并留证，证据体例所需的 junit + Job 结果无承载对象——硬套只会得到与验收面无关的仓内演练"
```

## 通过标准（先于取证）

- **static（声明面强制，独立于表态）**：`shell-syntax` 经入口 `test --layer static` 执行，`rc = 0`，
  `code_fingerprint` 与 merge master 后的终态树一致。
- **人工验收（宿主机实跑，记入 qualify 验证报告）**：R-1 ~ R-8 判据逐条留证；SSE 一轮 >60s 无 504；
  XFF 覆盖有对照样本；回滚命令仅记录、不演练（用户指示）。
- **仓内一致性**：`openspec validate windows-nginx-frontdoor` 通过；三方案互引可检。

## 覆盖取舍

按「验证成本 × 风险」：本轮风险面在**宿主机网络入口行为**（已由真实流量强覆盖，证据为生产性质）
与**切换时序**（D7 把不可逆窗口压到最小，并有回滚命令），不在仓内代码（零改动）。
因此不为纯宿主基础设施 + 文档型迭代激活三层，真实验收证据以人工验证形态进入 qualify 验证报告；
`static` 属声明面强制，不因表态豁免而免取证。

**最后更新**：2026-11-07
**版本**：1.0
