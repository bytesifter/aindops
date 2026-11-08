# 迭代需求：add-deploy-wait-semantics

> 本迭代为部署域等待语义立法：`norms/AGENTS-deploy.md` 新增 §3.3（等待类动作遇可判定失败必须提前非零退出、禁止以等待超时作为唯一失败出口；判定权威出自被等对象真实终态），补上「判什么有契约、何时判完没契约」的规范缺口。动机与合规反例（本仓 `deploy/deploy.sh` 的 `job_run` 烧满 3600s）见 openspec change `add-deploy-wait-semantics` 的 proposal.md（Why）。
> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `add-deploy-wait-semantics` 引用本文档。
> 最后更新：2026-11-05

## 一、需求清单

| # | 需求 | 优先级 | 判据摘要 |
|---|------|--------|----------|
| R-1 | 部署域等待语义立法（deploy.md §3.3 + glossary 术语登记） | 高 | §3.3 条文按 design.md D2 落笔（早失败义务 + 判定权威 + 非目标段，义务强度与边界不变）；deploy.md 元数据 4.1→4.2；glossary §二 新增「等待类动作」「早失败义务」两行（指针 → §3.3）。判据：模态全在 [必须]/[禁止]/[推荐] 三档、SHALL/MUST 零新增命中；节号 3.1→3.2→3.3 未顺移；glossary §3.3 命中 2 行 |
| R-2 | 下游承接债务显式登记 | 高 | 承接表（本文件 §三）两行带 BREAKING 标注：本仓 `job_run` 等待谓词跟进 + 目标项目 spec 义务正文引用化；判据正文唯一权威 `norms/AGENTS-deploy.md` §3.3，承接文件 [禁止] 复制条文（零复制可 grep 复核） |

## 二、非目标

- 本迭代不修改任何入口实现代码（`deploy/deploy.sh` 零改动，债务经 §三 登记各仓自建 change 承接）。
- 不设早失败阈值与「可判定失败」判据枚举（属实现侧自由度，§3.3 非目标段明文）。
- 不立墙钟性能指标（环境相关结果，`norms/AGENTS-deploy.md` §1.1「结果在界外」）。
- 不动 §3.1 的 test 豁免面（等待期静默为独立观察项，另议）。

## 三、下游承接项

> 规范生效即产生两行下游债务；各仓自建 change 承接，本迭代不实现（`norms/AGENTS-openspec.md` §二：tasks 只装本迭代任务）。

| # | 承接仓 | 承接内容 | BREAKING |
|---|--------|----------|----------|
| 1 | andops（本仓） | `deploy/deploy.sh` 的 `job_run` 等待谓词跟进：等待测试 Job 改为「complete ∨ failed 任一终态即返回」；现行「只等 complete、烧满 3600s」在 §3.3 生效后即违例（失败事实数秒可判而动词以超时为唯一失败出口）；契约测试断言随实现同步 | 是 |
| 2 | 目标项目仓 | `deploy-access-chain` / `deploy-orchestration` 等 spec 的早失败义务正文降级为引用 §3.3（义务正文单一权威化），仅留项目特有面（等待点清单、探针绑定）；项目入口实现按 §3.3 对齐 | 是 |

> 划账注记（2026-11-07，只追加不改写）：row 1 已由本仓 openspec change `fix-deploy-wait-predicate` 承接——`deploy/deploy.sh` `job_run` 等待谓词改轮询真实终态（`Complete` ∨ `Failed` 任一即返回；失败输出 Job 名与 reason、保留 `kubectl logs` 转储、预算默认 3600s 与 `activeDeadlineSeconds` 对齐，`norms/AGENTS-deploy.md` §3.3 早失败义务落地），契约测试断言随实现同步（`deploy/tests/entry-contract.test.sh` (7) 等待谓词契约组，离线三场景红→绿），实现提交 `f6504fd`；row 1 最终划账确认随准出 / 收口流程（and-feature-qualify → and-feature-admit）。

## 四、引用关系

- 技术方案：`dev-notes/proposals/add-deploy-wait-semantics/README.md`（决策摘要，沉淀 change design D1-D6）；测试计划：`dev-notes/test-plans/add-deploy-wait-semantics/README.md`（层表态与场景矩阵）。
- openspec change `add-deploy-wait-semantics` 的 proposal.md / design.md / tasks.md 引用本文档。
- 判据唯一权威：`norms/AGENTS-deploy.md` §3.3；三方案齐备与对齐判据：`norms/AGENTS-docs.md` §1.8。
