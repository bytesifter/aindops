# Proposal：部署域等待语义立法（add-deploy-wait-semantics）

## Why

部署域入口契约（`norms/AGENTS-deploy.md` §三）只定义了「判什么」（`check` / `test` 的退出码 ↔ 判定一致性），没有定义「何时判完」：通篇没有「等待类动作遇可判定失败必须提前退出」的义务，也没有禁令拦住「以等待超时作为唯一失败出口」。结果型判据哲学（§十「机制留在实现侧」）只落在了镜像与 registry 主题上，等待语义整块空白。

现行活例（合规反例，行为逐条满足现行规范）：本仓 `deploy/deploy.sh` 的 `job_run` 用 `kubectl wait --for=condition=complete --timeout=3600s` 等测试 Job——`backoffLimit: 0` 下失败 Job 的 Failed 条件数秒内可判，但 Complete 条件永不为真，wait 烧满 3600s 才非零退出，再叠加 120s 的 failed 等待；且单位循环失败不中断（L603 仅 `rc=1` 记账），unit 层双 Job 双双失败最坏约 2 小时。系统按规范给了 1 小时——缺口在规范，不在实现。

动机直接挂钩部署执行速度：失败路径的墙钟是 qualify 循环（部署 + 分层测试）的一部分，早失败是失败路径唯一的规范级杠杆；成功路径的提速杠杆（并行、缓存、探针参数）全部属机制层，本 change 不触碰。

## What Changes

- `norms/AGENTS-deploy.md` 新增 **§3.3 等待语义（早失败义务）**（追加于 §3.1 执行读面、§3.2 回收判据之后，不顺移任何既有节号，既有引用零破坏）：
  - **早失败义务**：等待类动作（入口内一切以「等待对象到达终态」为语义的执行段，机制与清单不约束）出现可判定的失败时，[必须] 提前终止并使所在动词非零退出，[禁止] 以等待超时作为唯一失败出口；提前失败时 [必须] 指明失败对象与首要原因。
  - **判定权威**：等待的判定 [必须] 出自被等对象的真实终态；事件、日志等线索 [禁止] 单独构成就绪或失败的最终判定；线索缺失、延迟或不可读 [禁止] 改变判定结果与超时兜底。
  - **非目标条款**（§3.1/§3.2 文风惯例）：不要求事件驱动 / watch 等特定观测机制；不设数值时长阈值；「可判定失败」的具体判据（如载体状态码枚举）属实现，不在约束内（§二）。
- 元数据随升：`AGENTS-deploy.md` 结尾「最后更新」2026-11-05、「版本」4.1 → 4.2。
- 下游承接项登记：新建 `dev-notes/requirements/add-deploy-wait-semantics/README.md`，两行承接表（本仓入口实现跟进 / 目标项目 spec 对齐），判据只指针不复述（`AGENTS-docs.md` §三「契约 / 破坏性变更影响下游项目」行的落地）。

**不在本 change 范围**：本仓 `deploy/deploy.sh` 的等待谓词修复（规范落地后的实现跟进 change）；目标项目 spec 对齐（各项目仓自建 change）；墙钟性能指标（环境相关结果，按 §1.1「结果在界外」不进规范，提速验收数字归各实现 change）；「可判定失败」判据枚举（实现侧）；`deploy/README.md` 改动（入口行为未变，随实现跟进 change 一并同步）；§3.1 的 test 豁免面调整（等待期静默是另一个主题，不并入）。

## Capabilities

> 本 change 属**规范内容变更**，按工作台规范（`AGENTS-openspec.md` §一）[必须] 走 `skip_specs`：不建 spec delta，`.openspec.yaml` 已登记 `skip_specs: true`。

- `deploy-wait-semantics`（规划索引，不建 delta）：部署入口等待类动作的结果义务——何时必须早失败、什么不能当判定、机制不约束；规则正文唯一权威落 `norms/AGENTS-deploy.md` §3.3。

## Impact

- **编辑目标**：`norms/AGENTS-deploy.md`（追加 §3.3 + 元数据 4.2）、`norms/AGENTS-glossary.md`（§二 名词索引新增「等待类动作」「早失败义务」两行，指针 → §3.3）、`dev-notes/requirements/add-deploy-wait-semantics/README.md`（新建）。
- **校验面**：`skills/_shared/tests/check_norms.py` 全量（新节模态 / 元数据 / 引用合规）、`check_skill_contracts.py`（只增节不改号，既有 `§3.1` / `§3.2` 引用零破坏）、`openspec validate`。
- **上游确认**（`AGENTS-project.md` §6.3）：愿景 `docs/roadmap.md` 与架构 `docs/architecture/deployment.md` 均不涉及等待 / 超时语义（架构只覆盖供给三线概览），不受影响、无需同步任务；技术方案层不存在——纯规范细化，显式标注（与 `add-prose-style-norm` 先例一致）。
- **下游**：① 本仓 `deploy/deploy.sh`：规范生效后现行 Job 等待（只等 complete、烧满 3600s）即成违例，实现跟进 change 承接（等待谓词改为「complete 或 failed 任一终态即返回」）；② 目标项目（`deploy-access-chain` / `deploy-orchestration` 等 spec 所在仓）：义务正文降级为引用 §3.3，spec 只留项目特有面（等待点清单、探针绑定）；③ CLI / skill / `.opencode` 装配面零改动（无改名、无新增规范文件，`check_norms.py` 无常量变更）。
