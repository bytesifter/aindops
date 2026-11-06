# 验证报告 add-worktree-audit-skill

- 时间：2026-11-06 21:16:41（验证闭环开始时刻）
- 分支：feature/add-worktree-audit-skill
- 档位（profile）：delivery
- 验证标准版本：2.4（`skills/and-feature-qualify/references/verify-standards.md`）
- 代码指纹：b0c70e52b9c930590479f69890a8a23c327c9471748e742f33fe001df2dd226e（步骤 1 固化 ab35bd5 + 步骤 2 同步主干后定稿；`git ls-tree -r HEAD` 已提交面，剔 `dev-notes/test-reports/` 与 `dev-notes/governance/`）

## 要点（先看这里）

- 本轮验证：**闭环 11 步全绿**——unit × andops 256/256、unit × cli 100 用例（98 过 2 跳过）、systest × andops 18/18、static shell-syntax rc=0、e2e 判定载体（真实现场试运行）pass 且与手工盘点基准一致；一致性核对可复核 CRITICAL 数 0。
- 证据：5 层产出（`latest/unit/andops` + `latest/unit/cli` + `latest/systest/andops` + `latest/checks/shell-syntax.json` + `latest/e2e/`），全部绑定代码指纹 `b0c70e52…`（与本地独立重算一致）。
- 需要你处理 / 异常：无。记账 2 条（ops-skills-manual 未登记新 skill 的 SUGGESTION；e2e 载体现场漂移偏差）+ 遗留候选 2 项（命名段法无机器守卫；base clone refspec 供给），均不阻断。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py`（口径 = 命名 ∪ diff ∪ 工作树未提交 / 未跟踪，source=branch）取到唯一 change `add-worktree-audit-skill`（12/12）；`worktree_merge_check.py --completeness-only` 复判 verdict=complete（「全部任务完成」）。无 incomplete / undecidable，无需人判 |
| 三方案齐备 | R=ok / P=ok / T=ok / 互引=ok | 初判 fail-closed 被拦：requirements 与 proposals 缺失、test-plans 无 R-<n> 引用锚。按补课路径落 `dev-notes/requirements/add-worktree-audit-skill/README.md`（R-1…R-6 清单 + 下游承接项显式「无」）与 `dev-notes/proposals/add-worktree-audit-skill/README.md`（D1-D9 决策摘要，正文含迭代名），test-plans 增补覆盖映射（v1.0 → v1.1，表态段未动）→ `docs_triad` 复判四项全 ok。语义面 AI 判定见「三方案语义对齐结论」：全覆盖，对齐 |
| 本地镜像同步 | 已同步 | 本轮改动命中 `skills/`（8 处 M + 多处新增）；`local_copy_sync.py` 运行结果 `mirrored=0 / removed=0`（source 与 target 两侧本就全等——任务 4.5 已对齐，本轮无后续源改动） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | commit `ab35bd5`（33 文件，+3001/-26；feat: 新增 and-worktree-audit skill 与共享采集价值层扩展，message 主题化）；工作树干净 |
| 2. 同步主干 | 执行 | `git merge master --no-edit`（ort 策略）零冲突合入 master 14 提交（112 文件：4 change 归档收口 add-runner-go-image 等、治理报告 20261106-210207、machine-manage 脚本与 norms 更新）；分支内容 = 最新 master + 本轮改动 |
| 3. 冲突解决 | 不适用 | 合并零冲突：本轮触碰面（skills/_shared 三模块 + 新增 skill / 命令面 / dev-notes / openspec change）与 master 侧改动（machine-manage 脚本、norms、三方案回填、归档）无重叠 |
| 4. 一致性核对 | 执行 | 核对入参重取 `[add-worktree-audit-skill]`（source=branch，12/12）。openspec spec-driven：specs=skipped → 三项 coverage 检查不适用；Task Completion 12/12 + Design Adherence D1-D9 抽查全过（无 sqlite 直连 / API 契约面 `worktree_inventory.py:115,154` / 双模块 undecidable 存疑态 / git 全 `-C`）+ Code Pattern Consistency 同构。报告 `consistency-report.md`：**可复核 CRITICAL 数 0**，SUGGESTION 1 条（ops-skills-manual.md:10-17 未登记新 skill，带位置证据记账继续） |
| 5. 推送 | 执行 | `git push -u origin feature/add-worktree-audit-skill` 成功（Gitee new branch，upstream 已设）；推送面 = ab35bd5 + merge commit |
| 6. 检出 | 执行 | 目标机 115（`.opencode/machines/115.env`：HOST=192.168.31.115，活跃环境 test）：base clone `~/.andops/repos/andops.git` fetch（注意：该 bare 仓库 `remote.origin.fetch` 配置为空，需显式 refspec `'+refs/heads/*:refs/remotes/origin/*'` 全量拉取）→ `git worktree add -b feature/add-worktree-audit-skill ~/.andops/worktrees/andops/feature/add-worktree-audit-skill origin/feature/add-worktree-audit-skill`；HEAD=08c05f6（merge commit，与推送面一致） |
| 7. 单元测试 | 执行（pass） | G0 就绪门 `check --json` = `{"overall":"pass"}`；unit × andops **pass**（Job andops-unit-andops-1793971589）；unit × cli **pass**（Job andops-unit-cli-1793971603，回归锁）；证据落 `latest/unit/andops` 与 `latest/unit/cli` |
| 8. 构建/部署 | 执行 | build 幂等成功（零工作负载项目，零镜像产出）；up 幂等确保 ns `andops-feature-add-worktree-audit-skill` |
| 9. 系统内 / 端到端 | 执行（systest pass；e2e 见偏差记账） | static shell-syntax **rc=0**（证据 `latest/checks/shell-syntax.json`）；systest × andops **pass**（Job andops-systest-andops-1793971650，全量共享套件回归 + 守卫 + 镜像一致性）；e2e 判定载体 = 4.2 真实现场试运行（计划 §覆盖取舍），summary.json 由 qualify 派生（步骤 10） |
| 10. 证据 | 执行 | 目标机证据回传本地 `latest/`（scp 整目录，[禁止] 手写——全部由入口 evidence_emit 产出）：`unit/andops`（pass 256/256）+ `unit/cli`（pass 100 用例：98 过 2 跳过 0 败）+ `systest/andops`（pass 18/18）+ `checks/shell-syntax.json`（rc=0）。4 份证据 `code_fingerprint` 全部 = `b0c70e52…`，与本地独立重算值一致（同一棵树，`dev-notes/test-reports/` 在指纹排除面）。e2e 证据由 qualify 依试运行结果派生（`latest/e2e/` summary.json + report.md，counts=null 契约形态，指纹绑当前树） |
| 11. 提交并推送 | 执行 | commit `4d0403d`（11 文件：latest/ 证据 10 件 + 双报告）→ push 成功（08c05f6..4d0403d）；工作树干净，分支与 origin 同步。本行结局为提交后回填（自指步），指纹不变（`dev-notes/test-reports/` 在排除面），证据仍有效 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 9 e2e | e2e 判定载体的现场漂移：试运行（2026-11-06 日间）时刻 master 尚未收口 `add-runner-go-image` 等 4 change（当时为 A 档未合并现场）；步骤 2 同步主干后它们已归档并入 master——现在复跑价值榜判定会不同（A 档现场减少）。测试计划 §覆盖取舍已绑定试运行时刻快照为判定基准，判定本体「与同日手工盘点基准一致」不受漂移影响（基准同为试运行时刻快照）；时效语义由 skill 报告自身的 master tip 指纹记因（audit-standards §八）承载 | 计划表态依据（e2e needed 理由段）+ 偏差为既有快照语义设计所覆盖，非计划缺口 |
| 步骤 6 | 目标机 base clone 的 `remote.origin.fetch` 配置为空，常规 fetch 不拉分支 ref（仅 FETCH_HEAD）；检出需显式 refspec 全量拉取后 `-b` 建跟踪分支 | 目标机既有配置事实（与本地无关），不改变检出结果（HEAD=08c05f6 与推送面一致）；建议 and-machine-manage 供给面在 base clone 初始化时补 refspec（候选遗留，未立项） |

**遗留记账（非偏差）**：一致性核对 SUGGESTION 1 条（`ops-skills-manual.md:10-17` 未登记新 skill，见 `consistency-report.md`）；候选遗留发现「命名段法无机器守卫」（4.2 审计产出，未立项）。

## 三方案语义对齐结论（AI 判定）

| change | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|--------|----------------------------------------------|------|------|
| add-worktree-audit-skill | 全覆盖 | 对齐 | R-1 → D1/D2/D6/D7/D9（独立只读 skill、命名、锚定对象、master 入口、标准随包）→ systest 四面守卫零命中 + openspec validate --strict + e2e 真实现场运行（入口纪律生效）；R-2 → D3（可选键扩展）→ unit `test_worktree_value_fields.py` 12 用例 + 基线 230 零回归；R-3 → D4（双判据核销 / 镜像四态）→ unit 10+11 用例（存疑反向断言）+ e2e 核销命中与零漏报红线；R-4 → D4 实施约束（口径抽层薄壳）→ unit 既有 branch_changes / inventory 用例零回归；R-5 → D5/D8/D9（三层合成、处置分类、报告口径）→ e2e 报告四块结构 + tip 指纹记因 + 手工基准一致；R-6 → 实施约束（副本自举）→ systest `check_skill_copy_sync.py` 退出 0 + SHA256 全等。无缺口 |

## 图例

- 短把手：<feature> = 当前分支承载的 change 名（与 `dev-notes/test-reports/<feature>/` 同名）。
