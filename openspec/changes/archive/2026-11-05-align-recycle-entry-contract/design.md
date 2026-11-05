# Design：align-recycle-entry-contract

## Context

上游 change `add-reclaim-reference-and-evidence` 已落定判据权威 `norms/AGENTS-deploy.md` §3.2（recycle 四步 / prune 三条 / 快照全停 / 跨机 registry 为已命名缺口），其 `requirements/README.md` §三承接表把本仓修复范围钉在：`verb_recycle`（快照 + digest 判据 + 四态 + 退出码）与 `entry-contract.test.sh` 断言同步。本仓入口动词集无 `prune`，空镜像清单场景 prune 不适用，范围天然小于 myagent/mynewapi 两行。

实测三个关键事实：①`verb_recycle`（deploy.sh:546-561）`|| true` 吞错、无快照、无四态；②无集群环境下旧实现「永远成功」——delete 失败被吞、get 确认 ns 不存在即按幂等「已不存在」rc=0，现有测试 :64-67 的「幂等重入 rc=0」实际未验证任何回收行为；③新规范下快照采集失败必须全停非零——若测试仍跑在无集群环境，新实现会把旧测试反过来打红。测试策略必须先解决环境确定性。

## Goals / Non-Goals

**Goals:**

- `verb_recycle` 机制骨架按 §3.2 四步完整在位（快照采集 → digest 判据 → 四态报告 → 退出码聚合），作为三仓同型入口的范本
- 契约测试离线可跑、场景可控（故障注入覆盖四态与全停），幂等重入语义保持
- 入口契约文档（deploy/README.md）与实现同步

**Non-Goals:**

- 不改其他动词（build / up / check / test / smoke）；不改动词集与参数面
- 不做 `prune`（本仓无该动词；若未来加，判据直接引用 §3.2 prune 三条，另议）
- 不动 myagent / mynewapi 两仓（各仓自建 change，本仓实现即其范本）
- 不规定 registry API 细节超出本仓所需（§3.2 明文「查询方式不在约束内」）；不做跨机共享 registry 场景（已命名缺口）

## Decisions

### D1 本仓场景的判据形态：机制骨架完整、registry 交互自然最小

零工作负载 + 空镜像清单 → 运行态引用 = 空集、候选 digest = 空集。实现以**骨架完整**为准：快照采集函数、排除目标 ns、digest 集合求交、四态聚合、退出码——全部在位并有测试覆盖；registry 深查询（catalog / manifest 解析）因候选恒空而不需要真实调用路径，留接口桩。myagent/mynewapi 改造时同骨架填真实 registry 查询。

- 备选「本仓简化为只删 ns」：不采纳——那等于永久保留规范-实现窗口，范本价值归零。

### D2 快照采集：kubectl 只读遍历全部拉取声明类型

一条 `kubectl get` 批量采集集群全命名空间的镜像引用（Deployment / StatefulSet / DaemonSet / ReplicaSet / Job / CronJob / Pod），排除被回收 ns 自身，输出 `镜像引用集合`。§3.2 :129 明文禁止以对象类型裁剪——类型清单闭集写死在采集命令里。空集 = 合法快照；命令非零或输出不可解析 = 采集失败 → 全停（一个对象都不删）+ 非零退出 + 失败原因入报告。

### D3 四态报告与退出码聚合

逐项报 `已回收` / `已不存在`（幂等重入命中）/ `仍被引用`（合法成功态，附引用方）/ `删除失败`；聚合规则：存在删除失败 → rc=1；快照采集失败全停 → rc=2（与删除失败区分，方便诊断；规范只要求非零）；其余（含「仍被引用」与空候选）→ rc=0。报告沿入口既有 `--json` 约定提供机器读面（AM_JSON 分支与 check 动词同构）。

### D4 测试策略：假 kubectl 桩 + 场景矩阵，离线确定性

测试不依赖真集群：`entry-contract.test.sh` 内建假 kubectl 桩（临时目录 PATH 前置注入），按场景矩阵预制桩行为——

| 场景 | 桩行为 | 期望 |
|---|---|---|
| 幂等重入 | delete 幂等、快照空集 | rc=0，报告含「已不存在」 |
| 正常回收 | ns 存在、候选空 | rc=0，报告含「已回收」 |
| 仍被引用 | 快照含候选 digest | rc=0，报告含「仍被引用」+ 引用方 |
| 删除失败 | delete 非零且对象仍在 | rc=1（旧断言此处反向，须改） |
| 快照全停 | get 采集非零 | rc=2，零删除 |

桩数据从真实 kubectl 输出样例固化，防桩与真实形态漂移。现有 :32 的 `|| true` 前置调用清除。无集群环境全矩阵可跑（桩离线）。

### D5 三方案文档：requirements 薄引用上游，不复制判据

per-change 三样按 institute-iteration-doc-triad 契约落地：requirements 引用上游 `add-reclaim-reference-and-evidence/README.md` §三承接行 + §3.2 判据（指针，不复制正文）；proposals 写本仓技术方案（即本 design 的迭代层沉淀）；test-plans 写 D4 场景矩阵的测试计划。顺序：文档先行提交，再改实现，再跑四层取证（faf43de 教训：计划绑树）。

## Risks / Trade-offs

- [假 kubectl 桩与真实调用形态漂移] → 桩数据从真实输出样例固化；准出部署验证层在测试环境对真集群跑一次真实 recycle 补外部效度
- [rc=2 的引入超出规范「非零」最低要求] → 属实现自由度（规范不规定具体码）；报告文本与 --json 均带原因，消费方按非零处理即可
- [范本骨架对下游两仓的适配成本] → 下游有真实负载，骨架中 registry 查询接口桩需填真——承接表已明示两仓 change 自建，本仓 change 的 design 可被其引用
- [空候选场景下 digest 判据路径测试覆盖弱（恒走空集）] → 「仍被引用」场景用桩构造候选非空命中快照的路径，判据逻辑仍有直接用例

## Migration Plan

1. 三方案文档先行（D5），随首个实现提交同树
2. `verb_recycle` 重写 + 测试桩与矩阵同步落地（同一提交批，防中间态断言反向卡住）
3. deploy/README.md 承诺行同步
4. 回退：单 change 单分支，按提交批次回退；接口无变更，回退无下游影响

## Open Questions

（无——范围、场景矩阵、退出码聚合、测试策略均已随上游承接表与 D1-D5 定稿。）
