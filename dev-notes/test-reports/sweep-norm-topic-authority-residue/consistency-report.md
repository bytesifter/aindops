# change↔代码一致性核对报告：sweep-norm-topic-authority-residue

- **核对时间**：2026-11-01（and-feature-qualify 验证闭环步骤 4，合并 master 后重跑）
- **档位（profile）**：`delivery`（默认；带 `<file>:<lines>` 证据的 CRITICAL 才停下）
- **核对对象**：`worktree_branch_changes.py` 于本步**重取**（非前置门禁快照）：1 个 change——`sweep-norm-topic-authority-residue`（source=branch，18/18 complete）
- **核对能力**：openspec 自带 `openspec-verify-change`（只读，未修改任何代码或 change 产物）
- **基准提交**：feature 分支 @`b8a1740`（= master `dd92bb3` + 本轮 4 提交 + 测试计划 1 提交）

## 结论

**可复核 CRITICAL 数：0** —— 未发现引用 `<file>:<lines>` 证据的 CRITICAL，核对通过，闭环继续。

> 上一轮（2026-10-27，基准 `6165b08`）同为 0 CRITICAL；本轮差异源于 master 新入 `declare-test-activation-and-carrier`（表态段机制），核对重点即「本 change 修订与新机制的相容性」。

## 维度结果

| 维度 | 检查 | 结果 |
|---|---|---|
| Completeness | Task Completion | **pass**：tasks.md 18/18 全 `[x]` |
| Completeness | Spec Coverage | **不适用**：`skip_specs: true`（修宪程序有意省略，零 delta） |
| Correctness | Requirement Implementation Mapping | **不适用**：无 delta specs |
| Correctness | Scenario Coverage | **不适用**：同上 |
| Coherence | Design Adherence | **pass**：D1–D5 逐条遵循（合并后行号重新实证，见下） |
| Coherence | Code Pattern Consistency | **pass**：指针行格式对齐先例 `norms/AGENTS-code.md:47` |

## Design Adherence 证据（D1–D5，合并后基准）

| 决策 | 判定 | 证据（本轮实证） |
|---|---|---|
| D1 F4 权威归 code §1.7、deploy §十 指针化 | 遵循 | `norms/AGENTS-deploy.md:240`、`:254` 均为 §1.7 指针行（无模态）；权威侧 `norms/AGENTS-code.md:45-46` 承载被指内容；`git diff 486a00f..HEAD` 证实 code.md / project.md 零改动 |
| D2 F5「测试下限」口径 | 遵循 | `norms/AGENTS-openspec.md:32` 下限正文；三钩子行 `:45`/`:55`/`:57` 均下限口径；「各至少一项」全仓零命中（仅 change 产物内作历史引文） |
| D3 门禁表指针化的「度」 | 遵循 | `norms/AGENTS-test.md:143`（→ code §1.6，动作短语）、`:147`（→ project §5.1，「按 §5.1 重写」）；合并使行号自 :129/:133 漂移，内容逐字一致 |
| D4 指针行不带模态标记 | 遵循 | `AGENTS-openspec.md:25`、`AGENTS-deploy.md:240`/`:254`、`AGENTS-test.md:143`/`:147` 均无 `[必须]`/`[禁止]` |
| D5 修宪自指先例声明 | 遵循 | 任务组 1（F5）居首位且全勾；自我豁免仅记 `design.md:59-61`，未入规范正文 |

## 与新入表态段机制的关系（本轮核对重点）

master 侧 `declare-test-activation-and-carrier` 新入：`AGENTS-test.md` §1.3 机器读表态段（`:44-66`）、门禁引擎表态解析、`deploy/project.yaml` 的 `test_units` + `carrier`。核对结论：**无冲突、无语义重叠**——

- **(a)** §4.2 被指针化两行（`:143` 查重 / `:147` 提交信息）与 §1.3 主题正交；master 在 §一 新增仅使 §4.2 行号下移，指针内容不受影响。
- **(b)** master 对钩子表只增不改（worktree 迁移检查行 `:42`/`:54`/`:59-63`、§六 `:112-128`）；F5 三行 `:45`/`:55`/`:57` 在合并结果中原样保留。测试下限（tasks 义务）与表态义务（计划义务）正交。
- **(c)** 全部锚点在合并后仍有效：F9 锚 `AGENTS-test.md:125` → `:158` §4.3 存在且匹配；F3 ★行 `AGENTS-openspec.md:25` → §四.2（`AGENTS-test.md:135`）存在；master 新入 `AGENTS-deploy.md:262` 亦指向 §4.3，落点正确。
- **修订后 §1.3 可用性实证**：本轮新增测试计划（`b8a1740`）的表态段与修订后 §1.3 格式逐字段一致，`extract_declared_stances` 解析 `err=None`、三层全 `needed`。
- **静态验证**：`check_norms.py`（findings 空、errors=0）、`check_skill_contracts.py`（0 命中）、`openspec validate sweep-norm-topic-authority-residue --strict`（valid）三者 exit=0。

## finding 分组

- **CRITICAL**：无。
- **WARNING**（1 条，带位置证据，记账继续）：
  1. `norms/AGENTS-test.md:146` 魔法数字行指针「按 `./norms/AGENTS-code.md` §二 处置」指向错位——现行 code.md §二 = `:49` 注释原则，魔法数字正文在 §1.2 = `:13-17`。该错位生于 `717523a`（test.md 诞生时即指 §二），**非本 change 改动行**；但属任务 2.4 九行自检范围，`dev-notes/analysis/norm-echo-row-audit.md:13` 判「指针 · 合规」仅以「既有指针行」为由、未核目标内容，判定不完整。属 F9 同类（锚真实存在、内容错位），确定性检查器免疫。**建议**：锚改 §1.2（本 change 收口前补一步，或立后续小 change）。
- **SUGGESTION**（1 条，带位置证据，记账继续）：
  1. `dev-notes/analysis/norm-echo-row-audit.md:9-21,42-50` 所引行号为合并前基准（audit `:40` 已声明），若文档跨合并期复用，建议补一行合并后行号对照注记。

## WARNING 1 的处置（收口补一步）

处置口径：**本 change 收口前补一步**——`norms/AGENTS-test.md:146` 锚 `§二` → `§1.2`，属 F9 同类的锚错位单点修正，与本 change 主题（回声层清扫）同质，且落在任务 2.4 九行自检范围（audit 漏判补漏）。修正后 `check_norms.py` 复跑 0 findings，随后进入分层测试（证据指纹覆盖该修正）。

## 前置门禁留痕（and-feature-qualify §二）

| 门禁 | 判定 | 依据 |
|---|---|---|
| 执行入口 | **放行** | `worktree_ops_gate.py --dir .` → `allowed: true`；当前会话 worktree 在 `feature/sweep-norm-topic-authority-residue`，非 master |
| change 完成度 | **放行（complete）** | `worktree_branch_changes.py`（source=branch，18/18）与 `worktree_merge_check.py --completeness-only`（verdict=complete）双判一致 |
| 本地镜像同步 | **不适用（本轮未改 skills/）** | `git diff master --name-only` + porcelain 全量核对：零 `skills/` 命中 |
| 档位 | delivery（默认） | 全层（unit/systest/e2e）+ 核对按 §三 判定；测试计划 `dev-notes/test-plans/sweep-norm-topic-authority-residue/README.md` 表态段三层全 `needed`（`b8a1740`） |

## 边界声明

本报告按 `and-feature-qualify` 标准 §六 为**只读核对产物**，[禁止] 作为 `and-feature-admit` 合并门禁（G3）输入——G3 只消费分层测试证据的 `summary.json`。

**最后更新**：2026-11-01
**版本**：2.0（上一轮 1.0 见 git 历史 `c1e63d9`）
