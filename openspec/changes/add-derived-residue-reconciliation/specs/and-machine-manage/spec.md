# Spec Delta

## MODIFIED Requirements

### Requirement: 孤儿回收口径为「无主」
孤儿回收 SHALL 以**无主**为口径：回收无对应分支 / 项目锚点的残留对象（PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。对应分支仍存在的对象归**分支生命周期回收**，SHALL NOT 被作为孤儿回收。命名空间（ns）SHALL NOT 进入机器域孤儿回收口径：机器域 SHALL NOT 提供逐个删除 ns 的机制动作，对现存 ns 的选择性删除请求 SHALL 一律拒绝并给出「ns 非机器域（归应用 runtime 域）」原因；集群 reset 与机器退役的非选择性清空不受此限。

#### Scenario: 无主残留被识别

- **WHEN** Machine 上存在无对应分支的目标机对象（PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）
- **THEN** skill SHALL 将其识别为孤儿并列入回收清单

#### Scenario: 有主对象不误收

- **WHEN** 某对象对应分支仍存在
- **THEN** skill SHALL NOT 将其作为孤儿回收

#### Scenario: ns 不在机器域孤儿回收口径内

- **WHEN** 对任意现存 ns 发起机器域选择性删除
- **THEN** 机制闭集中不存在可表达该请求的机制动作，守卫拒绝并说明 ns 归应用 runtime 域、机器域对环境层只读

#### Scenario: 非选择性清空不受限

- **WHEN** 执行集群 reset（`kubeadm reset`）或机器退役
- **THEN** 整机清空按机器生命周期档执行，不逐对象判主，项目派生对象随机器消亡
