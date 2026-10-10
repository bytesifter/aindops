# Tasks

## 1. configure 容错守卫（次级 · 防御性）

- [x] 1.1 `scripts/provision/configure-helm.sh`：缓存有 `helm-<ver>-linux-<arch>.tar.gz` → 从缓存安装；否则 `bl_satisfied helm` → 跳过安装、保留现版本；否则 `die` 指向 prepare。验证：101 缓存空且 helm 已装时不再 `die`（保留现版本）；有缓存时仍从缓存安装。
- [x] 1.2 `scripts/provision/configure-buildkit.sh`：同一守卫（`buildkit-<ver>-linux-<arch>.tar.gz` / `bl_satisfied buildkit`）。验证：101 缓存空且 buildkitd 已装时保留现版本 `v0.20.0`、不再 `die`。
- [x] 1.3 `scripts/provision/configure-monitor.sh`：对 `node_exporter`、`prometheus`、`grafana_<ver>_amd64.deb` 三处 `from_cache` 各加同一守卫（**防御性**；正常路径由 §2 的 prepare 保底）。验证：grafana 缺缓存且已装 → 保留现版本（实测有效）；有缓存时三者仍从缓存安装。

## 2. prepare 保底（主修：确保制品缓存）

- [x] 2.1 `scripts/provision/prepare-helm.sh`：去掉 `bl_satisfied helm` 早退，改为"`bl_cache_has <helm tarball>` 命中 → 跳过；否则下载"。验证：缓存空时下载 helm tarball 入缓存；缓存已有则跳过下载；不再因"机器已具备"跳过。
- [x] 2.2 `scripts/provision/prepare-buildkit.sh`：同一改法（`bl_cache_has <buildkit tarball>`）。验证：同上（缓存空则下载；已有则跳过）。
- [x] 2.3 `scripts/provision/prepare-monitor.sh`：`node_exporter` / `prometheus` 两处去掉 `bl_satisfied` 早退，改为"缓存命中 → 跳过；否则下载"；**`grafana` deb 例外**——体积大（实测 ~376MB）且 `configure-monitor [1/9]` 不删 grafana，保留"已装免下载"。验证：缓存空且已装时 node_exporter/prometheus 仍下载入缓存；grafana 已装则不下载；缓存已有则均跳过。

## 3. 口径一致与副本同步

- [x] 3.1 `scripts/lib/baseline.env`：注释改为"prepare 确保缓存（缓存命中才跳过，否则下载）；configure 硬依赖缓存、由 prepare 保证；configure 守卫为防御性"，保留 `bl_cache_has`（供 prepare 判据）。验证：注释与 prepare/configure 实际行为一致。
- [x] 3.2 在仓库根跑 `and update` 同步运行期副本，验证：`python skills/_shared/tests/check_skill_copy_sync.py` 报告 0 处不一致。

## 4. 集成验证

- [x] 4.1 在共享测试机 101（制品缓存基本为空、组件已装）实跑 `repair`，验证：`configure-helm` / `configure-buildkit` / `configure-monitor` 均 PASS 直至"就绪判定"PASS，不再出现"制品缓存缺少 …"的失败。
- [x] 4.2 重复执行一次 `repair`，验证：幂等收敛（prepare 命中缓存不再重下、服务保持运行、无网络抖动报错）。
- [x] 4.3 复跑 `add-machine-egress-declaration` 的 2.2 / 3.1（DNS 不可解析 → repair → 解析恢复；重复 repair 幂等），验证：其任务可勾选、闭环证据齐全。
  - 证据（2026-10-10，101）：netprep 加 `resolvectl revert` 后，指坏 DNS → `repair` "DNS 自愈生效" + `就绪判定` PASS；重复 `repair` "DNS 正常" + PASS；egress 2.2 / 3.1 已勾选。
- [x] 4.4 `openspec validate fix-and-machine-provision-cache-contract` 通过（`skip_specs: true`），验证：命令 exit 0。
