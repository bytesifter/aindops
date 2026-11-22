# 验证报告 feature/docs-restructure

- 时间：2026-11-22 18:15
- 分支：feature/docs-restructure
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.9
- 代码指纹：f28af3c824de17d48b0de5d8dd26df7991726993b6b32f4ec307cbe0f7976a6d

## 要点（先看这里）

- 本轮验证：全链绿，11 步全执行、无阻塞；机械门禁 `allowed=true`（reasons 空）；三 change（A/B/C）工件与实现一致。
- 证据：3 类产出（unit 2 单位 pass、static 1 pass；systest / e2e 按计划表态 `not_needed`）；另有本报告、一致性核对报告、三份内容面审计报告。
- 需要你处理 / 异常：首轮 unit/andops 1 例红（测试内写死的旧文档路径随迁移失效），修复后复跑转绿；另有两项待登记（见「实施发现」）。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `adopt-ring-three-parts` 11/11、`converge-docs-taxonomy` 25/25（含迁移后 5.3）、`add-product-philosophy` 12/12；`openspec validate --strict` 三件均 valid（skip_specs 零 delta） |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值全 ok；语义对齐见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明 / not_declared | 纯文档白名单 = `docs/` `articles/` `dev-notes/`；本轮 diff 含 `norms/`、`cli/`、`skills/`、`openspec/`，不满足白名单，照旧从严（迭代 README「说明」） |
| 本地镜像同步 | 已同步 | 本轮触及 `skills/`（测试路径修复）：`local_copy_sync.py` mirrored=1 → `.dsh/skills`；末次内容提交后 `check_skill_copy_sync.py` 0 处不一致 |
| 环境快照 | 101（解析自 `.dsh/machines/active`） | 目标机 `192.168.56.101`（`.dsh/machines/101.env`）；`env: auto`（`.dsh/andops.yaml`）；解析时间 2026-11-22 18:15 |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items=[]`、`exempted_changes=[]` |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | `8ae130a3`（主体）→ `10fefc7a`（一致性报告）→ `09e7cc23`（测试路径修复）→ `f4482c30`（C 实例表）；工作区干净 |
| 2. 同步主干 | 执行 | `git merge master --no-edit`：仅台账投影 3 文件，无冲突（`748e768a`） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；三 change 工件与实现逐条对照一致；明细落 `consistency-report.md` |
| 5. 推送 | 执行 | `origin/feature/docs-restructure` 推送成功（10fefc7a..09e7cc23..f4482c30） |
| 6. 检出 | 执行 | 目标机 base clone fetch + `git worktree add /root/.andops/worktrees/andops/feature/docs-restructure` @ `09e7cc23`，后随分支快进至 `f4482c30` |
| 7. 单元测试 | 执行 | ensure-ready：`check --json` = `pass`；`test --layer unit --async` 双 Job：andops 669/669 pass、cli 115 pass + 2 skipped；首轮 andops 1 例红已修复复跑（见偏差记账） |
| 8. 构建/部署 | 执行 | `check` pass；共享 runner ns `andops-feature-docs-restructure` 由 `test --async` 建为执行载体；`build` 零镜像清单无对象 |
| 9. 系统内 / 端到端 | 不适用 | 测试计划 `systest` / `e2e` 均 `not_needed`（理由非空：无服务 / 部署面变化） |
| 10. 证据 | 执行 | `latest/unit/{andops,cli}/summary.json`（status=pass、指纹 `f28af3c8`）+ `latest/checks/shell-syntax.json`（rc=0）+ `runs/` 归档回传（集合相等 8=8、逐件 sha256 全等） |
| 11. 提交并推送 | 执行 | 证据 + 本报告随分支提交后再次 push |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 首轮 unit/andops | 1 例红：`test_session_ops_wiring::test_docs_reclaim_projection_matches_contract` 读旧路径 `docs/architecture/contracts/reclaim.md`（FileNotFoundError）——本轮契约族迁移后测试内写死路径未同步 | verify-standards §三「失败即停」→ 修复路径（B 增任务 5.3）+ `local_copy_sync` + 复跑取证；fail-to-fix 留痕，非豁免 |
| 步骤 8 | 未显式驱动 `build` / `up`：零镜像清单无 build 对象；共享 runner ns 由 `test --async` 建为执行载体（unit/static 均在该 ns 完成） | verify-standards §四 三态「不适用 = 无内容」；载体已实际供给，证据完整 |
| 证据回传 | `runs/` 经 scp 回传本地，集合相等 8=8、逐件 sha256 全等（8/8） | verify-standards §二 门 11「集合相等 + blob 比对」 |
| C 表时点 | `lifecycle.json` 于证据回传前预写、回传后随报告一并提交；行内 evidence 为该时刻事实 | lifecycle-object-contract §四（qualify 创建 / 更新 C 表） |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.22-docs-restructure | R-1→D1、R-2→D2/D3、R-3→D8、R-4→D2/D7、R-5→D4/D6、R-6→D5/通过标准 | 对齐 | needed 层（unit）通过标准 = checker rc=0 + summaries pass，已兑现；静态检查 `shell-syntax` 声明义务亦 pass |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.22-docs-restructure | mixed（design + norm） | `and-design-audit` + `and-norm-audit` | pass（findings 记账并给去向；确定性 `check_norms.py .` errors=0 / warnings=0） | `dev-notes/analysis/20261122-ring-three-parts-audit/report.md`、`dev-notes/analysis/20261122-docs-taxonomy-audit/report.md`、`dev-notes/analysis/20261122-product-philosophy-audit/report.md` |
| 2026.11.22-docs-restructure | code | 不适用（无 audit 面） | — | — |

- design 面：三份审计覆盖 system-model / charter / docs 全量三关与概念文档三关，0 条本轮新增不合规；存量待裁项（charter 类型、concepts 已建、windows host 标签）均在报告内给去向。
- norm 面：`AGENTS-docs` 改动（reference 落点 + 契约落点）八维复核通过（docs-taxonomy-audit §二）；确定性检查器 rc=0。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记 | F | `check_docs.py` 的 `DOC_TYPES` 六类硬编码与 `docs/README` 分组行耦合（新增 concepts 行未被断言覆盖，分组演进需同步 checker） | 拟立 `generalize-docs-type-assertion`（与 F-146 同族：断言硬编码声明位） |
| 待登记 | F | `windows-frontdoor` 为 host 标签非实际主机名，`dev-notes/host/` 目录名待收敛 | 交 master 侧登记（低优先；随下次接触该机器裁决） |
| 待登记 | D | `charter` 是否为 `AGENTS-docs` §1.3 独立文档类型需人裁（现 `docs/README` §5 标「待裁决」） | 交 master 侧裁决后同步 §1.3 与 `docs/README` |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | — | — | — | summary 未含 elapsed 字段（submit_at=null） |
| systest | — | — | — | — |
| static | — | — | — | — |
| e2e | — | — | — | — |

## 评估器结论

`and-feature-assess`：机械 findings=[]，语义 findings 5 项全 pass（triad_chain / evidence_shape / task_judgment / content_face / waiver）→ `recommended_disposition=allow`；引擎复跑 `allowed=true`（reasons 空）；本 skill 结合安全红线（非 master 入口、无绕过直连、无回收动作）自行计算 `allowed=true` 并留痕。

**最后更新**：2026-11-22
**版本**：0.1
