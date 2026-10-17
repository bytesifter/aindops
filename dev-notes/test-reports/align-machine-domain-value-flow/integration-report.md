# 系统内测试报告 align-machine-domain-value-flow

- 时间：2026-10-17
- 应用：andops
- 分支：游离 HEAD（opencode 沙箱 worktree，未具名分支）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行（部署/真机层不适用，见下）

## 说明

- 本 change 为**脚本取值来源与传递链**的调整，无新增服务、无迁移、无对外接口；andops 本仓为框架仓，非被部署项目（无 `deploy/deploy.sh`）→ 部署与目标环境相关层按 `./norms/AGENTS-deploy.md` §七 记「未执行」。
- 真机供给验证需要 SSH 可达的测试机与 k8s 集群，本会话不具备 → 记「未执行」，不阻断闭环（同 A 的处置）。

## 代做核对：声明 → 消费的链路一致性（本变更的实质集成面）

| 核对项 | 方法 | 结果 |
|--------|------|------|
| 声明面键全部可达转发链 | `agents-defaults.yaml.machine` 46 个叶子键 vs `AM_MACHINE_ENV_KEYS`（含 13 项名称映射） | **46/46 可达，未达 0** |
| 转发链无多余机制键 | 差集 | 仅多 `PROXY`（由 `PROXY_ENABLE` 与机器声明的出网事实派生，非默认值） |
| 两条转发链共用**同一键表** | `provision.sh` 的 `AM_EXPORT` 复用 `$(am_machine_env_prefix)` | ✓（不再各自维护 11 项与 45 项两份清单） |
| 宿主侧与目标机侧同值 | `am_machine_env_prefix` 以 `${!k:-}` 取值，目标机侧 `common.sh` 同名装载 | ✓（同名键、同一次读取） |
| 缺值即失败（机制甲） | 每处 `:?` 提示含键名 + 落点文件路径 | ✓（75 处 `:?` 站点） |
| 版本/镜像字面量单点 | 全仓 grep（见 e2e 报告） | ✓ 仅存于 `agents-defaults.yaml` |
| `check.sh` 与供给脚本对 StorageClass 取同一声明 | 两侧均读 `STORAGE_CLASS` | ✓ |

## 关键风险

- 真机未测：`configure-*` / `prepare-*` 在真实机器上的取值注入（尤其 `DEPLOY_KEY_PATH` / `GRAFANA_DASHBOARDS_DIR` 这类路径必须预先存在的键）未在真机验证 → 风险由「缺失即硬失败」的提示兜住（首次真机供给会立即暴露未注入键，而非静默错值）。
- 与 `align-machine-image-reclaim-guard` 的文件交集见 e2e 报告「6.6」。
