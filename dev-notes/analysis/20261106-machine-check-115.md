# 机器探底：and-machine-manage check --machine 115（rebind-andops-machine-115 任务 3.1）

- 时间：2026-11-06（本 change apply 会话就地执行）
- 执行位置：rebind worktree（feature/rebind-andops-machine-115 @ ff99a63）
- 命令：`bash .opencode/skills/and-machine-manage/scripts/checks/check.sh --machine 115 --json`
- 注入变量（norms/agents-defaults.yaml machine 段，master 权威值；分支 defaults 为旧拷贝暂缺该段，merge master 后随分支自带）：CLOCK_OFFSET_THRESHOLD=1、DNS_SERVERS="223.5.5.5 114.114.114.114"、REGISTRY_DATA_DIR=/srv/registry、LOCAL_PATH_DIR=/opt/local-path-provisioner、CONTAINERD_ENDPOINT=unix:///run/containerd/containerd.sock、STORAGE_CLASS=local-path、RUNNER_PYTHON_IMAGE=andops/runner-python:3.14、RUNNER_NODE_IMAGE=andops/runner-node:26

## 结论

1. **平台面 28/28 PASS**（唯一 SKIP 为「外部入口泛解析:advisory」——目标机侧解析未命中属基础设施结果，不影响就绪判定；配置面 `*.192.168.31.115.nip.io -> 192.168.31.115` 已就位）
2. **实核数：8 核**（x86_64 / Ubuntu 24.04.3 LTS）→ `BUILDKIT_CPU_QUOTA=400%` ≈ 4 核，与 101 同比例，照抄成立（任务 3.2 校准结论）；check 目标侧 buildkitd `quota=4核`（400000/100000）独立佐证
3. **供给差距：平台面零差距**（containerd / registry / registry-ui / k8s 单节点 Ready / ingressclass / storageclass / helm v4.3.0 / buildkitd / 监控三件套 / runner-python:3.14 + runner-node:26 全部在役）。registry catalog 唯一缺口 = `andops/runner-go`——属未合并分支 add-runner-go-image 的新增供给单元，不在本 check 判定集（defaults 尚无 runner_go 键），本 change 不补
4. **回归机定案**：addressing 清单已按 31.115 配置、平台面全量在役 → 该机上一世代即按 192.168.31.115 供给过；分支旧稿 `192.168.56.115` 为误判（勘误提交 ff99a63 已修正声明面）。`provision --machine 115` 预期幂等 SKIP 为主
5. 时钟偏移 0.000000004s（chrony 在役）；GC 收敛 919.90MB ≤ 10GB 上限

## check 原始输出（--json，未删节）

```json
{"machine":"115","action":"check","items":[{"name":"OS版本","result":"PASS","detail":"VERSION_ID=\"24.04\" ID=ubuntu "},{"name":"架构","result":"PASS","detail":"x86_64"},{"name":"基础依赖","result":"PASS","detail":"curl/tar/ss/systemctl 齐全"},{"name":"DNS","result":"PASS","detail":"mirrors.aliyun.com 可解析"},{"name":"时钟偏移","result":"PASS","detail":"0.000000004s"},{"name":"containerd","result":"PASS","detail":"运行中"},{"name":"nerdctl","result":"PASS","detail":"就绪"},{"name":"registry","result":"PASS","detail":"127.0.0.1:5000/v2/ 可达"},{"name":"registry-ui","result":"PASS","detail":"同源代理就绪（:5001/v2/_catalog 可取目录）"},{"name":"测试runner镜像","result":"PASS","detail":"本地库含 andops/runner-python:3.14 / andops/runner-node:26（tag 级）"},{"name":"k8s节点","result":"PASS","detail":"1 Ready"},{"name":"ingressclass","result":"PASS","detail":"nginx 就绪"},{"name":"storageclass","result":"PASS","detail":"local-path 就绪"},{"name":"基线镜像","result":"PASS","detail":"本地库含 whoami/busybox"},{"name":"helm","result":"PASS","detail":"v4.3.0+gbec5b06"},{"name":"buildkit","result":"PASS","detail":"运行中"},{"name":"算力限额:buildkitd","result":"PASS","detail":"unit=4s executor=/buildkit 400000 100000"},{"name":"自证:containerd指标","result":"PASS","detail":"127.0.0.1:1338/v1/metrics 可达"},{"name":"自证:registry指标","result":"PASS","detail":"127.0.0.1:5002/metrics 可达"},{"name":"自证:buildkit指标","result":"PASS","detail":"127.0.0.1:6060/metrics 可达"},{"name":"GC策略:收敛","result":"PASS","detail":"Total 919.90MB <= 上限 10GB"},{"name":"自证:执行器指标","result":"PASS","detail":"9100 暴露 andops_buildkit_executor_*（quota=4核）"},{"name":"监控:prometheus","result":"PASS","detail":"运行中"},{"name":"监控:node_exporter","result":"PASS","detail":"运行中"},{"name":"监控:grafana-server","result":"PASS","detail":"运行中"},{"name":"监控端口:9090","result":"PASS","detail":"可达"},{"name":"监控端口:9100","result":"PASS","detail":"可达"},{"name":"监控端口:3000","result":"PASS","detail":"可达"},{"name":"外部入口泛解析","result":"PASS","detail":"配置就位：*.192.168.31.115.nip.io -> 192.168.31.115"},{"name":"外部入口泛解析:advisory","result":"SKIP","detail":"解析未命中（DNS / 网络属基础设施结果，不影响就绪）"}]}
```
