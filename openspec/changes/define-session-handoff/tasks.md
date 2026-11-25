# Tasks

## 1. 会话前置拆两支（文档面）

- [ ] 1.1 `skills/and-feature-admit/references/integration-standards.md` §五「会话前置」拆两支：`不应删（会话未归档）` 与 `不应删（会话为执行入口）`（预期态、C `blocked-host`、交接 discard、不计缺陷 / 异常），并写机械判据（工作树创建会话 = 本轮 `entry_fingerprint.session`，报告三值并列）。验证：该节含两支与三值并列要求；`Select-String '会话为执行入口'` 命中且不与「异常」同句。
- [ ] 1.2 同节补编排口径：每迭代 [推荐] 两会话（qualify → admit）；单会话模式报告记「单会话降级」。验证：该节含「两会话」与「单会话降级」两处表述。

## 2. 契约来源补全

- [ ] 2.1 `skills/_shared/references/reclaim-contract.md` §三 补一句：`blocked-host` 合法来源 = 执行入口会话（不可自归档）/ 宿主拒绝或通道不可用。验证：句子含两来源且四态闭集未变（无新增态名）。

## 3. 同步与实例复核

- [ ] 3.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills`；`python skills/_shared/tests/check_skill_copy_sync.py` rc=0；`python skills/_shared/tests/check_norms.py .` rc=0。验证：三命令 rc=0。
- [ ] 3.2 本轮 admit（单会话模式）按新标签记录：报告出现 `不应删（会话为执行入口）`，且该行不进入「异常」区；记录工作树路径与两个会话 id。验证：报告段落可复核（`Select-String` 命中标签；异常区无该对象）。

## Workflow follow-up

- 归档后由 `and-feature-admit` 关闭台账 F-102。
- 两会话模式在下一迭代首次实践（本迭代为单会话降级实例）。
