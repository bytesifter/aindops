# change↔代码一致性核对报告 add-concept-docs-norm

> 本报告由 `and-feature-qualify`（标准 `references/verify-standards.md` §三 / §六）在 `openspec-verify-change` 只读核对后落盘。
> **本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）的输入**——G3 只消费分层证据的 `summary.json`。

## 结论

| 项 | 值 |
|----|----|
| **可复核 CRITICAL 数** | **0** |
| 停止判定 | 不停止（无带 `<file>:<lines>` 证据的 CRITICAL）→ 继续验证闭环 |
| 档位（profile） | `delivery` |
| 核对对象（本步重取） | `add-concept-docs-norm`（来源 `branch`，9/9 任务，`verdict=complete`，`worktree_branch_changes.py --openspec "D:\Program Files\nodejs\openspec.cmd"`） |
| 核对工具 | `openspec-verify-change`（`openspec instructions apply`） |
| 代码基线 | HEAD `29d42cb`，代码指纹 `0c9382dc0ee82769aa2a112eb2eb92270d9cbc570086fc04acee7fafe246cf8d`（`code_fingerprint`，含本轮迭代三方案文档；`dev-notes/test-reports/` 在排除区内，本报告不改变指纹） |

## 记分卡

| 维度 | 状态 |
|------|------|
| Completeness | 9/9 任务完成（`progress.remaining = 0`，`state = all_done`） |
| Correctness | **Not applicable**（`skip_specs: true`：规范内容变更不产生 spec 层行为增量，无 ADDED / MODIFIED / REMOVED / RENAMED 条目可核） |
| Coherence | design 10 项决策（D1–D10）全部落地，逐条遵循；**0 WARNING / 0 SUGGESTION**；另承接 1 项既有审计「待确认」（非本核对新增，见留痕） |

## CRITICAL（必须归档前修复）

无。

## WARNING（建议修复）

无。

## SUGGESTION（可后置）

无。

## 核对明细（D1–D10 逐条）

| 决策 | 落点证据 | 判定 |
|------|---------|------|
| D1 声明式双端，非强制单端/第三类型 | `norms/AGENTS-docs.md:58`（类型身体条目）+ `:62`（每篇声明行锚定端别，按端执法）；未新增文档类型、未强制全仓单端 | 遵循 |
| D5 声明行可 grep 可审计 | `norms/AGENTS-docs.md:62`（单行 + 固定 token「真值锚：不朽端 / 真值锚：精确端」+ 头部位置）；`norms/AGENTS-docs.md:202`（同步触发只命中精确端声明篇目，可按 token 过滤） | 遵循 |
| D7 端别判据 = litmus 一句话 | `norms/AGENTS-docs.md:69`（B 篇判定引「删台账具体值看结论」判据）；规范正文判据条款见 §1.3 条目内 | 遵循 |
| D2 禁状态断言，非禁数字 | `norms/AGENTS-docs.md:63`（「数字、版本号、第三方姿态等一切会烂的事实均属状态断言，不止数字」） | 遵循 |
| D3 三试金石是识别器，质量线独立四项 | `norms/AGENTS-docs.md:64`（质量线四项：结论可复算/一名一概念/边界完备/无裸状态断言）；试金石识别器与质量线分条款表述 | 遵循 |
| D4 台账 = 化石区 | `norms/AGENTS-docs.md:63`（证据入台账带 as-of 戳、台账允许烂、正文结论不得依赖现值、零同步义务） | 遵循 |
| D6 出处闸门本地化 | `norms/AGENTS-docs.md:66`（「本条为概念文档正文的本地完整表述；articles 的闸门权威仍是 AGENTS-article.md」——本地表述与权威声明并存，概念条目内无跨层引用断链） | 遵循 |
| D8 衰减率条款 | `norms/AGENTS-docs.md:65`（精确端版本戳 + 同步义务 + 衰减率失效顺序「符号 > 行号 > 取值」） | 遵循 |
| D9 概念文档不入细化链 | `norms/AGENTS-project.md:242`（豁免句：不在细化链上、不产实现约束，上游义务仅限 §三 精确端触发行） | 遵循 |
| D10 案例章节与下游债 | `norms/AGENTS-docs.md:68`–`:69`（A/B 两篇端别判定，路径 `docs/stateful-inference/{request-journey,state-ownership}.md` 与提案一致）；B 篇 L24/L26 实违记 mynewapi 对齐债，本仓不清偿 | 遵循 |

**登记面复核（R-2/R-3）**：`norms/AGENTS-docs.md:28`（§1.8 层 2 目录条件必建含 `concepts/`）、`:109`（层 2 枚举）、`:176`（§1.2 按有无清单）、`:194`+`:202`（§三 映射触发行）；`norms/agents-defaults.yaml` `layout.docs` 段 `concepts/` 行 + `user-guide` 注释让位「核心概念归 concepts/」。

**守卫复核（本步实跑）**：`python skills/_shared/tests/check_norms.py .`（仓库根为 norm_root）→ 0 errors / 0 warnings，exit 0。

**Non-Goals 核对**：

- `AGENTS-article.md` 未改动——本轮提交 `29d42cb` 触及 8 文件，不含 article.md。
- mynewapi 任何文件未触碰——B 篇两行实违仅以案例描述记债（`norms/AGENTS-docs.md:69`）。
- 未新增概念文档校验 skill / CI 门禁——`skills/` 树本轮零改动（镜像同步义务亦因不触及 skills/ 不触发）。

## 留痕与偏离

- **停止判据**按 `verify-standards.md` §三：仅「引用了具体 `<file>:<lines>` 证据的 CRITICAL」判停。本核对 0 条 CRITICAL，故不停止。
- **承接既有审计待确认项（记账，非新增）**：`and-norm-audit` 八维度 7 通过 + 1 待确认（③ 出处闸门双源——概念文档本地完整表述与 article.md 权威并存）。该取舍为 design D6 明示接受（触发层断链风险 > 语源重叠成本），已在 apply 阶段留痕，待人工裁决；本核对不将其升级为 WARNING（非回归、非偏离，属已文档化取舍的人裁决通道）。
- **工具口径**：`check_norms.py` 的 `norm_root` 语义为仓库根（含根 AGENTS.md），`--skills-dir` 缺省 `<norm_root>/skills`；误传 `norms` 会产生「根 AGENTS.md 不存在 + 受管标准文件缺失」假阳性 20 条（首跑即发现，已按正确口径重跑得 0/0）。此为调用参数语义注记，非缺陷。
- **镜像同步义务**：本轮未触及 `skills/`（git status 仅 norms/openspec/dev-notes），条件性义务不触发，不运行 `local_copy_sync.py`。
- **核对只读**：本步未修改任何代码或 change 产物；仅新增本报告。

## 验证执行留痕（步骤 5–11）

档位 `delivery`。目标机 `101`（`192.168.56.101`，机器声明面 `.opencode/machines/active`），部署环境 `test`（`deploy/envs/test.env`），`env: auto`。

| 步 | 动作 | 结局 |
|----|------|------|
| 5 检出 | base clone `~/.andops/repos/andops.git` `fetch origin feature/add-concept-docs-norm`（新分支）→ `git worktree add ~/.andops/worktrees/andops/feature/add-concept-docs-norm`（HEAD `983bad9`，状态干净） | 执行（git 归 skill） |
| 6 ensure-ready | `check --json` → `{"overall":"pass"}` | 执行 |
| 7a 静态检查 | `test --layer static --env test --branch …` → `shell-syntax` `rc=0`（`unit=andops`），证据落 `latest/checks/shell-syntax.json` | 执行 |
| 7b 单元 | `test --layer unit --app andops`：`pass`（217/217）；`--app cli`：`pass`（100 例：98 过 2 skipped） | 执行 |
| 8 构建/部署 | 入口未暴露 `warm` → 预热「不适用」；`build` → 生产镜像清单为空（零工作负载），幂等成功、零镜像产出；`up` → 幂等确保 ns `andops-feature-add-concept-docs-norm` | 执行（零工作负载，无对象） |
| 9 系统内/端到端 | 计划表态段 `systest: not_needed` / `e2e: not_needed`（非空理由：纯规范内容变更，无运行时行为与构建产物变化；零工作负载无端到端对象） | 不适用（事前豁免，不产生证据义务） |
| 10 证据 | 目标机产出并回传 `latest/{checks,unit}` + `runs/20261105-175607-0c9382d` / `-175625-` / `-175643-`（三 runs 指纹前缀均 `0c9382d`）；Job 一次性域由入口用后即清 | 执行 |
| 11 提交推送 | 本报告（补本节）+ 证据提交进分支后再次 `push` | 执行 |

**门禁复核（本机 `worktree_merge_check.py`）**：`allowed=true`、`reasons=[]`、`notes=[]`、`per_layer={unit:pass, systest:skipped, e2e:skipped}`、`per_check={shell-syntax:pass}`、`task_completeness=9/9`、`docs_triad` 四项 ok、`evidence_source` 两份均指向本 change、`plan_source=add-concept-docs-norm`。

**指纹一致性**：两份 `summary.json` 与 `latest/checks/shell-syntax.json` 的 `code_fingerprint` 均为 `0c9382dc0ee82769aa2a112eb2eb92270d9cbc570086fc04acee7fafe246cf8d`，与本地代码树一致（证据仅在非证据提交之后产出，`dev-notes/test-reports/` 在指纹排除区内，本节追加与证据提交均不改变指纹）。

**其他记账**：本轮未触及 `skills/` → 镜像同步义务不触发；实施提交 `29d42cb` 曾误纳临时消息文件并已 amend 清除（提交未推送，无 force 推送）；任务 4.1 为条件分支（待 `add-prose-style-norm` 合入 master 后复核 `agents-defaults.yaml` 两段齐全），已按 tasks 注记跳过，归 admit 阶段承接。
