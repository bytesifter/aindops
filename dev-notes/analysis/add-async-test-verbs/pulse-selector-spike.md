# spike：事件脉搏双腿选择器（pulse-selector-spike）

> change：`add-async-test-verbs` 任务 0.1 产物；设计依据 design.md D5（实现深水区先行验证）。
> 环境：115 目标机（omen 单节点 k8s v1.37.0）；镜像 `docker.io/library/busybox:latest`（节点已缓存）；执行日 2026-11-07。

## 目的

钉死 wait 脉搏源的事件选择器精确形态：单腿「Job 名精确 field-selector」与双腿「Job 级精确 + Pod 级前缀」各自能抓到什么；在「逐 Pod field-selector」（B1）与「ns 全量 + 客户端前缀过滤」（B2）两种双腿实现间择一。

## 可复跑命令

三段脚本均可在目标机复跑（ns 名换新即可）。核心命令摘录：

```bash
# 准备：临时 ns + backoffLimit:0 测试 Job（入口真实形态）
kubectl create ns "$NS"
kubectl apply -n "$NS" -f - <<'EOF'
apiVersion: batch/v1
kind: Job
metadata: {name: spike-job-1}
spec:
  backoffLimit: 0
  template:
    spec:
      restartPolicy: Never
      containers:
      - {name: c, image: "docker.io/library/busybox:latest", command: ["sh","-c","echo ok; sleep 1"]}
EOF

# A 形态：Job 名精确 field-selector
kubectl -n "$NS" get events --field-selector involvedObject.name=spike-job-1

# B1 形态：Pod 枚举 + 逐 Pod field-selector
PODS=$(kubectl -n "$NS" get pods -o jsonpath='{.items[*].metadata.name}')
for POD in $PODS; do kubectl -n "$NS" get events --field-selector involvedObject.name="$POD"; done

# B2 形态：ns 全量 + 客户端前缀过滤（<job>- 带尾连字符）
kubectl -n "$NS" get events -o custom-columns=TS:.lastTimestamp,KIND:.involvedObject.kind,NAME:.involvedObject.name,REASON:.reason \
  | awk -v j="spike-job-1-" '$3 ~ "^"j {print}'

# 失败形态（exit 1 + backoffLimit:0）：conditions 与事件谱
kubectl -n "$NS" get job spike-job-3 -o jsonpath='{range .status.conditions[*]}{.type}={.status} reason={.reason}{"\n"}{end}'
```

清理：`kubectl delete ns "$NS"`（一次性域同生共死语义，与 design D6 一致）。

## 对照表（成功 Job，ns=spike-pulse-235913 / spike-job-1）

| 事件 | 层级 | A（Job 精确） | B1（逐 Pod） | B2（全量+前缀） |
|------|------|---------------|--------------|-----------------|
| Scheduled | Pod | ✗ | ✓ | ✓ |
| Pulling | Pod | ✗ | ✓ | ✓ |
| Pulled | Pod | ✗ | ✓ | ✓ |
| Created | Pod | ✗ | ✓ | ✓ |
| Started | Pod | ✗ | ✓ | ✓ |
| SuccessfulCreate | Job | ✓ | ✗ | ✗ |
| Completed | Job | ✓ | ✗ | ✗ |

**A 形态丢掉 5/7 事件**——Pulling/Pulled/Started 恰是大镜像慢拉取期最有价值的进行态脉搏。

## 对照表（失败 Job，backoffLimit:0 + `exit 1` / spike-job-3）

| 信号 | 层级 | 出现时机 | 内容 |
|------|------|----------|------|
| Scheduled/Pulling/Pulled/Created/Started | Pod | 0–3s（即时） | 进行态脉搏 |
| SuccessfulCreate | Job | 提交即发 | 提交确认 |
| BackoffLimitExceeded | Job | **滞后约 6s**（Pod 失败后） | 失败确认（含 message） |
| conditions `FailureTarget=True` | Job | 早于 `Failed` | reason 已锁定（k8s 1.27+ JobTrackingWithFinalizers） |
| conditions `Failed=True` | Job | 约 7s 可判 | reason=BackoffLimitExceeded，判定权威 |

失败形态 Pod 级**无 BackOff 事件**（restartPolicy: Never 不重启容器）；失败语义在 Pod 级事件里完全缺席。

## 意外发现（同等重要）

1. **判定权威再证（D2 禁令的实证）**：失败确认事件（BackoffLimitExceeded）比 conditions 晚约 6 秒；一轮对照（`kubectl create job` 默认 backoffLimit=6 的重试 Job）显示 8 秒窗口内 Job 级**只有** SuccessfulCreate、失败语义在事件里完全缺席。事件只配当脉搏，判定只能出自 conditions。
2. **`kubectl create job` 默认 `backoffLimit=6`**：与入口装配（YAML 显式 `backoffLimit: 0`）不同源——对照轮因此观察到 Job controller 重建 Pod 三次、每次全新五事件谱。入口形态恒为单 Pod。
3. **`FailureTarget` condition bonus**：失败锁定早于 `Failed` 终态（reason 已定）。job_poll 实现可将其作辅助提前失败信号（实现任务裁量，主判定仍为 Complete/Failed）。
4. **前缀过滤隔离实证**：`spike-job-2-` 的事件不混入 `spike-job-1-` 的过滤（尾连字符 + fp8 定长 hex 保证句柄互不前缀包含）。

## 结论（已钉死）

- **双腿必要**：单腿 A 形态在成功/失败两轮均丢掉全部 Pod 级脉搏（5/7）。
- **实现形态取 B2**：ns 全量拉取 + 客户端前缀过滤（`<job>-` 带尾连字符）。理由：k8s field-selector 不支持前缀通配，B1 需 N+1 次 kubectl 往返，B2 恒 2 次；ns 是分支作用域、事件量小（本次全谱 7 条），客户端 awk 过滤成本可忽略。B1 与 B2 数据已实证等价。
- **时序纪律**：Pod 级脉搏即时（0–3s）、Job 级终态事件滞后（~6s）、conditions 判定权威（~7s 可判）——wait 的「脉搏 stderr + conditions 判定」分离与 rc 词汇时序在真机上成立。
