# 迭代测试计划：reclaim-chain-closure

- 分支：feature/reclaim-chain-closure
- 批次：2026.11.24

## 覆盖取舍

- 本轮改动面 = 本地引擎脚本（`worktree_inventory.py` / `dsh_source.py` / `dsh_sessions.py` / `data_plane.py`）+ 随包标准与模板（`inventory-contract.md` / `lifecycle-object-contract.md` 一行 / `governance-report.md` / admit 与 discard 标准）+ change 工件；**不触及**入口契约（`deploy/deploy.sh`、`entry-contract.test.sh`）、集群运行期与镜像链。
- 单元层是主证据：五条需求的行为判据均可在 pytest 与盘点实跑中复核（本轮 `skills/_shared/tests` 652 例）。
- 目标机侧只做**只读或授权单元回收**：会话守恒复验、stash 双源取数、工作树面取数、基线快进、单元回收，各自落 `test-reports/`，不属分层证据面。
- 需求 → 验证面对照：R-1 会话守恒实跑；R-2 目标机 stash 双源实跑；R-3 目标机工作树面实跑；R-4 基线对齐与 `-d` 两态；R-5 授权单元回收。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "改动面 = skills/_shared 三个引擎脚本（worktree_inventory / dsh_source / dsh_sessions）与 data_plane，652 例单测为直接证据；五条需求判据均在单元面可复核"
  - layer: systest
    stance: not_needed
    reason: "systest 被测面（ns 内 Job / 共享 runner 镜像栈）无行为变更；本轮目标机侧只做只读取数与授权单元回收，不经运行期"
  - layer: e2e
    stance: not_needed
    reason: "未触及入口契约（deploy/deploy.sh、deploy/tests/entry-contract.test.sh）与演练链"
```

## 通过标准

- **unit**：`python -m pytest skills/_shared/tests -q` 全绿（本轮 652 passed）；新增用例覆盖 R-1（孤儿目录与记因）、R-2（双源与三态）、R-3（detached / 非注册 / summary）、R-5（单元与过滤面登记）各自判据。
- **systest**：若表态 `needed`，按入口 `test --layer systest --env <活跃环境>` 收证并落 `test-reports/latest/systest/`；判据 = 全绿且 `summary.json` 可读。
- **e2e**：若表态 `needed`，入口契约与演练链全绿并落 `test-reports/latest/e2e/`；本轮未改入口契约时按表态段理由豁免。
- **任一 not_needed 的层**：本文件分层表态段 [必须] 带非空理由，且理由与改动面一致（判据 `norms/AGENTS-test.md` §1.3；先例 F-149）。
