<!-- andops:snapshot from norms/core/gate-rubric.md @ 15dce984d0a7 -->
﻿# 准入准出判定 rubric（gate-rubric）
> 类型：**契约**

本文件是 `aind-feature-assess` 的**语义判据唯一权威**：定义机械面 / 语义面、findings schema、建议处置与边界。机械事实由 `./skills/_shared/worktree_merge_check.py` 产出；放行动作归流程，本文件与评估器都不做 gate。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、输入

| 输入 | 来源 | 说明 |
|---|---|---|
| 迭代目录 | `dev-notes/feature/<迭代>/` | 三件套 + 计划表态 + 证据根 |
| 分支 / ref / base | git | 待判对象；`--ref` 缺省 `HEAD` |
| 证据根 | 迭代内 `test-reports/latest/**` | G3 寻址面 |
| 审计报告 | 内容面路由产出 | article / norm / design / mixed |
| 内容面 | 迭代 README 页脚 | 闭集与审计能力路由见 `norms/core/closeout-orchestration.md` §三 |
| profile | 调用方 | `delivery` / `unit-only` / `smoke` |
| profile 作用面 | 覆盖强度 | 只改**覆盖层数**（T2 按 profile 走），不改语义判据与 findings 口径 |

## 二、机械面（引擎字段）

`./skills/_shared/worktree_merge_check.py` 输出：

- `allowed` / `reasons`
- `docs_triad`（iteration / requirements / design / test_plan / cross_refs）
- `iteration_binding`（orphan / declared-not-done）
- `task_completeness`（只报数）
- `per_layer` / `evidence_source` / `code_fingerprint`
- `pure_doc`（declared / review）
- `program_surface`（state / judged_by）
- `stray_files`（state / paths）
- `eligibility`（state / paths / substantive / carried）
- `t2_short_circuit`（state）
- `triad_fingerprint`（state）

机械 findings 直接映射：

| 引擎字段 | findings.gate | 状态 |
|---|---|---|
| `allowed=false` | `overall` | `fail` |
| `docs_triad.*` 非 `ok` / `exempt` | `docs_triad.<field>` | `fail` |
| `iteration_binding` 非 `ok` | `iteration_binding` | `fail` |
| `task_completeness.incomplete` | `task_completeness` | `needs_human` |
| `per_layer.*` 非 `pass` / `skipped` | `evidence.<layer>` | `fail` / `unknown` |
| `pure_doc.review` 未通过 | `pure_doc` | `fail` |
| `stray_files.state == violation` | `stray_files` | 一阶 `advisory`（记 `notes`）；启用阻断后为 `fail` |
| `eligibility.state == no-closeout-object` | `eligibility` | `needs_human`（停在原地，承载对象交 tidy） |
| `eligibility.ledger_conflict` 非空 | `eligibility` | `fail`（台账写产物 [禁止] 经 feature 分支承载） |
| `allowed=false`（判定器身份不一致） | `evidence.engine_identity` | `fail` |

- **口径三态**（`comparable` / `incomparable` / `missing` / `stale`）由引擎 `reasons` 透出；`incomparable` 的 reason [必须] 含双方 `scheme` 与指纹前 7 位（契约 `./evidence-contract.md` §二）。
- **`eligibility` 三态**（引擎 `closeout_eligibility`；编排位置见 `./closeout-orchestration.md` §一）：`eligible` 走原闭环；`evidence-refresh` 走轻路径（同树重取证，不重走全层、T2 不重跑，结论记 `refreshed`）；`no-closeout-object` 停在原地（[禁止] 自行删除承载对象，交 `aind-env-tidy`）。**fail-closed 默认 = `eligible`**（任一条件不可判不判成不达标）；可减面复用声明面 `gate.paths`，[禁止] 另存前缀清单。
- **`stray_files` 分阶与执行腿**（判据唯一实现 = `skills/_shared/tests/check_stray_files.py`，判据正文 = `./norms/core/AGENTS-project.md` §5.2）：**一阶**（本 change 落地轮）违规只进 `notes`、不改 `allowed`；**阻断形态**（`fail`）须在「准出前提交面已闭合」的前提成立后启用——否则测试夹具的合法未跟踪件会全线误拦（本 change 实测边界）。执行腿分档：检测面 [禁止] 删除任何件；清理与删除仍须经 `./safety-redlines.md` §三 授权通道，或由处置人 `git add` / 迁入 `temp/`。
- **判定器身份**：引擎入口自校验「判定器文件 ≡ `HEAD` blob」；不一致即 `allowed=false`（reason 含「判定器与 HEAD 不一致」），[禁止] 把工作区版本当作判定依据（design D4）。

## 三、语义面（AI 判据）

| gate | 判据 | 失败含义 |
|---|---|---|
| `triad_chain` | R 项 → 技术决策 → needed 层通过标准，链覆盖无缺口 | 三件套形式齐备但语义断裂 |
| `evidence_shape` | `summary.json` 的 `status` / `carrier`（执行载体）/ 指纹 / 计数与声明一致，无形状矛盾 | 证据不可复核 / 与声明矛盾 |
| `task_judgment` | 未完成任务是否属 apply 未完成 / 窗口内任务 / 跨域交接 / archive 放行（分类判据 = 引擎 `completeness_verdict` 与 `task_categories`） | 未判 = 不放过 |
| `content_face` | 内容面对应的审计已跑且结论足够（`code` 面口径由后续 change 承载，本 change 不消费） | 调而不记 / 结论不足 |
| `waiver` | 计划 `not_needed` 有非空理由，且理由 [必须] 引用声明面结论（声明文件 + 行，或「人判」+ 依据 + 人 + 时间）——无引用记 `needs_human`；**只豁免证据义务**（T1 / G3 消费），T2 的集成覆盖另记、不继承本题 | 沉默从严 / 双语义冲突 / 理由与声明面事实矛盾（机械面另判） / 拿计划豁免当 T2 覆盖 |

| `program_surface` | 四态机械判定（`program` / `non_program` / `ambiguous` / `undetermined`），归类口径见下方注记；仅 `non_program` 可短路 | 判不清即 `ambiguous`；声明面矛盾或 git 不可复核即 `undetermined` -> 照旧全跑（fail-closed） |
| `t2_short_circuit` | 单分支轮 ∧ `master↔分支尖端` diff ⊆ 非程序面 ∪ `dev-notes/issues.md` ∪ `openspec/changes/` ∧ 两侧指纹相等 -> `covered-by-qualify`（一等结局） | 条件全机械可复核；任一项不成立或不可判（多分支轮 / 触被测面 / 指纹缺失或不等）-> `none`，照旧三层全跑 |

- `waiver` 与 T2 覆盖的分离口径：本轮若 T1 跳层而 T2 跑层（或反之）**不构成矛盾**，两者语义不同、报告分栏记；T2 要跳层 [必须] 有独立人工确认记录（层 / 理由 / 确认人 / 时间）。
- **`program_surface`（改动性质四态；机械面由引擎给，语义复核由 AI 给）**：引擎 `program_surface_state()` 算全部改动路径（`merge-base..HEAD` ∪ 未提交含未跟踪），按声明面 `norms/agents-defaults.yaml` 的 `gate.paths` 归类：
  - `program`：命中程序面（含**未登记路径**，fail-closed）-> 照旧全跑，[禁止] 短路；
  - `non_program`：全部落非程序面 -> 可短路，结论 [必须] 记 `not_applicable`（一等结局），[禁止] 记 `skipped(waived)`；
  - `ambiguous`：仅行为面（程序面内 `.md`）改动 -> 引擎不判语义，由 AI 复核「纯措辞级 / 行为变更」并留痕；**判不清即照旧全跑**（fail-closed），[禁止] 把复核做成可配置开关；
  - `undetermined`：声明面矛盾（`gate.paths` 两集合交集非空 / 缺一列表）或 git 不可复核 -> 照旧全跑。
  本判定 **不只约束「要不要跑测试」**：`non_program` 是一等结局而非豁免，故不受本条 `waiver` 的人工确认条款约束；`waiver` 路径的人工确认义务原样保留、不因本条放宽。
- **窗口 / 跨域两态**（design D6）：`windowed` -> 放行并记「本轮窗口内闭环」；`cross-domain` -> 记 `not_executed` + 交接留痕，不阻断。类别由 tasks 显式标注（`<!-- window -->` / `<!-- cross-domain -->`）或引擎关键词派生（目标机 / 机器域）。
- `content_face` 的 `code` 面口径 [禁止] 在本 rubric 内发明；本轮 `code` 面按「不适用（无 audit 面）」记，待承载该口径的 change 落地后再纳入判据。

语义 findings [必须] 带可指认来源（文件 + 行 / 报告路径）；[禁止] 拍脑袋。

## 四、findings schema

```json
{
  "gate": "triad_chain|evidence_shape|task_judgment|content_face|waiver|docs_triad.*|...",
  "status": "pass|fail|unknown|needs_human",
  "source": "path:line 或报告路径",
  "reason": "一句话可复核理由"
}
```

## 五、建议处置（disposition）

```text
任一 fail              -> block
任一 unknown / needs_human -> needs_human
全部 pass              -> allow
gate-changing（bootstrap.required=true） -> allow + bootstrap 留痕
```

- **bootstrap 通道**（design D3）：`bootstrap.required=true` 时流程 [必须] 落「按分支口径判一次 + 双指纹留痕（分支口径 fp / master 口径 fp）+ 合并后 master 侧复核」三项；bootstrap **只解锁口径自指**，[禁止] 当作层证据豁免或全局跳过门禁。
- 评估器只输出 `recommended_disposition`；[禁止] 输出 `allowed`。
- 流程（qualify / admit）据 disposition + 安全红线计算 `allowed` 并记录；评估器不写主干、不合并、不阻断。

## 六、边界

- 机械面 [禁止] 评估器重写；只调用引擎。
- 语义面 [禁止] 评估器替代审计 skill；只消费审计报告。
- 报告 [禁止] 另造一套；评估输出作为流程报告片段。
- 无计划 / 计划畸形：按 `./norms/core/AGENTS-test.md` §1.3 从严（全层 needed），由引擎 reasons 透出。

**最后更新**：2026-12-10
**版本**：2.6
**相关文件**：`./skills/_shared/worktree_merge_check.py`、`./norms/core/AGENTS-test.md` §1.3；证据形状见 `./norms/flow/AGENTS-test-flow.md` §1.2、`./norms/core/AGENTS-docs.md` §1.8
