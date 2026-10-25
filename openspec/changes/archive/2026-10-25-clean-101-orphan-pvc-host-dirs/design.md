# Design

## Context

动机见 proposal.md - Why。2026-10-25 已完成三方取证（全只读）：

- 集群权威：当前集群仅 1 个 PV（`pvc-8e8e43ab…`，Bound → `mynewapi-master/data-mynewapi-master-newapi-0`，`spec.hostPath.path` 指向在役目录，持续写入）。
- 宿主：`/opt/local-path-provisioner/` 共 20 个目录 = 19 孤儿 + 1 在役；孤儿名单 MD5 `c80f20aeb73965fd244e01669d111e41`（见 D2 全名单）。
- 内核：`/proc/mounts` 无任何这些目录的 bind mount（无进程占用）。
- 取证过程中踩实两类陷阱（见 D1），它们直接塑造了本设计。

## Goals / Non-Goals

**Goals:**

- 在役卷**零接触**：判定、执行、验证三层都不可能碰到 `pvc-8e8e43ab…`。
- 删除过程**可逆**：终删之前任何一步都可无损回退。
- 全程**留痕**：每次 mv / 验证 / rm 的输出落 `dev-notes/test-reports/clean-101-orphan-pvc-host-dirs/`。
- 执行命令**单行化**：杜绝跨 PowerShell→ssh 的多行脚本传输。

**Non-Goals:**

- 不做备份（机主决策，见 D6）。
- 不实现 observe 面孤儿对账能力（后续 change 种子）。
- 不清理 `/opt/local-path-provisioner/` 之外的任何内容，不改动 provisioner / skill / 规范。
- 不重放价值鉴定：mynewapi 14:55 快照与 myagent postgres 的留弃已随「不备份」决策一并了结。

## Decisions

**D1. 判定 = 三方对账 + 哨兵不变量（fail-closed）**

孤儿判定以**集群 PV 对象为权威**：宿主目录名 ∉ {`kubectl get pv` 各 PV 卷源路径的 basename} ⇒ 孤儿。配套哨兵：

```
存在 Bound PVC  ==>  在役集非空
kubectl 失败 / PV 数=0 而宿主目录非空  ==>  对账本身有病  ==>  当日不删
```

执行前必须重跑对账并核对在役集恰为 `pvc-8e8e43ab…`、孤儿集 MD5 与 D2 一致；任一不符即停。
已踩实的两个陷阱（护栏依据）：① 这台集群的 local-path PV 卷源是 **`spec.hostPath.path`** 而非 rancher 标准的 `spec.local.path`——[禁止] 假设 schema，先看 `kubectl get pv -o yaml` 实物；**卷源键取错会把在役卷算进孤儿**（已实证）。② 多行命令经 PowerShell→ssh 会被**静默污染**（见 D5）。

**D2. 名单全名钉死，[禁止] 通配符**

2026-10-25 取证的 19 个孤儿（MD5 `c80f20aeb73965fd244e01669d111e41`）：

```
pvc-1596fd0c-3836-483a-9e72-d29de1bd2301_myagent-feat-b_data-myagent-postgres-0
pvc-255f11aa-5800-4af9-ba6f-c2f7400376de_myagent-feature-merge-frontends-and-add-portal_myagent-platform-workspace
pvc-2c118ba5-f9d5-40c2-89de-a9a729aad092_myagent-feature-merge-frontends-and-add-portal_myagent-redis-data
pvc-2c59f00b-f374-4cee-b026-9dae4530e878_myagent-master_myagent-redis-data
pvc-3d528205-6873-4a9a-bc9a-38c7c5f01100_myagent-feat-a_myagent-redis-data
pvc-47840ea3-daeb-4361-83a6-341c83a04c5f_k8s_myagent-redis-data
pvc-52329653-9334-4975-bf7c-3a7e63614664_k8s_myagent-platform-workspace
pvc-58684cc3-5a2c-40fa-8523-2f1b32b0aa06_k8s_data-myagent-postgres-0
pvc-60cdf356-ae6f-44aa-b2e0-25bad07053f3_mynewapi-master_data-mynewapi-master-newapi-0
pvc-6d341940-31c2-4cea-9266-719f42c6020b_myagent-feat-b_myagent-redis-data
pvc-8b9a4b59-a49f-4de7-8934-adba9b99e9df_myagent-feature-merge-frontends-and-add-portal_data-myagent-postgres-0
pvc-9283fd40-efb5-47b0-8cab-9fa0abb3f437_myagent-feat-b_myagent-platform-workspace
pvc-96fc6bf9-a6d8-4dbb-a49a-a4713d2fde66_myagent-feat-a_myagent-platform-workspace
pvc-9b592494-213c-40c0-8b69-ca83db437a58_myagent-master_data-myagent-postgres-0
pvc-b4de7ea2-f64d-445a-95cd-bacb1f16657b_mynewapi-master_data-mynewapi-master-newapi-0
pvc-b667d726-d618-432b-8bbd-a185a3ea76e3_myagent-feat-a_data-myagent-postgres-0
pvc-d073f5c4-3caf-4208-ab51-da2c632a98a0_mynewapi-master_data-mynewapi-master-newapi-0
pvc-f295521c-29e7-41df-ba5a-24c96ddd7f68_mynewapi-master_data-mynewapi-master-newapi-0
pvc-fa7cd080-1d3d-4f36-83cd-8424e1cf2bf1_myagent-master_myagent-platform-workspace
```

在役卷（任何阶段不得出现在操作对象中）：`pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c_mynewapi-master_data-mynewapi-master-newapi-0`。
全名钉死 vs 通配：删除间隙若新建 PVC，通配会扫中新目录；钉死名单使该竞态结构性不存在。

**D3. 两段式：改名出域 → 机主确认 → 终删**

用 `mv /opt/local-path-provisioner/<名> /var/tmp/pvc-trash-20261025/<名>` 代替直接 `rm`：同盘瞬时、完全可逆；移出 provisioner 根 = 退出其管辖（provisioner 仅按 PVC 事件在根下建删，不扫描根内容）。trash 落 `/var/tmp` 独立目录，[禁止] 建在 `/opt/local-path-provisioner/` 内。
观察期：原设计建议 ≥7 天；**机主 2026-10-25 决策放弃**。依据：mv 后即时验证已全绿（tasks 1.x/2.x 全过），孤儿目录无引用、不存在随时间恶化的故障面（系统增量 ≈0）；价值鉴定已随「不备份」决策了结；观察期唯一实质保护是机主后悔窗口，该风险已由机主定价接受。终删前仍保留两道闸——**哨兵复扫**（trash 仍恰 19 项且 MD5 吻合、在役卷健康）与**机主明确确认**；机主确认即不可逆点。终删 `rm -rf /var/tmp/pvc-trash-20261025` 一次性完成。
备选「重建 PV 对象触发 provisioner 自清」被否：需向 etcd 回填对象并依赖 provisioner 内部清理时序，复杂度与风险远超一条 `mv`。

**D4. 治理归属 = 机主手工执行，不经 skill、不触发闸门**

`LOCAL_PATH_DIR/pvc-*` 在机器域归属判定中是**应用域**（relocate-app-artifacts-out-of-machine 划定），and-machine-manage `act fs:rm` 会 G1 拒绝——这是设计而非障碍：机器 skill [禁止] 触碰租户应用数据。因此本 change 的执行者是**机主本人**（ssh 手工），机主闸门（G7）不适用——闸门防的是 AI 的手，机主动自己的手时以本设计的两段式（D3）把同一条「不可逆交人」价值观手工再演一遍。留痕纪律照旧（G6 精神）：每步输出落 dev-notes。

**D5. 命令单行纪律**

所有在 101 上执行的对账 / mv / 验证命令 [必须] 单行化（`;` 分隔），[禁止] 跨 PowerShell→ssh 传多行脚本——多行传输曾被**静默污染**（`grep -c` 照常报数、`comm` 照常出清单、零报错，字节级 `cat -A` 对比才定位）；单行重跑立即恢复正常。对账结果 [推荐] 附 `md5sum` 字节指纹，与 D2 名单比对。

**D6. 不备份的补偿结构**

机主决策跳过跨机备份。补偿链：全量数据在 mv 后仍完整躺在同机 `/var/tmp/pvc-trash-20261025/`，直到终删才真正销毁——「不备份」实际放弃的只是**跨机副本与超长回溯窗口**，机器内的可逆层完整保留。即时健康验证（tasks 2.3）已全绿；终删前哨兵复扫 + 机主确认（D3）是把「删完才发现要紧」窗口压到最后缓冲。

## Risks / Trade-offs

- [误删在役卷] → 三层防护：哨兵不变量（D1）+ 全名钉死与 MD5 比对（D2）+ mv 而非 rm（D3，误 mv 亦秒级可逆）。
- [终删前 trash 被误清 / 磁盘清理波及] → 终删紧随机主确认执行，暴露窗口缩至最短；trash 位于 `/var/tmp` 独立目录；[禁止] 把 trash 建在 `/opt/local-path-provisioner/` 内。
- [终删后才发现数据要紧] → 已接受（机主两次决策：不备份 + 2026-10-25 放弃观察期）；终删前哨兵复扫 + 机主确认（D3）是仅存的缓冲；终删即不可逆。
- [对账脚本自身说谎] → 单行命令（D5）+ 哨兵不变量（D1）双重防；两轮误判先例已记入 D1 护栏依据。
- [集群状态在取证与执行之间漂移（新 PVC / 新孤儿）] → 钉死名单只删 19 个旧目录，漂移产生的新目录不在名单内，结构性安全；新孤儿归后续对账能力处理。

## Migration Plan

无代码迁移、无回滚需求（mv 阶段天然可逆）。收口条件 = 终删完成 + 留痕齐备；此后 change 归档。若机主确认前发现需保留某目录：`mv` 回原位即可，change 相应改判（终止并记录原因）。

## Open Questions

（无——观察期已经机主 2026-10-25 决策放弃（D3）；其余取舍均已在机主「不备份」决策下收敛。）
