# 测试计划 add-testing-lead-article-series

- 时间：2026-10-26 23:35:00（补记：分层测试已按本计划执行完毕、证据已入库（提交 `473246b`），文本成文在后，内容与实际执行一致）
- 应用：andops（unit 层两应用 = andops（仓库运行时 pytest）+ cli（CLI 套件 node）；systest / e2e 单位 = 项目，见 `./norms/AGENTS-test.md` §3.2）
- 分支：feature/add-testing-lead-article-series
- 档位（profile）：delivery（全层 2N+1、核对按证据强度停）
- 关联 change：`add-testing-lead-article-series`（12/12，纯文档变更：articles/ 新增 4 篇 + openspec 工作台产物；无运行时产物，但项目部署域已建立 → 环境层适用，仓库级守卫测试照跑）
- 环境：`.opencode/andops.yaml` 声明 `env: "auto"` → 环境层**适用**，三层全跑；目标机取机器声明面 `machines/active`（101：HOST=192.168.56.101，SSH root，本地 registry 192.168.56.101:5000）

## 分层映射与通过标准

| 层 × 应用 | 入口动词 | 是否验证 | 通过标准 |
|-----------|---------|---------|---------|
| 单元 × andops | `test --layer unit --env test --branch <分支>`（python Job：pytest 双目标 `skills/_shared/tests` + `skills/and-article-validate/tests`，单 junit） | 需要 | 全过零失败零错误，证据 `latest/unit/andops/` |
| 单元 × cli | 同一命令的 node Job（`npm ci` → `npm run build` → `node --test` junit reporter） | 需要 | 全过零失败零错误；`npm ci` 前置失败 → `not_executed` + reason（记账不阻断）；容器内显式声明的 skip 须有理由（invalid_skips>0 判 fail），证据 `latest/unit/cli/` |
| 系统内 × andops | `test --layer systest --env test --branch <分支>` | 需要 | shell 套件全 rc=0，证据 `latest/systest/andops/` |
| 端到端 × 项目 | `test --layer e2e --env test --branch <分支>` | 需要 | 演练全动词（build→up→check→smoke→recycle×2）过 **且** 宿主侧入口契约测试过（`AM_CONTRACT_GUARD=1` 防递归）；证据 `latest/e2e/`（无 app 段） |

## 覆盖取舍

- 2N+1 覆盖：N=2（unit 应用 andops / cli）→ 2+2+1 = 5 份证据落 `latest/`；全部经**入口动词**在目标机 101 产出（skill 内不自跑任何层、不本地兜底）。
- 本 change 为纯文档变更（4 篇测试主管系列文章），无专属运行时行为可测：验证对象为**仓库级不变量**——文章产物入库后规范守卫（check_norms / skill 契约 / 文章校验引擎测试）仍全绿、部署域链路仍自洽。文章内容质量已由任务 1.3/2.3/3.3/4.3 的 and-article-validate 校验与逐篇事实核查留痕（tasks.md），不计入入口测试计数。
- **静态/语义检查不计入测试计数**：change↔代码一致性核对（openspec-verify-change 口径）单独产出 `dev-notes/test-reports/add-testing-lead-article-series/consistency-report.md`（可复核 CRITICAL 数：0），不并入 `summary.json`。
- 顺序与偏序：unit（先于构建，失败即停）→ build → up → systest → e2e（唯一权威：`skills/_shared/references/verification-pipeline.md`）。

**最后更新**：2026-10-26 ｜ **版本**：1.0
