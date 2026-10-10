# 端到端层测试报告 —— add-machine-egress-declaration

> 环境层适用性：`.opencode/andops.yaml` 声明 `env: "skip"` → 端到端层**未执行**（按需层）。
> 分支：`feature/add-machine-egress-declaration`（含耦合 change `fix-and-machine-provision-cache-contract`）｜ 2026-10-10。

## 结果

端到端层（目标环境的完整闭环）**未执行**（`env: skip`，按需）。

**失败：0**（未执行，非失败）。

## 附记（真机旁证，不计入本项目环境层）

改动完成后在共享测试机 101（Ubuntu 26.04 / amd64）上：

- `repair` **全量跑通**：`configure-helm` / `configure-buildkit` / `configure-monitor` 全 PASS，`就绪判定` PASS，`check` 全项 PASS；重复执行**幂等**（prepare 命中缓存不重下）。
- **egress DNS 自愈闭环**：运行时指坏 DNS → `repair` 报 "DNS 自愈生效" → 解析恢复；重复 `repair` "DNS 正常"（不重复注入）。
- 上述证据落在对应 change 的 tasks：`add-machine-egress-declaration` 2.2 / 3.1；`fix-and-machine-provision-cache-contract` 4.1 / 4.2 / 4.3。

**最后更新**：2026-10-10 ｜ **版本**：1.0
