# 迭代需求：rebind-andops-machine-115（andops 机器改绑 101 → 115）

## 背景

andops 此前仅声明单机（`101.env` + `active=101`），而 101 上已有 newapi 租户入住，按机器分摊约定 andops 与 myagent 应落 115（局域网真机 192.168.31.115，8 核 x86_64，Ubuntu 24.04.3 LTS——探底证实为上一世代按 31.115 供给过的回归机）。机器声明面（`./norms/AGENTS-deploy.md` §九）原生支持每仓绑定：`.opencode/machines/active` 指针 + `<名>.env`，全部消费方只读「本仓 active + 对应声明」——缺的只是本仓把 115 声明出来并翻指针。这是体系第一次真实机器改绑，同时借既有闭环（qualify 同步主干 → 指针随 admit 传播）实弹验证改绑路径。

## 需求清单（优先级 + 判据摘要）

| 编号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| R-1 | 新增 `.opencode/machines/115.env`：`HOST` / `REGISTRY` / `BUILD_HOST` = 192.168.31.115，其余键集照抄 `101.env`，过 and-env-ready C2 校验 | 高 | 与 `101.env` 逐键键集一致、除机器特定值外逐值相同；shell source 语法通过；C2 必填键 schema 通过（`BASE_DOMAIN` 键已退役不出现） |
| R-2 | `.opencode/machines/active` 101 → 115；`101.env` 保留不动 | 高 | 指针内容 = `115`；改绑为随分支版本化的入库变更，经 qualify → admit 传播；101 仍是 newapi 宿主与机器域治理对象 |
| R-3 | 旧机善后：合并前在 master worktree 经 and-env-tidy 清理 andops 于 101 的派生对象，不留无主对象 | 高 | 治理报告落盘（`dev-notes/governance/20261106-093222.md`，master `da7ebc9`），集群侧对账逐条留痕；master 指针翻转后 101 的 andops 对象不成为看管盲区 |
| R-4 | 目标机供给裁决：探底 115 供给状态与实核数，`BUILDKIT_CPU_QUOTA` 按实核数校准 | 高 | check 探底证据落盘（平台面 28/28 PASS）；实核 8 → 400% 同比例照抄成立；供给裁决已收敛到基线（重 scope，真实 provision 押后至出现实际供给缺口） |
| R-5 | 声明面暴露核查：全仓检索硬编码 `192.168.56.101` / `active=101` 假设并逐个按意图裁决；全量套件于 115 目标机全绿 | 高 | 检索清单与裁决留痕（实现面零需改、fixture 保留、单机假设 fixture 化补桩复跑至绿）；static / unit / systest / e2e 全层绿且证据同指纹 |

## 下游承接项

无——本迭代入库变更面限于本仓机器声明面（`.opencode/machines/`）与测试夹具补桩，norms / cli / deploy 零改动；改绑后 and-machine-manage 缺省目标机翻为 115 属既有语义（§九「缺省 = active」），非下游契约义务；治理 101 须显式 `--machine 101`（声明面原生行为）。myagent 侧租户接入 115 由其自身迭代承载，不在本迭代范围。
