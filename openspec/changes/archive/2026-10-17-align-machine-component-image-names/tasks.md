# Tasks

## 1. 改名规则校准（域级替换）

- [x] 1.1 审阅 `configure-k8s.sh` 三处组件清单改名规则（calico / ingress-nginx / local-path），列出当前 `sed` 与目标「域级替换」的差异（验证：产出差异清单，覆盖三处，含具体 `sed` 行）
- [x] 1.2 将三处 `sed` 改为**域级替换**（仅换源域 `docker.io/` / `quay.io/` / `registry.k8s.io/` → `<REGISTRY>/`，**保留规范路径**）（验证：`bash -n` 过；对样例改写后得到 `<REGISTRY>/calico/cni`、`<REGISTRY>/ingress-nginx/controller`、`<REGISTRY>/rancher/local-path-provisioner`）
- [x] 1.3 统一 `IMAGE_REPOSITORY` 语义为 `<REGISTRY>`（去 `library/` 等仓库前缀），核对 `configure-k8s` / `configure-monitor` / `configure-runtime` 一致（验证：grep 三脚本的 `IMAGE_REPOSITORY` 定义，语义一致、无前缀）

## 2. seed 与引用同源

- [x] 2.1 核对 `prepare-k8s` seed 的本地名（由 `lib/baseline.env` 派生）与 `configure-k8s` 的引用名一致（验证：逐组件对照表，seed 名 == 引用名）
- [x] 2.2 若有分歧，以权威（`and-machine` spec / `AGENTS-deploy §十` + `baseline.env`）为准修正（验证：对照表零分歧）

## 3. 确定性守卫（防回归）

- [x] 3.1 新增 `tests/image-name-align.test.sh`：由 `baseline.env`（+ kubeadm 语义）派生 **seed 本地名集合**，由 `configure-k8s` 改名规则 + 三清单引用派生 **清单引用名集合**，断言 **引用 ⊆ seed**（离线）（验证：对当前三清单跑绿、失败=0）
- [x] 3.2 负向用例：注入一处「吃段」改名（如产出 `cni` 而非 `calico/cni`）应使守卫**失败**（验证：负向用例失败、退出非零）

## 4. 目标机收敛（不依赖别名）

- [x] 4.1 清理 `101` 上的临时裸名别名（`cni` / `node` / `kube-controllers` / `controller` / `kube-webhook-certgen` / `local-path-provisioner`）（验证：registry `_catalog` 中这些裸名已不存在）
- [x] 4.2 重跑供给 `provision --machine 101 --yes`（验证：全能力 PASS + 就绪判定 PASS）
- [x] 4.3 集群健康断言（验证：`kubectl get pods -A` 全 Running、无 `ImagePullBackOff`/`Pending`/`ContainerCreating`；calico / kube-state-metrics / ingress-nginx / local-path 均 Running）

## 5. 同族复核与收尾

- [x] 5.1 同族复核：`configure-monitor`（KSM 名）/ `configure-runtime`（sandbox tag）无同类改名缺陷（验证：grep 三脚本镜像名派生，均域级 / 规范路径）
- [x] 5.2 同步部署副本：`and update --yes` + `diff -rq skills/and-machine .opencode/skills/and-machine`（验证：IDENTICAL）；全量 `bash -n`（验证：失败=0）
- [x] 5.3 出测试计划与报告（`dev-notes/test-plans|test-reports/align-machine-component-image-names/`）（验证：计划与报告齐备、失败=0）
