# 验证报告 naming-term-convergence

- 迭代：`dev-notes/feature/2026.12.09-naming-term-convergence/`
- 分支：`feature/naming-term-convergence`
- 档位（profile）：`delivery`
- 承载 change：`disambiguate-carrier-term`（23/23）· `decouple-article-thesis-wording`（9/9）· `add-repo-pin-declaration-clause`（11/11）
- 代码指纹：`be2d1ca87c44f1bca22a5f26b5d5b406aa2cbba4`（证据 `code_fingerprint` = `e9b8e8c5f18497d6…`，门禁按前 7 位对拍通过）
- 入口指纹：`branch=feature/naming-term-convergence` / `worktree=naming-term-convergence` / `host=LAPTOP-54A5IK37` / `session=N/A（宿主不支持会话映射）`
- 目标机：`115`（`HOST=10.126.126.1`，`SSH_USER=root`）；部署环境：`test`
- 日期：2026-12-09

## 要点（先看这里）

- **准出成立**：合并门禁 `allowed: true`、`reasons: []`；三层证据齐备（unit / systest / e2e 全 `pass`）+ 静态检查 `shell-syntax` `pass`。
- **评估器**：`aind-feature-assess` → `recommended_disposition: allow`；3 条 `machine_pinning` 为 **advisory warning**（非阻断）。
- **主干已同步**：feature 分支已合入 `origin/master`（merge `be2d1ca8`，与 master 侧改动文件交集为 **0**，零冲突）。
- **一处偏差**：内容面语义审计（norm / design / implementation 三个 audit skill）**本轮未跑**，仅机械面已绿；原因与待补口径见「偏差记账」。
- **一处环境事实**：本机无 bash（WSL 无发行版），全链验证改为在目标机 115 上经入口执行（符合「入口目标机本地执行」的部署域约定）。

## 门禁判定

| 门 | 判定 | 依据 |
|---|---|---|
| 执行入口 | 通过 | `worktree_ops_gate.py` → `allowed: true`（非 master、当前会话 worktree） |
| 改动门槛 | 通过 | 97 文件改动（规范 / 契约 / skill / 文档 / 台账），非空跑；工作区 `--porcelain` 已清空 |
| 迭代 ↔ change 双向一致 | 通过 | `iteration_binding: ok`；三 change 全声明于页脚 `**change 清单**`，无孤儿 / 无未声明 |
| 三件套齐备与对齐 | 通过 | `docs_triad`：requirements / design / test-plan / cross_refs 全 `ok`；表态段三行合法（unit / systest / e2e 均 `needed`，人确认 2026-12-09） |
| C 实例表 | 通过 | `lifecycle_instance: ok` |
| 证据 | 通过 | `per_layer`：unit / systest / e2e 全 `pass`；`per_check`：`shell-syntax` `pass` |

## 验证闭环步骤

| 步 | 动作 | 结果 |
|---|---|---|
| 1 | 固化提交 | `23cb9446`（本轮全部改动）+ `5198deb0`（分层表态与 C 实例表） |
| 2 | 同步主干 | `git merge origin/master` → `be2d1ca8`，与 master 侧改动文件交集 0，零冲突 |
| 3 | 推送分支 | `origin/feature/naming-term-convergence`（5198deb0…be2d1ca8） |
| 4 | 供给目标机工作树 | `115`：bare fetch → `git worktree add ~/.aindops/worktrees/andops/feature/naming-term-convergence feature/naming-term-convergence`（HEAD `be2d1ca8`，工作区干净） |
| 5 | ensure-ready | `deploy.sh check --json` → `{"overall":"pass"}` |
| 6 | `test --layer unit` | `unit/aindops` pass · `unit/cli` pass（证据 `latest/unit/*`） |
| 7 | `test --layer static` | `static/shell-syntax` rc=0（证据 `latest/checks/shell-syntax.json`） |
| 8 | `build` | 零工作负载项目：生产镜像清单为空，幂等成功、零镜像产出 |
| 9 | `up` | 幂等确保 ns `aindops-feature-naming-term-convergence`（零工作负载） |
| 10 | `test --layer systest` | `systest/aindops` pass（证据 `latest/systest/aindops`） |
| 11 | `test --layer e2e` | 全动词演练 `build→up→check→smoke→recycle×2→entry-contract`，`E2E_RC=0`（证据 `latest/e2e`） |
| 12 | 证据回传 | 9 件（`latest/{unit,systest,e2e,checks}`）回传本地迭代目录 |
| 13 | 门禁复跑 | `allowed: true`、`reasons: []` |
| 14 | 评估器 | `aind-feature-assess --dir <wt> --ref HEAD --profile delivery` → `allow` |

## 偏差记账

| 偏差 | 实质 | 处置 |
|---|---|---|
| 本机无 bash（WSL 无发行版） | 入口 `deploy.sh` 无法在本机执行，验证链改在目标机 115 上执行 | 已按部署域约定改由目标机本地执行，链内各步证据齐备；不构成本轮功能缺陷，记环境事实 |
| 内容面语义审计未跑 | 迭代页脚 `**内容面** = mixed`；按 `closeout-orchestration.md` §三，本轮改动命中 norm 面（`norms/**`）与 design 面（`docs/architecture/system-model.md`）与 code 面（`skills/_shared/**` 标识符） | **机械面已绿**：`check_norms` errors 0 / `check_core_snapshot` 19 件对拍 / `check_skill_copy_sync` 0 不一致 / `check_skill_contracts` 仅既有 2 处 `roadmap` 旧名 / 889 pytest passed。**语义面（`aind-norm-audit` / `aind-design-audit` / `aind-implementation-audit`）本轮未执行**；诚实标记为待补，交 admit 阶段按需补跑或由人裁决豁免 |
| `machine_pinning` 3 条 advisory | `openspec/changes/add-repo-pin-declaration-clause/design.md:7`、`:98`、`tasks.md:8` 提及机器取值形态 | 非阻断（`dated=False` = 非历史事实型，advisory）；已在「实施发现」列出入台账候选 |
| 版本号二次自增 | 6 个文件在同一轮内被手工与批量两次 bump | 副作用仅修订号偏大，无门禁依赖单调性，不回改 |

## 三件套语义对齐结论（AI 判定）

- **requirements ↔ change**：R-1…R-8 与三 change 的 What Changes 一一对应，R 归属可追溯（R-1…4/R-8 → 词表收敛；R-5 → 文章条款；R-6/R-7 → 全文级声明）；每条有可观察判据。
- **design ↔ change**：D1…D10 覆盖三个 change 的决策与备选否决；D6 为**实施期修正版**（原「33 处」前提被推翻，改「术语面全覆盖 + 契约冻结例外」），与 tasks 7.2 已同步。
- **test-plan ↔ 证据**：表态三层 `needed` 与实跑三层证据一致；通过标准中的六检查器逐条与非 sark 机械面复跑结果一致。
- 结论：**三件套与实现语义对齐，无矛盾**。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|---|---|---|---|---|
| 2026.12.09-naming-term-convergence | mixed → norm 面 | `aind-norm-audit` | **未跑**（机械面 `check_norms` errors 0；语义面待补） | 无 |
| 2026.12.09-naming-term-convergence | mixed → design 面 | `aind-design-audit` | **未跑**（`docs/architecture/system-model.md` §7 有改动） | 无 |
| 2026.12.09-naming-term-convergence | mixed → code 面 | `aind-implementation-audit` | **未跑**（`skills/_shared/**.py` 标识符重命名，行为不变；889 pytest 已绿） | 无 |

> 按 `AGENTS-writing.md` §11.2 与本报告「偏差记账」，三面语义审计的缺位已如实记账，[禁止] 视为「已审计」。

## 实施发现 + 去向 / 待登记清单

| # | 发现 | 去向 |
|---|---|---|
| 1 | `machine_pinning` advisory 3 条（change C 的 design/tasks 出现机器取值形态） | 建议登记 F 类（chg 工件机器取值口径），或按 §九 豁免口径判为合规定位 |
| 2 | `articles/testing-lead-test-layers.md:9`「题眼」为普通中文用法，非机制残留 | 不登记（判定留痕于 change B 验收证据 §三） |
| 3 | 契约冻结串 21 处（小节名 / 列名 / 诊断串）无法收敛 | 不登记（§11.2 冻结，已在 change A design D6 记明） |
| 4 | `covers` 行号区间精确语法未定 | 不登记（change C Open Question，待真实样本） |
| 5 | 本机 bash 缺失导致验证须转目标机 | 建议登记 F 类（开发机入口可执行性），影响跨轮准出效率 |

## 三件套内容指纹（供 admit 语义复判承继）

| 文件 | SHA256 |
|---|---|
| `requirements.md` | `5c691ca33278498b0152878897d0df934ba34e0dd171de400641e2bf393fba2c` |
| `design.md` | `1f95b9b795e331e4c6029b2868106179b91062e61625ee68b830b24c69ceca8a` |
| `test-plan.md` | `c66be772926a2536e464a7e25db0786c5a5c2d2b14ec96108c5ca516f8b9d74a` |

> 承继口径（模板 §102-110）：admit 重算同三文件指纹，相等 → 记 `inherited`（承继准出结论，仅复核机械面）；不等（删 / 改文档）→ 照旧全量复判。

**最后更新**：2026-12-09
**版本**：0.1
