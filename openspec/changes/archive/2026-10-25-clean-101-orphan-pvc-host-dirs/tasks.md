# Tasks

## 1. 执行前哨兵复验（防状态漂移）

- [x] 1.1 单行三方对账重跑（宿主 `ls -1` ↔ `kubectl get pv -o custom-columns=:.spec.hostPath.path` ↔ `/proc/mounts`）并附 `md5sum`：孤儿集应为 19 个且 MD5=`c80f20aeb73965fd244e01669d111e41`（design D2），在役集应恰为 `pvc-8e8e43ab…`；任一不符即停（验证：对账输出与 design D2 名单一致，指纹吻合）
- [x] 1.2 哨兵不变量断言：存在 Bound PVC ⇒ 在役集非空；`/proc/mounts` 对 19 个目录零 bind mount 占用；kubectl 不可达或 PV 数=0 而宿主非空 ⇒ 当日不删（验证：两项断言输出 PASS，留痕）

## 2. 改名出域（可逆层）

- [x] 2.1 建立收容目录 `/var/tmp/pvc-trash-20261025/`（[禁止] 建在 `/opt/local-path-provisioner/` 内；验证：`ls -ld` 输出留痕）
- [x] 2.2 按 design D2 全名单**逐个** `mv` 19 个目录至收容目录（单行命令；[禁止] 通配符；验证：`ls -1 /opt/local-path-provisioner/` 仅剩在役目录，收容目录恰 19 项）
- [x] 2.3 即时健康验证：`kubectl get pv` / `kubectl get pvc -A` 与执行前一致（在役 PV 无感）、mynewapi 服务冒烟（健康读写正常）、`df -h /` 无异常（验证：三组输出留痕且与执行前口径一致）

## 3. 留痕落盘

- [x] 3.1 清理报告落 `dev-notes/test-reports/clean-101-orphan-pvc-host-dirs/cleanup-report.md`：日期、哨兵输出、mv 逐条记录、验证输出、终态清单（验证：文件存在且含 MD5 指纹与「根目录仅存在役卷」终态）

## 4. 终删（机主 2026-10-25 已放弃观察期）

- [x] 4.1 终删前哨兵复扫 + 机主确认：trash 仍恰 19 项且 MD5=`c80f20aeb73965fd244e01669d111e41`、在役卷 PV/PVC 与 mynewapi 冒烟健康；机主确认无追溯需求（验证：复扫输出与机主确认记入 cleanup-report.md；若需保留某目录则 `mv` 回原位并改判终止本 change）
- [x] 4.2 终删 `rm -rf /var/tmp/pvc-trash-20261025` 并留终态：`/opt/local-path-provisioner/` 仅存在役目录、trash 不存在、`df -h /` 正常（验证：终态输出追加 cleanup-report.md，此后不可逆）

## Workflow follow-up

- 终删完成后按收口流程归档本 change（and-feature-qualify / and-feature-admit 由用户发起；归档前核对 cleanup-report.md 留痕齐备）。
- 后续种子（不在本 change）：observe 面孤儿 PVC 宿主目录只读对账（判定进 tidy 报告，[禁止] 自动删除）。
