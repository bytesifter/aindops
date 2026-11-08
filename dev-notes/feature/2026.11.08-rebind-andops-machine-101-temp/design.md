# 迭代技术方案：rebind-andops-machine-101-temp（临时改绑回 101）

- 分支：feature/rebind-andops-machine-101-temp
- 批次：2026.11.08

## 背景与约束

- 115 近期可用性不稳（`dev-notes/governance/20261108-161940.md` 会话台账：and-machine-manage 查 31.115 卡住等多条证据），缺省目标机停在 115 使交付链路不可用
- 101 为共享宿主：mynewapi / myagent 租户在住（探底实证 ingress-L3 `mynewapi-master` host 200），[禁止] 触发含 `ensure-k8s` 的 provision（reset 重建会摧毁租户 ns，机主闸门红线）
- 101 存量债务两条（`GC策略:收敛` 10.73GB > 10GB、`registry-ui` :5001 不可达）经探底裁决为机器域卫生项，不在部署 / 测试链路，不阻塞（11-08 align-machine-dashboard-catalog 同机带债全绿先例）
- 改绑唯一口为**版本化指针** `.opencode/machines/active`（现状即为真，`docs/architecture/data.md` L19）；115 侧既有对象零改动

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 改绑走版本化指针翻转（active 115 → 101，随 git 分发） | 声明面单一权威，跨 worktree / 目标机一致生效 | 否决 per-person 覆盖口（`exec-env.local.env` 类 gitignored 文件不跨 worktree 传播，声明面在不同 worktree 失效） |
| D2 | 探底先行 + 存量债务裁决不阻塞：`check --machine 101` 与 env-ready 五面诊断在翻指针前完成 | 两债务均为机器域卫生项（GC 收敛 / registry-ui），不在部署测试链路；修复归 and-machine-manage 用户指令驱动，不在本 change 内自动执行 | 备选「先修债务再改绑」否决：修复动作（provision --only）属机器域变更，超出本 change 声明面范围且会拉长过渡窗口 |
| D3 | 115 零清场：不改 115 任何对象；过渡期看管 / 观测 115 显式 `--machine 115` | 回归目标即翻回 115，清场会造成回程重建成本 | 备选「顺手清理 115 脏 worktree 残影」否决：该裁决维持 2026-11-08 治理结论（待人工处置），本 change 无权处置 |
| D4 | 全量套件经目标机入口执行：分支推送 gitee → 101 fetch + worktree add → 101 本地驱动 `deploy/deploy.sh` | 执行机薄基线规范（`./norms/AGENTS-deploy.md`），入口 verb_check 本地跑 kubectl，执行机无 kubectl 属位置伪红 | 备选「执行机本地补跑」否决：违反薄基线，[禁止] 本地兜底 |

## 关键取舍

- 接受过渡期 101 三租户并存（andops + mynewapi + myagent）——分摊约定让位于可用性，回程时恢复；代价 = 101 侧过渡期派生对象（镜像 tag / 外部入口 host）需回程 change 对账清理，已记入 R-2 回程义务
- 接受 115 侧过渡期进盲区（非缺省不进看管视野）——以「显式 --machine 115 可达」兜底，代价 = 过渡期 115 无自动巡检

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无（回程 change 的对称翻转与对象清理为流程义务，见 R-2 / tasks.md follow-up） |

**最后更新**：2026-11-08
**版本**：1.0
