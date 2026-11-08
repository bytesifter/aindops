# 系统内层测试报告 —— add-machine-env-skill

> 对象：`and-machine` 的**供给 / 修复段**在真机 `101` 上的分段执行（skill 内部各段集成）。
> 环境：101 = Ubuntu 26.04 / amd64 / 8C15G；`CACHE_DIR=/var/cache/myagent-prep`（复用既有）；本地 registry `192.168.56.101:5000`。

## 用例与结果

| 段 | 用例（命令） | 结果 |
|----|-------------|------|
| prepare:runtime | `machine.sh provision` 首段 | **PASS** |
| prepare:k8s | 同上 | **PASS** |
| prepare:helm | | **PASS** |
| prepare:buildkit | | **PASS** |
| prepare:monitor | | **PASS** |
| prepare:base-images | | **PASS** |
| configure:runtime | | **PASS** |
| configure:k8s | | **PASS** |
| configure:k8s-verify | | **PASS** |
| configure:helm | | **PASS** |
| configure:buildkit | | **PASS** |
| configure:monitor | | **PASS** |
| 就绪判定（只读 `check.sh`） | | **PASS（17/17）** |
| 修复（`machine.sh repair`） | 含「自启保证 kubelet enable」 | **PASS** |
| 孤儿回收（`reclaim --tier orphans`） | | **PASS**（清零） |

**合计：步骤 16，通过 16，失败：0。**

## 首验暴露并修复的缺陷（6 处，均为真机暴露）

| # | 现象 | 根因 | 修复 |
|---|------|------|------|
| 1 | `am_ssh_pipe` 目标脚本不执行 | 前缀与 `bash -s` 间缺语句分隔符（`export X=Y bash -s` 把 `bash/-s` 当变量名） | 前缀后加 `; ` |
| 2 | 回收恒报 PASS | 未捕获目标动作 rc | 各回收段捕获 rc，失败记 `FAIL`；`check.sh` 空结果视为未达标 |
| 3 | 制品销毁口径错配 | 文件系统半边用"首段"、`nerdctl rmi` 半边用完整路径 | 统一为**命名空间首段**（design D14） |
| 4 | prepare 段在劣网/已供给机上必然失败 | "下载失败即停"契约 | 改 **prepare=备料（best-effort，已具备即免下载）**、configure=硬要求（design D15） |
| 5 | registry 载体拉起"失败" | 单次 `curl` 撞启动窗口 + 错误被 `>/dev/null 2>&1` 吞 | inspect 免 pull + 显式报错 + 等待循环 |
| 6 | `configure-buildkit` 缺制品 | 缓存落盘名变体（`linux.amd64` vs `linux-amd64`） | 缓存名对齐 + `from_cache` 变体 glob 兜底 |

## 覆盖率 / 本轮范围

- **本轮已执行**：供给全 12 段 + 修复 + 孤儿回收 + 只读就绪判定。
- **本轮未触发**（按需；记此不阻塞）：`reclaim --tier` 的 `reset-cluster` / `decommission` / `purge` / `cleanup-legacy` 四档（本 change 首验只要求供给/修复 + 孤儿；其余档位未在本轮触发）。
- **本轮未覆盖**：`cleanup-legacy` 的 `--dry-run` 形态（该档位整档未触发）。

## 关键风险

1. **[中] 供给是"init 型幂等"但代价高**：重跑会 `mt_stop_runtime` + `kubeadm reset` 重建集群（约 3-5 分钟），已按参考实现的语义接受。
2. **[中] configure-monitor 依赖 apt**（`musl`/`libfontconfig1`）；离线环境下失败会中止监控段（本次 aliyun 源可达）。
3. **[低] containerd 沙箱镜像未改指本地库**：kubeadm 提示 `sandbox_image` 仍为 `registry.k8s.io/pause:3.8`（本机已有故可运行）；建议后续把 `sandbox_image` 指向 `library/pause`。

**最后更新**：2026-10-08 ｜ **版本**：1.0
