# unit 层证据：and-machine-manage shell 守卫套件（2026-11-13）

- 命令：`for f in skills/and-machine-manage/tests/*.test.sh; do bash "$f"; done`（POSIX_SHELL = Git Bash，执行机 Windows 宿主）
- 结果：**28 套件，27 PASS，0 断言失败，1 环境跳过**；新增守卫 `proxy-no-proxy-invariant.test.sh` 8/8 全绿
- 环境跳过：`dashboard-catalog.test.sh` FAIL(1) 于前置「jq 可用（上游改写前置）」——执行机（Windows Git Bash）无 jq，属执行机工具链缺失（`./norms/AGENTS-test.md` §1.4：基础设施缺失显式跳过并写理由）；与本迭代改动面（`.dsh/machines/115.env` 键值 + 新守卫测试）零相关，非代码回归
- 断言零失败；`registry-ui-surface.test.sh` 本次 PASS（2026-11-11 治理报告中的历史预存失败已愈）

## 明细

PASS: addressing apparmor-unification capability-selection check-host-baseline check-ingress-probe cpu-quota-default dashboard-idle-semantics floor host-baseline-gate host-baseline-manifest host-watch image-name-align ingress-config-declared invariants machine-env-prefix observe-consistency observe-readonly owner-coverage owner-gate prepare-configure-contract provision-dag **proxy-no-proxy-invariant** registry-ui-surface runner-images storage-class version-compare version-defaults
SKIPPED(env): dashboard-catalog（jq 前置缺失）
