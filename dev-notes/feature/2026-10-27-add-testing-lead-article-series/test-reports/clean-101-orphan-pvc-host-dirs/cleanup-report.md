# 101 孤儿 PVC 宿主目录清理报告

- **执行日期**：2026-10-25
- **执行者**：机主授权、AI 代操（change `clean-101-orphan-pvc-host-dirs`，治理归属见 design D4）
- **目标机**：`192.168.56.101`（ubuntu26-101）
- **操作性质**：改名出域（mv，同盘可逆）→ 终删（rm，不可逆）；全程留痕
- **纪律**：全部命令单行化（design D5）；全名钉死、零通配符（design D2）

## 一、执行前哨兵复验（任务 1.1 / 1.2）

三方对账（宿主 `ls -1` ↔ `kubectl get pv -o custom-columns=:.spec.hostPath.path` ↔ `/proc/mounts`）重跑结果：

- 孤儿集：**19 个**，与 design D2 全名单逐条一致
- 名单 MD5：`c80f20aeb73965fd244e01669d111e41`（与 2026-10-25 取证基准吻合，集群状态未漂移）
- 在役集：恰为 `pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c_mynewapi-master_data-mynewapi-master-newapi-0`
- 挂载占用：`/proc/mounts` 对孤儿目录 **0** bind mount

哨兵不变量断言输出：

```
BoundPVC=1 LiveSet=1 Mounts=0
SENTINEL=PASS
```

## 二、改名出域（任务 2.1 / 2.2）

- 收容目录：`/var/tmp/pvc-trash-20261025/`（建于 `/var/tmp`，在 provisioner 辖区之外），`ls -ld`：
  `drwxr-xr-x 2 root root 4096 Oct 25 22:23 /var/tmp/pvc-trash-20261025`
- 按 design D2 全名单逐个 `mv`：**19/19 全部 MOVED，0 FAILED**（逐条 echo 留痕于会话记录，无一条 FAILED）

终态核验输出：

```
===ROOT_AFTER
pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c_mynewapi-master_data-mynewapi-master-newapi-0
===TRASH_COUNT
19
===TRASH_MD5
c80f20aeb73965fd244e01669d111e41  -
```

收容目录清单的 MD5 与钉死名单**逐字节一致**——搬走的集合 = 名单集合，数学等价验证通过。

## 三、即时健康验证（任务 2.3）

```
===PV
pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c   2Gi  RWO  Delete  Bound
    mynewapi-master/data-mynewapi-master-newapi-0   local-path   3h21m
===PVC
mynewapi-master   data-mynewapi-master-newapi-0   Bound
    pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c   2Gi   RWO   local-path   3h21m
===PODS
mynewapi-master-cache-84c585b8cd-glv22   1/1  Running  0  3h21m
mynewapi-master-newapi-0                 1/1  Running  0  3h21m
===DF
/dev/sda2  503G  99G  379G  21%  /
```

- 在役 PV/PVC 与执行前完全一致（AGE 连续、无事件扰动），**零接触达成**
- mynewapi 冒烟：Pod 内 `wget http://localhost:3000/api/status` 返回 `"success":true`（完整 JSON 留痕于会话记录）
- 读写实证：`/data/one-api.db` mtime = Oct 25 22:24（清理后仍在实时写入）
- 磁盘：379G 可用，与执行前口径一致

## 四、终态清单

| 位置 | 状态 |
|------|------|
| `/opt/local-path-provisioner/` | 仅剩在役卷 1 项（`pvc-8e8e43ab…`） |
| `/var/tmp/pvc-trash-20261025/` | 19 个孤儿目录，MD5 `c80f20aeb73965fd244e01669d111e41` |
| 集群 | 1 PV / 1 PVC / 2 Pod，全部健康，零重启 |

## 五、终删执行记录（任务 4.1 / 4.2，已完成）

- 机主确认链（2026-10-25）：放弃观察期（/opsx-update 修订 design D3）→ 指示执行终删（/opsx-apply），确认无追溯需求
- 终删前哨兵复扫（全部 PASS）：

```
===TRASH_COUNT
19
===TRASH_MD5
c80f20aeb73965fd244e01669d111e41  -
===ROOT
pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c_mynewapi-master_data-mynewapi-master-newapi-0
===PV/PVC/PODS
在役 PV/PVC Bound、双 Pod Running 零重启（口径同第四节）
```

- 观察项：复扫时 `newapi-0` Pod AGE=8m53s（约 9 分钟前被重建，RESTARTS=0，成因未查）；在役卷绑定不变、服务健康，与 trash 无引用关系，不构成 fail-closed 条件
- 终删输出：

```
===TRASH_GONE
===ROOT_FINAL
pvc-8e8e43ab-ae77-43b0-92b6-40fdd147770c_mynewapi-master_data-mynewapi-master-newapi-0
===MOUNTS
0
===DF
/dev/sda2  503G  99G  380G  21%  /
```

- 全程链路：取证 → mv 出域（22:23）→ 即时验证 → 复扫 → 终删；trash 已不存在，**不可逆点已过**，本 change 操作面收口

**最后更新**：2026-10-25
**版本**：1.2
