# change↔代码一致性核对报告 add-deploy-wait-semantics

> 本报告由 `and-feature-qualify`（标准 `references/verify-standards.md` §三 / §六）在 `openspec-verify-change` 只读核对后落盘。
> **本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）的输入**——G3 只消费分层证据的 `summary.json`。

## 结论

| 项 | 值 |
|----|----|
| **可复核 CRITICAL 数** | **0** |
| 停止判定 | 不停止（无带 `<file>:<lines>` 证据的 CRITICAL）→ 继续验证闭环 |
| 档位（profile） | `delivery` |
| 核对对象（本步重取） | `add-deploy-wait-semantics`（来源 `branch`，7/7 任务，`verdict=complete`，`worktree_branch_changes.py --openspec "D:\Program Files\nodejs\openspec.cmd"`） |
| 核对工具 | `openspec-verify-change`（`openspec status` / `openspec validate --type change` / `openspec instructions apply`） |
| 代码基线 | HEAD `feb84c4`，代码指纹 `c7786773dc6950100befe5c43b24eae95f76e47497f057ae1cb9ea4109e7ac53`（含本轮迭代三方案文档；`dev-notes/test-reports/` 在排除区内，本报告不改变指纹） |

## 记分卡

| 维度 | 状态 |
|------|------|
| Completeness | 7/7 任务完成（`progress.remaining = 0`，`state = all_done`） |
| Correctness | **Not applicable**（`skip_specs: true`，`artifactPaths.specs.status = skipped`：规范内容变更不产生 spec 层行为增量，无 ADDED / MODIFIED / REMOVED / RENAMED 条目可核） |
| Coherence | design 6 项决策（D1–D6）全部落地，逐条遵循；**0 WARNING / 0 SUGGESTION** |

## CRITICAL（必须归档前修复）

无。

## WARNING（建议修复）

无。

## SUGGESTION（可后置）

无。

## 核对明细（D1–D6 逐条）

| 决策 | 落点证据 | 判定 |
|------|---------|------|
| D1 落点：义务正文收规范层 §3.3，不放项目 spec | `norms/AGENTS-deploy.md:144`（§3.3 节锚）；下游承接表 `dev-notes/requirements/add-deploy-wait-semantics/README.md` §三 两行（承接内容 = 引用化 + 项目特有面） | 遵循 |
| D2 只立结果义务、成对立法 | `norms/AGENTS-deploy.md:146`（早失败义务：可判定失败 [必须] 提前终止非零退出 + [禁止] 超时唯一出口）、`:148`（判定权威：真实终态，线索 [禁止] 单独构成判定）——义务与禁令成对，机制词零进正文 | 遵循 |
| D3 不立墙钟指标 | `norms/AGENTS-deploy.md:150`（非目标段「不设数值时长阈值」明文）；全节无数值阈值 | 遵循 |
| D4 判据枚举归实现 | `norms/AGENTS-deploy.md:150`（「具体判据（如载体状态码枚举）属实现侧，不在约束内」）；`norms/agents-defaults.yaml` 零改动（`git diff master -- norms/agents-defaults.yaml` 空） | 遵循 |
| D5 诊断质量折叠进主句 | `norms/AGENTS-deploy.md:146` 尾句「提前失败时[必须]指明失败对象与首要原因」（子句折叠，未单立条目） | 遵循 |
| D6 节号追加 + 术语登记 | 节号 `norms/AGENTS-deploy.md:105/121/144`（3.1→3.2→3.3 未顺移）；glossary `norms/AGENTS-glossary.md:43`/`:44` 两行（指针 → §3.3，一行辨识不复述）；deploy.md 元数据 `:304`/`:305`（2026-11-05 / 4.2）、glossary 元数据 1.0 | 遵循 |

**Non-Goals 核对**：

- `deploy/deploy.sh` 零改动——`git diff master -- deploy/` 空输出（实现跟进债务经承接表登记）。
- 无墙钟 / 性能指标——§3.3 全节无数值（`:146`-`:150` 实读）。
- §3.1 豁免面未动——`git diff master -- norms/AGENTS-deploy.md` 仅含 §3.3 追加与元数据随升（L144-150 插入 + L304/305），§3.1（L105-120）逐字未变。
- 目标项目 spec 零改动（不在本仓，各仓自建 change 承接）。

**Proposal 账单复核**：proposal.md Impact 声明三处编辑目标（deploy.md / glossary / 承接表 README）与实际 diff 面（8 文件 = 上述三处 + openspec change 产物 4 件 + tasks 勾选）一致，无出入；三方案补齐属 qualify 阶段门禁补课（`AGENTS-docs.md` §1.8 fail-closed 补课路径），非范围外新增。

## 留痕与偏离

- **停止判据**按 `verify-standards.md` §三：仅「引用了具体 `<file>:<lines>` 证据的 CRITICAL」判停。本核对 0 条 CRITICAL，故不停止。
- **工具偏离**：Windows 上 `worktree_branch_changes.py` 以裸名 `openspec` 子进程调用命中 ps1 shim 失败；本步按脚本 `--openspec` 入口显式指向 `D:\Program Files\nodejs\openspec.cmd` 重跑，得 `verdict=complete`（7/7）。属执行机工具解析问题，非 change 状态问题（存量已知偏离，处置同 `add-prose-style-norm` 报告）。
- **核对只读**：本步未修改任何代码或 change 产物；仅新增本报告。
- **前置门禁留痕**（§二）：入口门禁 `worktree_ops_gate.py` `allowed=true`（分支 `feature/add-deploy-wait-semantics`）；完整性三态 `complete`（7/7，两次判定一致）；docs_triad 首判 missing/hollow/broken → 按 reasons 直连补课路径补齐三方案后复判全 ok（语义对齐：R-1 → D1-D6 → unit 场景（守卫回归 / 语料合规 / CLI 锁 / shell 语法）→ 通过标准（全绿 / 0 errors / rc=0），R-2 → D1 引用化 → 工作台合法场景（validate 退出码 0），链覆盖成立）；本地镜像同步**不适用（本轮未改 skills/）**（`git diff master --name-only` 无 skills/ 命中，`git status --porcelain` 干净）；同步主干 `Already up to date`（master = origin/master = e6df1b0 = 分支基点，零冲突）。

## 验证执行留痕（步骤 5–11）

档位 `delivery`。目标机 `101`（`192.168.56.101`，机器声明面 `.opencode/machines/active`），部署环境 `test`（`deploy/envs/test.env`），`env: auto`。

| 步 | 动作 | 结局 |
|----|------|------|
| 5 检出 | base clone `~/.andops/repos/andops.git` `fetch origin`（新增 `origin/feature/add-deploy-wait-semantics`）→ `git worktree add -b feature/add-deploy-wait-semantics ~/.andops/worktrees/andops/feature/add-deploy-wait-semantics origin/feature/add-deploy-wait-semantics`（HEAD `feb84c4`，状态干净） | 执行（git 归 skill） |
| 6 ensure-ready | `check --json` → `{"overall":"pass"}`（`check --env test --json` 静默无输出——存量缺陷第二次独立复现，先例 `align-language-norm-mechanisms` W3，记账） | 执行 |
| 7a 静态检查 | `test --layer static --env test --branch …` → `shell-syntax` `rc=0`（`unit=andops`），证据落 `latest/checks/shell-syntax.json` | 执行 |
| 7b 单元 | `test --layer unit --app andops`：`pass`（217/217）；`--app cli`：`pass`（100 例：98 过 2 skipped） | 执行 |
| 8 构建/部署 | 入口未暴露 `warm` → 预热「不适用」；`build` → 生产镜像清单为空（零工作负载），幂等成功、零镜像产出；`up` → 幂等确保 ns `andops-feature-add-deploy-wait-semantics` | 执行（零工作负载，无对象） |
| 9 系统内/端到端 | 计划表态段 `systest: not_needed` / `e2e: not_needed`（非空理由：纯规范内容变更，无运行时行为与构建产物变化；零工作负载无端到端对象） | 不适用（事前豁免，不产生证据义务） |
| 10 证据 | 目标机产出并回传 `latest/{checks,unit}` + `runs/20261105-222521-c778677` / `-222538-` / `-222606-`（三 runs 指纹前缀均 `c778677`）；Job 一次性域由入口用后即清 | 执行 |
| 11 提交推送 | 本报告（补本节）+ 证据提交进分支后再次 `push` | 执行 |

**门禁复核（本机 `worktree_merge_check.py`）**：`allowed=true`、`reasons=[]`、`notes=[]`、`per_layer={unit:pass, systest:skipped, e2e:skipped}`、`per_check={shell-syntax:pass}`、`task_completeness=7/7`、`docs_triad` 四项 ok、`evidence_source` 两份均指向本 change、`plan_source=add-deploy-wait-semantics`。

**指纹一致性**：两份 `summary.json` 与 `latest/checks/shell-syntax.json` 的 `code_fingerprint` 均为 `c7786773dc6950100befe5c43b24eae95f76e47497f057ae1cb9ea4109e7ac53`，与本地代码树一致（证据仅在非证据提交之后产出，`dev-notes/test-reports/` 在指纹排除区内，本节追加与证据提交均不改变指纹）。

**其他记账**：① 就绪探针 `check --env <env> --json` 静默无输出（存量缺陷第二次复现，处置同 W3；本次以 `check --json` 取值，未改代码以免证据指纹失效）——与承接表 #1 行（`job_run` 谓词）同属入口修复面，建议下游承接 change 拼车；② gitee SSH 瞬时抖动两次（本地 push 首次 EOF、目标机 fetch 首次 access rights），重试均愈，未构成目标塌；③ `worktree_branch_changes.py` 以 `--openspec` 显式指向 `.cmd` 重跑（存量已知偏离，处置同 `add-prose-style-norm` 报告）。
