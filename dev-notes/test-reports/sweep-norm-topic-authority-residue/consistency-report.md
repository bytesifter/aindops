# change↔代码一致性核对报告：sweep-norm-topic-authority-residue

- **核对时间**：2026-10-27（and-feature-qualify 验证闭环步骤 4）
- **档位（profile）**：`delivery`（默认；带 `<file>:<lines>` 证据的 CRITICAL 才停下）
- **核对对象**：`worktree_branch_changes.py` 于本步**重取**（非前置门禁快照）：1 个 change——`sweep-norm-topic-authority-residue`（source=branch，18/18 complete）
- **核对能力**：openspec 自带 `openspec-verify-change`（只读，未修改任何代码或 change 产物）
- **基准提交**：feature 分支 @6165b08（= master @486a00f + 本轮改动单提交）

## 结论

**可复核 CRITICAL 数：0** —— 未发现引用 `<file>:<lines>` 证据的 CRITICAL，核对通过，闭环继续。

## 维度结果

| 维度 | 检查 | 结果 |
|---|---|---|
| Completeness | Task Completion | **pass**：`openspec instructions apply` 报 18/18、remaining=0、state=all_done |
| Completeness | Spec Coverage | **不适用**：change 声明 `skip_specs: true`（specs 工件状态=skipped，修宪程序有意省略，零 delta） |
| Correctness | Requirement Implementation Mapping | **不适用**：无 delta specs，无可读 ADDED/MODIFIED 需求 |
| Correctness | Scenario Coverage | **不适用**：同上，无场景可核对 |
| Coherence | Design Adherence | **pass**：D1–D5 逐条遵循（证据见下） |
| Coherence | Code Pattern Consistency | **pass**：指针行模式与产物落点均合规（证据见下） |

## Design Adherence 证据（D1–D5 逐条）

| 决策 | 判定 | 证据 |
|---|---|---|
| D1 F4 权威归 code §1.7、deploy §十 指针化 | 遵循 | `norms/AGENTS-deploy.md:240` 与 `:254` 均为指向 `./norms/AGENTS-code.md` §1.7 的指针行；`git diff --stat` 确认 `norms/AGENTS-code.md` 未改动（权威侧零变更） |
| D2 F5「测试下限」口径 | 遵循 | `norms/AGENTS-openspec.md:32` 新增测试下限正文（含「不含实现任务的 change 本条不适用，无需豁免声明」）；`:43`/`:52`/`:54` 三钩子行改为下限口径；「各至少一项」全仓零命中 |
| D3 门禁表指针化的「度」 | 遵循 | `norms/AGENTS-test.md:129`（检查内容列=指针问句、失败处理列=「按 §1.6 重叠分档处置」动作短语）、`:133`（失败处理列=「按 §5.1 重写」） |
| D4 指针行不带模态标记 | 遵循 | `AGENTS-openspec.md:25`、`AGENTS-deploy.md:240`、`:254` 三处指针行均无 `[必须]`/`[禁止]` 标记 |
| D5 修宪自指先例声明 | 遵循 | F5 修复为任务组 1 首位落地；自我豁免声明仅记 `design.md` D5 节，未写入规范正文 |

**apply 扩围回写一致性**：:240 纳入已同步三处——`design.md` D1「apply 补充（2026-10-27）」、`proposal.md` What Changes F4 条、`tasks.md` 3.1（含纳入原因与确认日期）→ 三处口径一致。

## Code Pattern Consistency 证据

- 指针行格式（相对路径 + §锚 + 无模态）与既有先例 `norms/AGENTS-code.md:47`（容器镜像本地化让渡指针）一致。
- 产物落点符合 `openspec/config.yaml` context 放置规则：change 产物在 `openspec/changes/<name>/`、自检文档在 `dev-notes/analysis/`、规范正文修改全部在 `norms/`（根目录无散落）。
- 确定性验证对当前文本全部通过：`check_norms.py` 0 findings（含新锚 §1.6/§1.7/§5.1/§四.2/§4.3 全解析）；契约守卫/副本同步/残留/自引用四件套 0；`openspec validate` valid=true。

## finding 分组

- **CRITICAL**：无。
- **WARNING**：无。
- **SUGGESTION**：无。

## 前置门禁留痕（and-feature-qualify §二）

| 门禁 | 判定 | 依据 |
|---|---|---|
| 执行入口 | **放行** | `worktree_ops_gate.py --dir .` → `allowed: true`；当前会话 worktree 为 detached @486a00f（游离态，master 工作树在 D:/code/andops 非本会话），符合「非 master 的当前会话 worktree」 |
| change 完成度 | **放行（complete）** | `worktree_branch_changes.py`（门禁时刻，source=worktree）与 `worktree_merge_check.py --completeness-only` 双判 18/18、verdict=complete；核对步已按口径重取（source=branch），两时刻一致 |
| 本地镜像同步 | **不适用（本轮未改 skills/）** | `git diff master --name-only` + porcelain 全量核对：改动面仅 norms/×4 + openspec/changes/ + dev-notes/，零 `skills/` 命中 |
| 档位 | delivery（默认） | 全层（unit/systest/e2e）+ 核对按 §三 判定 |

## 边界声明

本报告按 `and-feature-qualify` 标准 §六 为**只读核对产物**，[禁止] 作为 `and-feature-admit` 合并门禁（G3）输入——G3 只消费分层测试证据的 `summary.json`。
