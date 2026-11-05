# 迭代需求：add-deploy-wait-semantics

> 本文件是**迭代层需求文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `add-deploy-wait-semantics` 引用本文档。
> 本迭代是**规范上游迭代**：`norms/AGENTS-deploy.md` §3.3（等待语义 / 早失败义务）立法。判据正文唯一权威为 `norms/AGENTS-deploy.md` §3.3，本文件 [禁止] 复制其条文（指针引用，§六.7 主题单一权威）。
> 上游确认（`norms/AGENTS-project.md` §6.3）：愿景与架构层不涉及等待 / 超时语义，无需同步；技术方案层不存在（纯规范细化，显式标注）。
> 最后更新：2026-11-05

## 一、下游承接对应

> 规范生效即产生两行下游债务；各仓自建 change 承接，本迭代不实现（`norms/AGENTS-openspec.md` §二：tasks 只装本迭代任务）。

| # | 承接仓 | 承接内容 | BREAKING |
|---|--------|----------|----------|
| 1 | andops（本仓） | `deploy/deploy.sh` 的 `job_run` 等待谓词跟进：等待测试 Job 改为「complete ∨ failed 任一终态即返回」；现行「只等 complete、烧满 3600s」在 §3.3 生效后即违例（失败事实数秒可判而动词以超时为唯一失败出口）；契约测试断言随实现同步 | 是 |
| 2 | 目标项目仓 | `deploy-access-chain` / `deploy-orchestration` 等 spec 的早失败义务正文降级为引用 §3.3（义务正文单一权威化），仅留项目特有面（等待点清单、探针绑定）；项目入口实现按 §3.3 对齐 | 是 |

## 二、非目标

- 本迭代不修改任何入口实现代码（`deploy/deploy.sh` 零改动，债务经上表登记）。
- 不设早失败阈值与判据枚举（属实现侧自由度，§3.3 非目标段明文）。
- 不动 §3.1 的 test 豁免面（等待期静默为独立观察项，另议）。

## 三、引用关系

- 判据唯一权威：`norms/AGENTS-deploy.md` §3.3（等待类动作定义 / 早失败义务 / 判定权威 / 非目标）。
- 上游 change：`openspec/changes/add-deploy-wait-semantics/`（proposal / design / tasks）。
- 术语索引：`norms/AGENTS-glossary.md` §二「等待类动作」「早失败义务」。
