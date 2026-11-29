# 验证报告 norm-gate-hygiene

- 时间：2026-11-29 18:40:00
- 分支：feature/norm-gate-hygiene
- 受众面：人读面 = 要点 + 各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：2f2973c01dae6ecc48bf765df40c2b8e0360e37b321d0b981ebc9cc0659b6452

## 要点（先看这里）

- 本轮验证：11 步全执行、无阻塞；unit / systest / e2e 三层全 pass（目标机 115，ns `andops-feature-norm-gate-hygiene`）。
- 证据：4 份 `summary.json`（unit 2 单位 810 + 122 例、systest 29 套件、e2e 1 例）+ 静态检查 1 份（`shell-syntax` rc=0），指纹全为 `2f2973c0`；回传 21 件且两侧同 commit、抽样 blob 相等。
- 需要你处理 / 异常：无阻断；1 条 WARNING（台账 F-123 口径 56→50 处）与 1 条 SUGGESTION 已记账并给去向。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 引擎 `worktree_branch_changes.py`：4 change 全 complete（10 / 9 / 10 / 16 任务全勾） |
| 迭代解析 / 三件套齐备 | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 引擎 `docs_triad` 机械值；语义结论见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明（页脚无 `**形态**：纯文档`） | 引擎 `pure_doc.declared` 为空 → 按从严，三件套照旧 |
| 本地镜像同步 | 已同步（`mirrored=0`，末次同步无差异） | 本轮触及 `skills/`；同步后 `check_skill_copy_sync` rc=0 |
| 环境快照 | 115（解析自 `.dsh/machines/active`，2026-11-29 18:20） | `norms/flow/AGENTS-deploy.md` §九 机器指针；`HOST=10.126.126.1` |
| 机器名硬编码自查 | 无命中 | 引擎 `machine_pinning.items=[]`、`exempted_changes=[]`（advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 既有 6 笔开发提交 + `0209794e`（C 表）/ `7d0ec7ca`（一致性核对）；本树工作区干净 |
| 2. 同步主干 | 执行 | `git merge origin/master --no-edit` → 合并提交 `a2c60288`（ort，零冲突） |
| 3. 冲突解决 | 不适用 | 合并无冲突（master 侧 10 笔均为台账 / 派发 / 分析面） |
| 4. 一致性核对 | 执行 | **可复核 CRITICAL 数：0**；明细落 `test-reports/consistency-report.md` §12 |
| 5. 推送 | 执行 | `a2c60288` 推 `origin/feature/norm-gate-hygiene`（先推后拉，供目标机 fetch） |
| 6. 检出 | 执行 | 目标机 base clone fetch → `git worktree add /root/.andops/worktrees/andops/feature/norm-gate-hygiene`；HEAD `a2c60288` |
| 7. 单元测试 | 执行 | `check --env test --json` = `overall=pass`；`test --layer unit`：andops 810 例 pass（24s）、cli 122 例（120 pass / 2 skip，22s） |
| 8. 构建/部署 | 执行 | `build` 零镜像产出（零工作负载，幂等成功）；`up` 幂等确保 ns `andops-feature-norm-gate-hygiene` |
| 9. 系统内 / 端到端 | 执行 | `test --layer systest`：andops 29 套件 pass（16s，workers=1）；`test --layer e2e`：build→up→check→smoke→recycle×2 + 入口契约校验，1 例 pass；`test --layer static`：`shell-syntax` rc=0（unit=andops） |
| 10. 证据 | 执行 | 4 份 `summary.json` + 4 份 `report.md` + runs 12 件 + static `shell-syntax.json`（共 21 件）；回传与一致性核对报告落迭代内 |
| 11. 提交并推送 | 执行 | 目标机提交 `bf5080d1` 并推送；本树 ff 拉取至 `bf5080d1`；报告与 C 表随后续提交 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 一致性核对 | 台账 F-123 行记「28 份 / 56 处」畸变，实测「25 份 / 50 处」 | 无位置证据的 WARNING → 记账继续（`verify-standards.md` §八「记账 + 继续」）；去向 = `and-workitem-register` 更正行内口径 |
| 步骤 7（unit/cli） | 2 例 skipped（非 failed） | 证据 `status=pass`、`counts.skipped=2`；skip 非失败，不改变判定 |
| 步骤 8（build） | 零镜像产出 | 零工作负载项目声明（`deploy/README.md` 入口契约）；非失败 |
| 步骤 9（e2e） | e2e 末步 `recycle` 回收了本 ns（两次幂等重入） | e2e 语义为「部署域全动词演练」，回收属演练预期；证据已先于回收落盘 |
| 本轮 diff（`add-eol-policy`） | 存量检出仍 `w/crlf`（`i/crlf=0`） | apply 期已记账：`eol=lf` 只在下一次检出生效；见 `consistency-report.md` §4 |
| 首轮 assess | `recommended_disposition=block`：声明了静态检查 `shell-syntax` 但无证据 | 声明义务未兑现 → 补跑 `test --layer static`（rc=0）后复评，非豁免；判据 `gate-rubric.md` §三 证据兑现 |
| 推后回传 | 目标机 `git status --porcelain -uall` = 0 行（证据全入提交） | §7.1 回传验收第 ③ 项判据；两侧同 commit 且 4 件抽样 blob 相等 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.29-norm-gate-hygiene | R-1→D1→unit 通过标准；R-2/R-3→D2/D3→unit；R-4/R-5→D4→unit；R-6/R-7→D5/D6→unit + 静态面 | 对齐 | 7 条 R 项均在 `design.md` 有对应决策（D1..D6 全覆盖），三层 needed 的通过标准在 `test-plan.md` 逐层可判定 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.29-norm-gate-hygiene | norm | `and-norm-audit`（本轮改动面作用域） | pass（findings 0） | 本报告本节 + `consistency-report.md` §11 |
| 2026.11.29-norm-gate-hygiene | code | 不适用（无 audit 面） | 不适用 | — |

- norm 面确定性项：`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_no_loose_defaults` / `check_declaration_keys` / `check_bom_free` / `check_skill_contracts` / `check_skill_copy_sync` 全 rc=0。
- norm 面语义八维（本轮改动面：`AGENTS.md` §六.6、`AGENTS-docs.md` §1.8、`agents-defaults.yaml` layout、`AGENTS-test.md`）：归属与加载 / 交叉引用 / 边界与重复 / 内部一致性 / 可执行性 / 元数据 / 语言政策 / 时效性 —— 逐维判 pass，无新增 finding。
- 作用域声明：审计只覆盖本轮改动的 norms 面，未对 norms 全系统做八维全量重审（历史面不在本轮 diff 内）。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| F-123（既有） | F | 台账行「56 处」与实测「50 处」口径不符 | 更新既有行（`and-workitem-register` 更正证据列） |
| F-112（既有） | F | 根 `AGENTS.md` §六.2「skill 文件 x.y」与本迭代落定的 `x.y.z` 措辞张力 | 承接既有行（`clarify-skill-file-version-format`），回调面 = `check_skill_contracts.py` 的 `_VERSION_RE` 一处 + 56 份取值 |
| 待登记 | F | 派发引擎 `ledger.py` 的 `touch_paths` 用 `lstrip("./")` 归一，把 `.dsh/skills/` 剥成 `dsh/skills/`、`.gitattributes` 剥成 `gitattributes`，并行判定对点目录 / 点文件失明 | 拟立 change `fix-touch-paths-dot-prefix`（master 侧 register 登记） |

- 台账参与：存在承接指向本迭代的行（F-108 / F-173 / F-123 / F-26 均 `已派发`），进展 = 四条 change 任务全完成、分支待准入合并；关闭归口 `and-feature-admit` 归档阶段按承接反查批量关闭。本 skill 未改 `dev-notes/issues.md` / `backlog.md`（单写者）。

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit（andops） | 24 | — | — | 无 |
| unit（cli） | 22 | — | — | 无 |
| systest | 16 | 240 | -93.3% | 无（本轮套件少、workers=1 已够；无需调参） |
| static | —（证据无 timing 字段） | — | — | 声明检查 1 项（shell-syntax）rc=0 |
| e2e | —（证据无 timing 字段） | — | — | 无 |

## 三件套内容指纹

| 文件 | sha256 |
|------|--------|
| requirements.md | 25a98f589051023ed4d051b0a52c8202805a6cf7ebfd357a0f054d2c8d3abbcb |
| design.md | a08aee880ba756d2c8e91e9a6bb393f718cbd1ed8474c2256e65b50a960d724a |
| test-plan.md | c59d821616f103c5ebad0505d0a9f84e03aa2225488ab88e1feae35e70d44ed4 |

- 口径：文件取 `HEAD` 版本；供 admit 侧 `triad_chain` 承继对拍。

## bootstrap 双指纹留痕

| 口径 | code_fingerprint |
|------|------------------|
| 分支（`feature/norm-gate-hygiene`，HEAD） | `2f2973c01dae6ecc48bf765df40c2b8e0360e37b321d0b981ebc9cc0659b6452` |
| master（本地主工作树） | `1254c90ff0b115051d2b6b808acecf4e38dc7bb9af8483f4f56434b1c19873ac` |

- 触发原因：本轮改动命中门禁规则文件集（`bootstrap.touched = skills/_shared/worktree_merge_check.py`）；合并后由 master 侧复核。bootstrap 只解锁口径自指，[禁止] 当作层证据豁免。

**最后更新**：2026-11-29
**版本**：0.1.0
