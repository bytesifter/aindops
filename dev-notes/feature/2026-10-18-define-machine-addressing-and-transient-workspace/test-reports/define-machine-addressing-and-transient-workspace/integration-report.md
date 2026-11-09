# 系统内测试报告 define-machine-addressing-and-transient-workspace

- 时间：2026-10-18
- 应用：andops
- 分支：`feature/define-machine-addressing-and-transient-workspace`（游离态固化后）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行（环境层不适用，见下）

## 说明

- **环境层适用性**：`.opencode/andops.yaml` 声明 `env: "skip"` → 按 `references/verify-standards.md` §五 记「**不适用（已声明 skip）**」：不部署、不跑系统内测试（unit 已在本地跑，见 `unit-report.md`）。
- 本仓为规范 / skill 仓，**无 `deploy/deploy.sh` 标准入口**，无运行时产物 → 无系统内测试对象。

## 代做核对：机器侧供给的本地可判面（非环境层测试）

| 核对项 | 方法 | 结果 |
|--------|------|------|
| 能力单元入 DAG 且偏序合法 | `bash skills/and-machine-manage/tests/provision-dag.test.sh`（含 `ensure-addressing`，10 能力） | pass |
| 缺基域名即失败且不回落 | `bash skills/and-machine-manage/tests/addressing.test.sh`（27 例） | pass |
| 供给幂等（内容一致即跳过） | 同上：配置生成确定 + `addressing_in_sync` + `conf-dir` 含行只补一次 | pass |
| 就绪读面可判「泛解析可用 / 基域名缺失」 | `check.sh:112-118` 读面项 + 同上就绪判定三态 | pass |
| 归属编码含一次性域 | `bash skills/and-machine-manage/tests/floor.test.sh`（14 例） | pass |

## 关键风险

- **真机未执行**：`configure-addressing.sh` 的 dnsmasq 安装 / 监听绑定 / `systemd-resolved` 本域路由**未在目标机上实测**；若目标 systemd 版本的全局 `Domains=` 路由不生效，回退路径为 per-link（`resolvectl domain <dev> ~<基域名>`）——回退前 [必须] 让 `check` 的「外部入口泛解析」项变红，[禁止] 静默跳过（已登记为承接项，见 `unit-report.md`）。
- **执行机非目标机**：本会话不具备目标机运行（`env: skip` 且无入口），真机执行需在具备目标机的环境中人工触发 `and-machine-manage` 供给。
