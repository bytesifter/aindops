# 验证报告 feature/skill-input-hardening

- 时间：2026-11-21 10:16:00
- 分支：feature/skill-input-hardening
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.9
- 代码指纹：7a2078e0c49f6671b8495fa6092b163eeb5e2f4d7520b71b4ee41c444aa37922

## 要点（先看这里）

- 本轮验证：全链绿（门禁 5 项过、闭环 11 步无阻塞、e2e 按计划表态 `not_needed`）；`worktree_merge_check --profile delivery` 输出 `allowed=true`。
- 证据：3 层产出 + 1 静态检查（unit 2 单位 606+117 例、systest 29 套件、static shell-syntax rc=0；第二轮运行对齐最终树指纹；e2e 不产生义务）。
- 需要你处理 / 异常：host 域 A/B 仍待裁决（当前按 B 档落地）；台账 6 行承接项待 admit 归档时关闭；另有 3 条实施发现待登记（见「偏差记账」实施发现行）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（6/6） | 携带集 = 6 个 change，全部 `complete`；伪条目 `skill-input-hardening` 经人判为非 change（F-78 形态），排除（`verify-standards.md` §三 第 3 门） |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 ok；补建三件套后 `cross_refs` 由 broken 转 ok（test-plan 以 R-1..R-6 引用需求项） |
| 形态声明 / 复核结果 | 未声明（非纯文档迭代） | 引擎 `pure_doc` = `declared: null` / `review: not_declared`；本轮含代码与配置改动，不适用纯文档豁免 |
| 本地镜像同步 | 已同步 | 本轮命中 `skills/`；`local_copy_sync.py` 多轮执行，末次 `check_skill_copy_sync` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`，解析时间 2026-11-21 10:05） | `norms/AGENTS-deploy.md` §九 机器指针格式；`HOST=192.168.56.101` 可达（SSH 实测） |
| 机器名硬编码自查 | 命中 1 条（0 条 dated） | 引擎 `machine_pinning`：`align-skill-entry-anchors/proposal.md:5`（advisory 非阻断，判据 §九 三态） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 6 个实施提交（`36393d5c` / `a95b6235` / `6a0242b5` / `6c1f3e05` / `05b36124` / `cf685692`）+ 三件套提交 `c5c052a5` |
| 2. 同步主干 | 执行 | `git merge master --no-edit` → `Already up to date`（`HEAD..origin/master` 领先 0） |
| 3. 冲突解决 | 不适用 | 无冲突（主干未前进） |
| 4. 一致性核对 | 执行 | 可复核 **CRITICAL 0**；明细见 `consistency-report.md`（`openspec doctor` rc=0 + 6/6 validate） |
| 5. 推送 | 执行 | `git push -u origin feature/skill-input-hardening` 成功（新分支） |
| 6. 检出 | 执行 | 目标机 base clone 已存在 → `fetch` → `git worktree add ~/.andops/worktrees/andops/feature/skill-input-hardening`（@ `c5c052a5`） |
| 7. 单元测试 | 执行 | 第二轮（最终树）：`unit --app andops` pass（606/606，30s）；`--app cli` pass（117 例 / 115 pass / 2 skip，46s）。第一轮（`033caae`，33s / 50s）因证据指纹随 lifecycle 入库变化而重跑，见偏差记账 |
| 8. 构建/部署 | 不适用 | 零工作负载（生产镜像清单为空，`build` 不产出镜像）；unit 载体为 shared-runner，无需应用级 `up` |
| 9. 系统内 / 端到端 | 执行 / 不适用 | 第二轮 `systest --app andops` pass（29/29 套件，27s；第一轮 23s）；`e2e` 按计划表态 `not_needed`（理由见 `test-plan.md`） |
| 10. 证据 | 执行 | `latest/{unit/andops,unit/cli,systest/andops,checks/shell-syntax.json}` + `runs/` 11 件；回传验收三项见下 |
| 11. 提交并推送 | 执行 | 验证产物随分支提交后再推（本报告 + 证据 + `lifecycle.json`） |

### 步骤 10 回传验收明细（`verify-standards.md` §7.1 三项）

| 项 | 判据 | 结果 |
|----|------|------|
| ① 文件名集合相等 | 目标机 `runs/` 与迭代 `runs/` 无差集 | **通过**：含两轮共 22 件（每轮 11 件），两轮均逐件对齐 |
| ② 逐件 blob 相等 | 两侧逐件 sha256 比对 | **通过**：第一轮 11/11、第二轮 11/11 相同（sha256 全等） |
| ③ 目标机工作树为空 | `git status --porcelain -uall` 输出为空 | **通过**：还原 `cli/dist`（unit/cli 测试期 `tsc` 重建）+ 移除证据目录后输出为空 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 30 / 46（第二轮 andops / cli；第一轮 33 / 50） | — | — | 无 |
| systest | 27（第二轮；第一轮 23） | 240（`deploy.stage_target_seconds`） | -90.4% | 无（远低于目标） |
| static | —（同步执行，无 timing 字段） | — | — | 无 |
| e2e | —（`not_needed`，不产生证据义务） | — | — | 无 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 第 3 门 change 完整性 | 携带集出现伪条目 `skill-input-hardening`（分支名 = feat_dir，total=0，`undecidable`） | 人判排除：`openspec/changes/` 无该目录 ⇒ 非 change；该形态为台账 F-78（未修）。`verify-standards.md` §三 第 3 门「undecidable 交人判」 |
| 第 5 门 三件套 | 首跑缺 requirements / design / test-plan；补齐后互引一度 broken | 按 `reasons` 补课路径建三件套 + test-plan 加 R-1..R-6 引用；复跑 `docs_triad` 全 ok |
| 步骤 8 构建/部署 | 未执行 `build` / `up` | 零工作负载（`deploy/project.yaml` 空镜像清单）+ unit 载体 shared-runner 不需要应用镜像；属「不适用」非阻塞（`verify-standards.md` §四 三态表） |
| 步骤 9 e2e | 未执行 | 计划表态 `not_needed` + 非空理由（零工作负载，唯一 e2e 对象是部署域全动词链，其契约组已在 systest 覆盖）；显式豁免不产生证据义务（`AGENTS-test.md` §1.3） |
| 机器名自查 | `align-skill-entry-anchors/proposal.md:5` 命中 `machine_pinning`（advisory） | `AGENTS-deploy.md` §九 三态口径；`and-feature-assess` 结论 `recommended_disposition=allow`（findings 1 条 warning） |
| 实施发现 #1 | 本机 `bash` 解析到 WSL 存根、`.dsh/` 无 `exec-env.local.env` 声明 `POSIX_SHELL`；本轮部署契约测试须显式用 Git Bash 路径才可跑 | 去向：`暂缓（下次 and-localenv-clean/migrate 或本机执行环境声明轮）`；判据 `base-definition.md` §六/§七 |
| 实施发现 #2 | `sweep_orphans` 只清一次性域、不删 Job 本体（F-60 的放大源，change 4 有意未扩面） | 去向：建议新登记（承接 change `refuse-duplicate-job-handle` 后续轮 / 或单独项），由 master 侧 `and-workitem-register` 落库 |
| 实施发现 #3 | `cli/dist` 入库但 `tsc` 仅在测试期重建：基线 `dist` 相对本轮 TS 改动是陈旧的（测试期重建后目标机工作树不洁净，已还原） | 去向：`暂缓（下次 cli 发布/构建口径变更时裁决：是否把 dist 重建纳入提交或移出入库）` |
| 证据指纹自指 | 首次证据（`033caae`）在提交 `lifecycle.json` 后过期：指纹按 `git ls-tree HEAD` 计算，排除段只含 `test-reports` / `governance` / `archive` / `docs` / `articles`，**不含 `lifecycle.json`** → 提交 C 表即改变指纹 | 处置：冻结 `lifecycle.json`（保留第 1 轮真实句柄）→ 第二轮运行对齐最终指纹 `7a2078e` → 仅更新被排除面（`test-reports/`）的报告与证据；`verify-standards.md` §七「改任一字即失效重跑」的`重跑即愈`路径。去向：F-93 同源缺口（迭代生命周期是否入指纹排除面）建议新登记，由 master 侧 `and-workitem-register` 落库 |
| BOM 风险 | 实施期用 PowerShell 写回曾引入 UTF-8 BOM，致 `check_norms` 语义误判；已全部去 BOM 并复核 | 去向：支持台账 F-97（受管文件 BOM 守卫）的必要性；本轮不新增守卫（不预支 F-97） |
| host 域 A/B | 权威表按 **B 档**落地（design D4 明写的未裁决回退） | 去向：待你裁决；若选 A 须改表 + 补例外条款并保持单一权威 |

### 台账参与（承接本迭代的行，`verify-standards.md` §九）

| 台账行 | 承接 | 本轮进展 | 处置 |
|--------|------|---------|------|
| F-117 | `make-skill-inputs-executable` | 完成（11/11） | 待 `and-feature-admit` 归档时按承接反查关闭 |
| D-24 | `scope-and-shard-inventory-output` | 完成（14/14） | 同上 |
| F-107 | `align-skill-entry-anchors` | 完成（11/11） | 同上 |
| F-91 | `fix-check-json-arg-position` | 完成（5/5） | 同上 |
| F-60 | `refuse-duplicate-job-handle` | 完成（10/10） | 同上 |
| F-39 | `harden-declaration-face-uniqueness` | 完成（11/11） | 同上 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.20-skill-input-hardening | R-1…R-6 全部映射到 D1…D6，并由 unit/systest/static 的通过标准承接；R-3/R-4 同时有源码形态断言与实跑证据 | 对齐 | 需求条目、技术决策与分层通过标准三方逐项可追（见 `requirements.md` 判据摘要 / `design.md` 决策摘要 / `test-plan.md` 覆盖映射） |

## 内容面审计

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | 增量面审计（8 检查器 + 本轮改动文件语义复核） | pass（0 CRITICAL / 0 WARNING / 1 SUGGESTION） | `test-reports/norm-audit.md` |
| design | 不适用 | 无对象 | 本轮未改 `docs/` 设计文档体系；迭代方案由 `dev-notes/feature/.../design.md` 承载 |
| article | 不适用 | 无对象 | 本轮无 `articles/` 改动 |
| code | 不适用（无 audit 面） | — | `closeout-orchestration.md` §三 |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.20-skill-input-hardening/`；<change> = 该分支携带的 6 个 openspec change。
