# 机器探底 + 配置面诊断（rebind-andops-machine-101-temp 任务 1.1 / 1.2 / 1.3）

- 时间：2026-11-08（本 change apply 会话就地执行）
- 执行位置：rebind worktree（feature/rebind-andops-machine-101-temp @ 27e1124）
- 命令：`bash .opencode/skills/and-machine-manage/scripts/checks/check.sh --machine 101 --json`
- 注入变量（norms/agents-defaults.yaml machine 段）：CLOCK_OFFSET_THRESHOLD=1、DNS_SERVERS="223.5.5.5 114.114.114.114"、REGISTRY_DATA_DIR=/srv/registry、LOCAL_PATH_DIR=/opt/local-path-provisioner、CONTAINERD_ENDPOINT=unix:///run/containerd/containerd.sock、STORAGE_CLASS=local-path、RUNNER_PYTHON_IMAGE=andops/runner-python:3.14、RUNNER_NODE_IMAGE=andops/runner-node:26、RUNNER_GO_IMAGE=andops/runner-go:1.27、HOST_BASELINE_OS_FAMILY=ubuntu、HOST_BASELINE_OS_MIN=26.04、HOST_BASELINE_KERNEL_MIN=7.0.0、HOST_BASELINE_APPARMOR_MIN=5.0（MONITOR / REGISTRY_UI / REGISTRY_UI_PORT 由 `101.env` 注入）

## 结论

1. **平台面 33 PASS / 2 FAIL / 1 SKIP**（SKIP 为「外部入口泛解析:advisory」，基础设施结果不影响就绪判定）
2. **11-08 记账的三条存量债务现状**：`算力限额:buildkitd` 已过（400% = 4 核，quota 判定 PASS）；`自证:执行器指标` 已过（9100 暴露 executor 指标）；`GC策略:收敛` **仍未收敛**（Total 10.73GB > 上限 10GB）——三条债务两条已自愈，一条维持
3. **新增观察一项**：`registry-ui` :5001 不可达（`101.env` 声明 `REGISTRY_UI=on`，供给面缺口；人面向面，不在部署 / 测试链路上）
4. **宿主基线全绿**：ubuntu 26.04（下限 26.04）/ 内核 7.0.0-42-generic / AppArmor 5.0.2 / 版本监测 3070s ≤ 7200s
5. **租户在役佐证**：ingress-L3 实测 `mynewapi-master.192.168.56.101.nip.io` 返回 200——101 上 mynewapi 租户存活，三租户并存前提属实
6. **runner 镜像栈齐全**：runner-python:3.14 / runner-node:26 / runner-go:1.27（tag 级）——含 11-08 尚缺的 runner-go

## 对本 change 的含义（任务 1.3 裁决输入）

- 两处 FAIL 均为**机器域卫生项**，不在部署 / 测试链路：GC 收敛超标不阻塞 Job 执行（buildkitd 在役、配额 PASS；11-08 qualify 即在带此债的 101 上全绿）；registry-ui 是人面向面缺口，测试 Job 走 `127.0.0.1:5000` 直连 registry。
- 处置归 and-machine-manage（用户指令驱动；GC 收敛可 `provision --machine 101 --only <gc 能力>`、registry-ui 可 `--only ensure-registry-ui`，均不含 ensure-k8s，不触机主闸门红线）——按设计 Decision 3 / 4，**不在本 change 内自动执行**，记账待用户裁决。

## and-env-ready 配置面诊断（任务 1.2，只读五面，未做任何修复）

- 命令：`bash .opencode/skills/and-env-ready/scripts/checks/check.sh --json`（本 worktree 就地执行）
- 结果：overall=not-ready；**配置面 C0-C5 全 PASS（无红项）**，skill 面 S0 PASS（manifest 与副本一致），制品面 A0 PASS
- C1 声明面：active=115 env=auto（翻转前自洽）；C2 机器声明面 `115.env` 就绪（建议补 DNS_SERVERS / REGISTRY_DATA_DIR——可选键 advisory，非红项）；C3 执行环境面：本 worktree 未声明 POSIX_SHELL，回退 `bash`（本机回退解析到 WSL 存根，实际经 master worktree 声明的 Git Bash 路径执行——per-person 文件不跨 worktree 传播的既知事实）
- **M0 FAIL / M1 SKIP 判读**：两红项均为入口按当前指针（115）探测所致——`kubectl 不可用（目标机集群未就绪）`、`and-machine-manage check 未产出可转述结果`，即 **115 不可用性的直接侧写**（本 change 动机本身），非 101 侧或配置面问题；指针翻转后入口改读 101，预期转绿
- 机器读面原始输出（--json，未删节）：

```json
{"project":"rebind-andops-machine-101-temp","repo":"/c/Users/nixgn/.local/share/opencode/worktree/338194/rebind-andops-machine-101-temp","source_mode":true,"env":"auto","overall":"not-ready","surfaces":[{"id":"C0","face":"配置","name":"指针面","status":"PASS","detail":"源仓库：AGENTS.md 路由表存在"},{"id":"C1","face":"配置","name":"声明面","status":"PASS","detail":"active=115 env=auto"},{"id":"C2","face":"配置","name":"机器声明面","status":"PASS","detail":"machines/115.env 就绪（建议补: DNS_SERVERS REGISTRY_DATA_DIR）"},{"id":"C3","face":"配置","name":"执行环境面","status":"PASS","detail":"未声明（回退 bash）"},{"id":"C4","face":"配置","name":"项目环境配置","status":"PASS","detail":"envs 就绪（1 个环境；缺 example.env 模板）"},{"id":"C5","face":"配置","name":"项目级声明","status":"PASS","detail":"deploy/project.yaml namespace=andops"},{"id":"S0","face":"skill","name":"工具面/漂移","status":"PASS","detail":"manifest 与本地副本一致（版本一致 0.1.0）"},{"id":"I0","face":"项目实现","name":"入口形态","status":"PASS","detail":"入口形态齐（入口存在 · 标准动词 build/up/check/smoke/recycle 具备 · check --json 形态可调用）"},{"id":"M0","face":"机器","name":"环境就绪","status":"FAIL","detail":"入口 check 非零：环境未就绪（含应用 / 镜像）；env=test rc=1 overall=fail :: kubectl 不可用（目标机集群未就绪） —— 整备经入口（check / warm）；机器底座就绪归 and-machine-manage（本 skill 不自愈、不自推镜像）"},{"id":"M1","face":"机器","name":"机器底座","status":"SKIP","detail":"and-machine-manage check 未产出可转述结果（rc=1）—— 只读转述不可得，交人"},{"id":"A0","face":"制品","name":"镜像清单","status":"PASS","detail":"镜像命名合规（0 个引用，无浮动 tag）；清单齐备受入口 check --json 判定"}]}
```

## 探底裁决（任务 1.3）

**判定：两条存量 FAIL 不阻塞 qualify 部署，design Open Question「101 存量债务是否阻塞」关闭（不阻塞）。**

- `GC策略:收敛`（10.73GB > 10GB）：buildkitd 在役、算力配额 PASS，GC 上限是卫生策略而非链路闸门；**同机同债的 11-08 qualify 已实证不阻塞**（四份证据义务全绿，`dev-notes/2026.11.08-align-machine-dashboard-catalog/test-reports/qualify-report.md`「仅由存量债务造成，按 §七 记账继续」）。
- `registry-ui`（:5001 不可达）：人面向浏览器表面，不在部署 / 测试链路（测试 Job 直连 `127.0.0.1:5000`）；属 `REGISTRY_UI=on` 声明下的供给面缺口。
- 处置：两项目均为**机器域卫生项**，归 and-machine-manage 用户指令驱动修复（GC 收敛与 registry-ui 均可 `provision --machine 101 --only <能力>` 定点补，**不含 `ensure-k8s`，不触机主闸门红线**）；按 design Decision 3 / 4 **不在本 change 内自动执行**，记账待用户裁决。
- 翻转前置条件满足：宿主基线全绿、平台面（containerd / registry / k8s / ingress 三级 / buildkitd / 监控 / runner 镜像栈含 runner-go）全量在役、`101.env` 声明经全量 check 实证可用、租户在役（ingress-L3 `mynewapi-master` host 200）。

## 翻转后复验（任务 2.1 验证面）

- 指针翻转后重跑 and-env-ready：C1 `active=101` PASS、C2 `machines/101.env` 就绪 PASS（可选键 advisory 同前）；`BASE_DOMAIN` 退役键未出现（C2 过校验）
- **M0 仍 FAIL 的判读——执行位置伪红**：入口 `verb_check` 在**本机**跑 `kubectl get ns`（判据 `deploy/deploy.sh:452`），入口语义为**目标机本地执行**（`./norms/AGENTS-deploy.md`）；执行机（Windows）无 kubectl，故本地跑入口 / env-ready 的 M0 必报「kubectl 不可用」，与目标机实况无关。**实证**：ssh 101 `kubectl get ns` RC=0（default / kube-system / ingress-nginx / monitoring / `mynewapi-master` 等 ns 全 Active）。qualify 在目标机 worktree 本地执行入口时该伪红自然消解；本 change 后续以目标机侧执行为准

## check 原始输出（--json，未删节）

```json
{"machine":"101","action":"check","items":[{"name":"OS发行版","result":"PASS","detail":"实测 ubuntu（期望 ubuntu）"},{"name":"OS版本","result":"PASS","detail":"实测 26.04（下限 26.04）"},{"name":"内核基线","result":"PASS","detail":"实测 7.0.0-42-generic（下限 7.0.0）"},{"name":"AppArmor","result":"PASS","detail":"实测 5.0.2（下限 5.0）"},{"name":"系统版本监测","result":"PASS","detail":"距今 3070s（≤ 7200s）"},{"name":"架构","result":"PASS","detail":"x86_64"},{"name":"基础依赖","result":"PASS","detail":"curl/tar/ss/systemctl 齐全"},{"name":"DNS","result":"PASS","detail":"mirrors.aliyun.com 可解析"},{"name":"时钟偏移","result":"PASS","detail":"0.001836300s"},{"name":"containerd","result":"PASS","detail":"运行中"},{"name":"nerdctl","result":"PASS","detail":"就绪"},{"name":"registry","result":"PASS","detail":"127.0.0.1:5000/v2/ 可达"},{"name":"registry-ui","result":"FAIL","detail":"不可达（:5001）"},{"name":"测试runner镜像","result":"PASS","detail":"本地库含 andops/runner-python:3.14 / andops/runner-node:26 / andops/runner-go:1.27（tag 级）"},{"name":"k8s节点","result":"PASS","detail":"1 Ready"},{"name":"ingressclass","result":"PASS","detail":"nginx 就绪"},{"name":"storageclass","result":"PASS","detail":"local-path 就绪"},{"name":"ingress-L2","result":"PASS","detail":"pods 1/1、rollout 1/1/1、实际生效约束=unconfined"},{"name":"ingress-L3","result":"PASS","detail":"mynewapi-master.192.168.56.101.nip.io 返回 200；日志无 Error reloading NGINX"},{"name":"基线镜像","result":"PASS","detail":"本地库含 whoami/busybox"},{"name":"helm","result":"PASS","detail":"v4.3.0+gbec5b06"},{"name":"buildkit","result":"PASS","detail":"运行中"},{"name":"算力限额:buildkitd","result":"PASS","detail":"unit=4s executor=/buildkit 400000 100000"},{"name":"自证:containerd指标","result":"PASS","detail":"127.0.0.1:1338/v1/metrics 可达"},{"name":"自证:registry指标","result":"PASS","detail":"127.0.0.1:5002/metrics 可达"},{"name":"自证:buildkit指标","result":"PASS","detail":"127.0.0.1:6060/metrics 可达"},{"name":"GC策略:收敛","result":"FAIL","detail":"Total 10.73GB > 上限 10GB（GC 未收敛）"},{"name":"自证:执行器指标","result":"PASS","detail":"9100 暴露 andops_buildkit_executor_*（quota=4核）"},{"name":"监控:prometheus","result":"PASS","detail":"运行中"},{"name":"监控:node_exporter","result":"PASS","detail":"运行中"},{"name":"监控:grafana-server","result":"PASS","detail":"运行中"},{"name":"监控端口:9090","result":"PASS","detail":"可达"},{"name":"监控端口:9100","result":"PASS","detail":"可达"},{"name":"监控端口:3000","result":"PASS","detail":"可达"},{"name":"外部入口泛解析","result":"PASS","detail":"配置就位：*.192.168.56.101.nip.io -> 192.168.56.101"},{"name":"外部入口泛解析:advisory","result":"SKIP","detail":"解析未命中（DNS / 网络属基础设施结果，不影响就绪）"}]}
```
