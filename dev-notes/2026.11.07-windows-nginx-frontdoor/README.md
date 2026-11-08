# 迭代：windows-nginx-frontdoor（Windows 宿主 nginx 前门）

本迭代在 Windows 宿主建立 nginx 七层前门并服务化，取代 `netsh interface portproxy` 四层转发，使 WLAN 客户端可用 `.31.4` 域名透明访问后端。仓内改动仅 `openspec/changes/windows-nginx-frontdoor/` 与运行手册 `docs/user-guide/windows-nginx-frontdoor.md`；真实改动（`nginx.conf`、NSSM 服务注册、portproxy 删除）为宿主机状态，不入库。

## 产物索引

- 三件套：`requirements.md`（R-1~R-8 判据摘要）/ `design.md`（D1-D7 决策摘要）/ `test-plan.md`（层表态 + 通过标准）
- 测试证据：`test-reports/`（qualify-report、consistency-report、latest/checks/shell-syntax.json）
- 运行手册：`../../docs/user-guide/windows-nginx-frontdoor.md`
- 落地契约：`../../openspec/changes/windows-nginx-frontdoor/`（proposal / design / tasks）

> 布局迁移说明：本迭代原为旧布局（`dev-notes/{proposals,requirements,test-plans}/windows-nginx-frontdoor/README.md`），2026-11-08 admit 迁移至新布局（迭代目录 + 三件套，受理日命名 `2026.11.07` = proposal 首次提交日），`git mv` 保留历史，内容零改写（仅互引路径同步）。

**分支**：feature/windows-nginx-frontdoor
**批次**：2026.11.07

**最后更新**：2026-11-08
