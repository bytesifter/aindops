# change↔代码一致性核对报告 add-prose-style-norm

> 本报告由 `and-feature-qualify`（标准 `references/verify-standards.md` §三 / §六）在 `openspec-verify-change` 只读核对后落盘。
> **本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）的输入**——G3 只消费分层证据的 `summary.json`。

## 结论

| 项 | 值 |
|----|----|
| **可复核 CRITICAL 数** | **0** |
| 停止判定 | 不停止（无带 `<file>:<lines>` 证据的 CRITICAL）→ 继续验证闭环 |
| 档位（profile） | `delivery` |
| 核对对象（本步重取） | `add-prose-style-norm`（来源 `branch`，10/10 任务，`verdict=complete`，`worktree_branch_changes.py --openspec "D:\Program Files\nodejs\openspec.cmd"`） |
| 核对工具 | `openspec-verify-change`（`openspec status` / `openspec instructions apply`） |
| 代码基线 | HEAD `f457f2d`，代码指纹 `7d08779695bdb938c31e5f48dc8bc8c4f9a9cd070d4aa981eac65d3d4001c9d0`（`code_fingerprint`，含本轮迭代三方案文档；`dev-notes/test-reports/` 在排除区内，本报告不改变指纹） |

## 记分卡

| 维度 | 状态 |
|------|------|
| Completeness | 10/10 任务完成（`progress.remaining = 0`，`state = all_done`） |
| Correctness | **Not applicable**（`skip_specs: true`，`artifactPaths.specs.status = skipped`：规范内容变更不产生 spec 层行为增量，无 ADDED / MODIFIED / REMOVED / RENAMED 条目可核） |
| Coherence | design 8 项决策（D1–D8）全部落地，逐条遵循；**0 WARNING / 0 SUGGESTION** |

## CRITICAL（必须归档前修复）

无。

## WARNING（建议修复）

无。

## SUGGESTION（可后置）

无。

## 核对明细（D1–D8 逐条）

| 决策 | 落点证据 | 判定 |
|------|---------|------|
| D1 法理定位：出处闸门第四类推论，非新审美 | `norms/AGENTS-writing.md:312`–`:314`（§10.2 只指针不复述 `AGENTS-article.md` §3.4，结构层权威不动）；全文未引用任何开源写作指南正文 | 遵循 |
| D2 判据一刀 | `norms/AGENTS-writing.md:308`–`:310`（§10.1「删掉它之后信息不丢失，则删」，[禁止] 以「显得完整」为由保留） | 遵循 |
| D3 豁免面五项 | `norms/AGENTS-writing.md:316`–`:324`（代码块 / 日志诊断 / RFC2119 对照表 / 引号提及 / 语境实义词，与判据同节） | 遵循 |
| D4 不猎杀修辞 | `norms/AGENTS-writing.md:326`–`:328`（对偶排比等承重修辞不在射程） | 遵循 |
| D5 黑名单落 defaults，规范只立判据 | `norms/AGENTS-writing.md:330`–`:332`（§10.5 指向 defaults，不复制词表正文）；`norms/agents-defaults.yaml` `prose.blacklist` 六词初版（总之 / 综上 / 值得注意的是 / 赋能 / 不难发现 / 众所周知），段注释指向 §十 | 遵循 |
| D6 改名与立法捆绑，一次审计成本 | 单提交 `f457f2d` 同时携带改名（R100）与新节；备选拆双 change 未采用 | 遵循 |
| D7 迁移顺序（台账先入账 → 引用迁移 → 改名 → 常量 → 镜像 → 校验收尾） | `norms/retired-names.yaml:91`（台账行在案）→ 活跃面残留 0（AGENTS.md / README.md / norms / docs / skills / cli 全 grep 零命中）→ `git mv` 保留历史（`git log --follow -- norms/AGENTS-writing.md` 追溯 6 条提交，R100 相似度 83%）→ `skills/_shared/tests/check_norms.py:63` 与 `.opencode` 镜像 L63 常量同步为 `{"AGENTS-writing.md"}` → 全量校验收尾（0 errors / 0 warnings） | 遵循 |
| D8 新节落位末节，不打乱既有锚 | `norms/AGENTS-writing.md:306`（§十 追加于 §九.2 之后为末节，10.1–10.5；既有 §9.1 类自引用未动） | 遵循 |

**Non-Goals 核对**：

- 未新增黑名单自动检查脚本——`skills` / `deploy` 全量检索 `prose` 仅命中 `skills/and-article-validate/engine.py:242` 局部变量（文章校验引擎内部，与本词表无关）；词表消费走 grep 审计 + `and-norm-audit` 语义维度。
- `AGENTS-article.md` 结构禁令未动——`git show f457f2d -- norms/AGENTS-article.md` 仅 3 行（参考规范指针改名 + 元数据 4.0→4.1）。
- 对话语气未 further 细化——新节仅 §十 10.1–10.5，无追加语气细则。

**Proposal 账单复核**：提案声明「8 活文件 13 处引用迁移」，实际 13 = 12 处文档引用（AGENTS.md ×5、article ×1、code ×2、docs ×1、project ×1、writing 自身 ×2）+ `check_norms.py` L63 常量 1 处；与任务 2.x / 5.1 待办清单及台账扫描器迁移前 13 命中一致，无出入。

## 留痕与偏离

- **停止判据**按 `verify-standards.md` §三：仅「引用了具体 `<file>:<lines>` 证据的 CRITICAL」判停。本核对 0 条 CRITICAL，故不停止。
- **工具偏离**：Windows 上 `worktree_branch_changes.py` 以裸名 `openspec` 子进程调用命中 ps1 shim 失败（任务数读成 `total=0` → `verdict=undecidable`）；本步按脚本 `--openspec` 入口显式指向 `D:\Program Files\nodejs\openspec.cmd` 重跑，得 `verdict=complete`（10/10）。属执行机工具解析问题，非 change 状态问题（存量已知偏离，处置同既有报告）。
- **核对只读**：本步未修改任何代码或 change 产物；仅新增本报告。

## 验证执行留痕（步骤 5–11）

档位 `delivery`。目标机 `101`（`192.168.56.101`，机器声明面 `.opencode/machines/active`），部署环境 `test`（`deploy/envs/test.env`），`env: auto`。

| 步 | 动作 | 结局 |
|----|------|------|
| 5 检出 | base clone `~/.andops/repos/andops.git` `fetch origin feature/add-prose-style-norm`（新分支）→ `git worktree add ~/.andops/worktrees/andops/feature/add-prose-style-norm`（HEAD `1998bd0`，状态干净） | 执行（git 归 skill） |
| 6 ensure-ready | `check --json` → `{"overall":"pass"}`（`check --env test --json` 静默无输出——存量缺陷同 `align-language-norm-mechanisms` W3，记账） | 执行 |
| 7a 静态检查 | `test --layer static --env test --branch …` → `shell-syntax` `rc=0`（`unit=andops`），证据落 `latest/checks/shell-syntax.json` | 执行 |
| 7b 单元 | `test --layer unit --app andops`：`pass`（217/217）；`--app cli`：`pass`（100 例：98 过 2 skipped） | 执行 |
| 8 构建/部署 | 入口未暴露 `warm` → 预热「不适用」；`build` → 生产镜像清单为空（零工作负载），幂等成功、零镜像产出；`up` → 幂等确保 ns `andops-feature-add-prose-style-norm` | 执行（零工作负载，无对象） |
| 9 系统内/端到端 | 计划表态段 `systest: not_needed` / `e2e: not_needed`（非空理由：纯规范内容 + 守卫常量变更，无运行时行为与构建产物变化；零工作负载无端到端对象） | 不适用（事前豁免，不产生证据义务） |
| 10 证据 | 目标机产出并回传 `latest/{checks,unit}` + `runs/20261105-164146-7d08779` / `-164219-` / `-164250-`（三 runs 指纹前缀均 `7d08779`）；Job 一次性域由入口用后即清 | 执行 |
| 11 提交推送 | 本报告（补本节）+ 证据提交进分支后再次 `push` | 执行 |

**门禁复核（本机 `worktree_merge_check.py`）**：`allowed=true`、`reasons=[]`、`notes=[]`、`per_layer={unit:pass, systest:skipped, e2e:skipped}`、`per_check={shell-syntax:pass}`、`task_completeness=10/10`、`docs_triad` 四项 ok、`evidence_source` 两份均指向本 change、`plan_source=add-prose-style-norm`。

**指纹一致性**：两份 `summary.json` 与 `latest/checks/shell-syntax.json` 的 `code_fingerprint` 均为 `7d08779695bdb938c31e5f48dc8bc8c4f9a9cd070d4aa981eac65d3d4001c9d0`，与本地代码树一致（证据仅在非证据提交之后产出，`dev-notes/test-reports/` 在指纹排除区内，本节追加与证据提交均不改变指纹）。

**其他记账**：就绪探针 `check --env <env> --json` 静默无输出（存量缺陷，处置同 `align-language-norm-mechanisms` 报告 W3；本次以 `check --json` 取值，未改代码以免证据指纹失效）。任务 3.1 待复跑项已闭环：`git log --follow --oneline -- norms/AGENTS-writing.md` 在提交后追溯 6 条提交（旧路径历史在案）。
