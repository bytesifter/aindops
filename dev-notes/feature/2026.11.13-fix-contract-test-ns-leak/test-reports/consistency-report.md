# change↔代码一致性核对报告：fix-contract-test-ns-leak

- 时间：2026-11-13 11:42:00
- 入参 change 列表：fix-contract-test-ns-leak（前置门禁口径：命名 ∪ diff ∪ 未提交，本步重取）
- 核对方式：openspec 工件（proposal/design/tasks）逐声明对照代码证据（只读）
- 退出判定：无带 `<file>:<lines>` 证据的 CRITICAL → 继续闭环（verify-standards §三）

## 核对明细

| # | 工件声明 | 代码证据 | 判定 |
|---|----------|----------|------|
| 1 | tasks 1.1：AGENTS-test.md 新增现场恢复条款 | `norms/AGENTS-test.md` §4.5 实存，义务本地完整 + 机制指针（§三/§3.2/§八） | 自洽 |
| 2 | tasks 1.2：元数据更新 | 尾部「最后更新 2026-11-13 / 版本 2.13」实存 | 自洽 |
| 3 | tasks 2.1：`(6d-a)` 补 recycle | `deploy/tests/entry-contract.test.sh:870` 实存（`recycle --env test --branch "${D6D_BRANCH}" >/dev/null 2>&1 \|\| true`） | 自洽 |
| 4 | tasks 2.2：`(6d-b)` 同款补 | `deploy/tests/entry-contract.test.sh:881` 实存（D6M_BRANCH） | 自洽 |
| 5 | proposal Impact：「不改动 deploy.sh 入口动词语义」 | 本轮 diff（master..HEAD）= norms/AGENTS-test.md + deploy/tests/entry-contract.test.sh + dev-notes/** + openspec/**，无 deploy.sh 改动 | 自洽 |
| 6 | design D3：(6) e2e 漏出实测核查 | 真机两轮套件（含 e2e 反向全量调用）后 contract ns 无新增、存量无裸 `andops-contract-<epoch>` → 结论「未漏」，无需改 (6) | 自洽（核查结论已回填报告） |
| 7 | tasks 3.x/4.x：验证与收口 | 3.x 本轮执行完毕（见 qualify-report）；4.1 由本轮 qualify 承载；4.2 admit 待合并后 | 未完成项 = 完整性 incomplete 的人判事实（非不一致） |

## 判定汇总

- 自洽：7/7 声明面均有代码证据支撑；无空头设计（无声明了未实现的行为）、无越界（实现未超出 proposal Impact 边界）。
- CRITICAL（带证据）：0 → 核对通过，继续闭环。
