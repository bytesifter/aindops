# 验证报告 align-declaration-surface

- 时间：2026-11-28 21:16:00
- 分支：feature/align-declaration-surface
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：7e3004115c224340766b28cd3102ea951b5368b6282b51f4a15fa09e64314c15

## 要点（先看这里）

- 本轮验证：同步主干后重跑全链，11 步全走完、无阻塞；机械判定 `allowed=true`、`per_layer` 三层全 `pass`、`reasons=[]`。
- 证据：4 类产出（unit 2 单位 / systest 1 / e2e 1 / static 1），全部同指纹 `7e30041`、`scheme=aeba16f6acd1`；计数 = unit/andops 794 pass、unit/cli 122（120 pass / 2 skip）、systest/andops 29 pass、e2e 1 pass、shell-syntax rc=0。
- 需要你处理 / 异常：无阻塞。本轮的两次结构性变动已留痕——① F-165 的 add/add 冲突通过「起草报告按迭代改名」消解（改名先于合并，合并 0 冲突）；② 目标机随 master 的机器面改动由 101 切到 115。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 三条 change 的 tasks 全勾 25/25（5 + 11 + 9），逐条对应实施记录 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`；`resolve_iteration` 声明制形态确认（`**批次** 2026.11.27`、change 清单 3 条）；`iteration_binding=ok`（携带 3 条 = 声明 3 条） |
| 形态声明 / 复核结果 | 未声明（`not_declared`） | 引擎 `pure_doc`：`declared=null` / `review=not_declared` / `violations=[]`——本迭代非纯文档迭代 |
| 本地镜像同步 | 已同步（先于重测入库） | `local_copy_sync.py` 累计 mirrored 7；镜像改动先于重测提交（`7285fa4a`），使被测树与运行期副本同源、指纹稳定在 `7e30041`；`check_skill_copy_sync.py` rc=0 |
| 环境快照 | 115（解析自 `.dsh/machines/active`） | 机器声明面解析于 2026-11-28T21:11（`115.env`：HOST=10.126.126.1、SSH_USER=root；随 master 的 rebind 批次生效） |
| 机器名硬编码自查 | 无命中 | `machine_pinning`：`items=[]` / `exempted_changes=[]`；advisory 非阻断 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 897807e7（首轮 11 改 + 3 change + 迭代目录）；本轮 31f026b0（起草报告按迭代改名）+ 1617db18（同步主干 merge） |
| 2. 同步主干 | 执行 | merge `origin/master`（`1617db18`，0 冲突）；F-165 的 add/add 已在合并前通过改名消解（改名前预演 rc=1，改名后预演 rc=0） |
| 3. 冲突解决 | 不适用 | 同步 0 冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；SUGGESTION 1（无位置证据，记账）——明细 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/align-declaration-surface`（cbb10fe9 new branch）；后续 830dc221 / 1617db18 推送在案 |
| 6. 检出 | 执行 | 115（10.126.126.1）`worktree add /root/.andops/worktrees/andops/feature/align-declaration-surface` rc=0（checkout 1617db18，status 0） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` → `{"overall":"pass"}`；unit/andops 794 pass、unit/cli 122（120 pass / 2 skip），同指纹 ea22aa15 |
| 8. 构建/部署 | 不适用 | 零工作负载入口（`deploy/` 空镜像清单）：e2e 自闭环内含 build / up / check / smoke / recycle ×2 演练（步骤 9 覆盖），无独立部署对象 |
| 9. 系统内 / 端到端 | 执行 | systest/andops 29 pass；e2e 部署域全动词演练 1 pass；static（shell-syntax）rc=0 |
| 10. 证据 | 执行 | `latest/{unit/andops,unit/cli,systest/andops,e2e}` + `latest/checks/shell-syntax.json` + `runs/` 本轮批次；summary 全 status=pass、fp `7e30041`；由 115 工作树提交推送（8afde3d38） |
| 11. 提交并推送 | 执行 | 证据 8afde3d38（115）；本报告与 C 表随最终提交推送（仅 `test-reports/` 与 `lifecycle.json`，均在指纹排除面，不改指纹） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7（首轮） | 引擎 `resolve_iteration` 要求页脚 `**分支**`，而本批迭代 README 按声明制未写该行 → `iteration=None` → 三层证据判 `missing`（假红，扫 0 个证据根） | 用户 2026-11-27 裁决方案 B（修引擎而非补旧字段）；修复 `resolve_iteration` 加声明制放行分支 + 2 用例；回填 change 工件 |
| 步骤 7–9（首轮） | 引擎修复落在测试之后 → 代码指纹由 `36b21aa5` 变 `cd88792`，首轮证据判 stale（视同未执行） | `worktree_merge_check.py` 指纹判据（fail-closed）；处置 = 在新 HEAD 上重跑四层（重跑即愈） |
| 步骤 9（首轮） | `static_checks`（shell-syntax）已声明但首轮未跑 | 评估器 findings `evidence.static_checks=fail`；补跑 `test --layer static` rc=0 |
| 步骤 10 | norm 面审计首个子代理失败无产出 | 收窄范围后重跑成功，报告 `norm-audit.md`（可复核 CRITICAL 0） |
| 步骤 10（体例校验） | `verify-standards.md` §三 行 10 记的命令 `check_report_schema.py --type qualify <路径>` 与实际 CLI 不符（该脚本无位置参数，只有 `--report <路径>`） | 以脚本 `--help` 为准执行 `--report` → rc=0（`[report-schema] OK（1 类）`）；文档口径差记入待登记-5 |
| 步骤 9–10（三轮） | norm 审计两条 WARNING 收口（三处规范页脚 + `AGENTS-docs.md:130` 补 `§1.8` 锚）→ 指纹由 `cd88792` 变 `f55dc22b` → 第三次重跑四层 | 用户 2026-11-27 裁决「现在修」；指纹判据 fail-closed；处置 = 重跑即愈，证据提交 7c427f96 |
| 步骤 2（本轮） | 与主干同路径 `dev-notes/analysis/20261127-iteration-draft/report.md` 报 `add/add`（master 侧为 `deploy-entry-family` 版本） | F-165 修法：本方报告按迭代改名（31f026b0）后再合并 → 0 冲突（1617db18）；改名先于合并使冲突不出现 |
| 步骤 6（本轮首试） | 按上一轮记录直奔 101（192.168.56.101）→ ssh 连接超时；master rebind 批次已把机器面改指 115 | 读声明面 `.dsh/machines/active`=115、`115.env` HOST=10.126.126.1 → 切 115 供给并重跑；101 未再使用 |
| 步骤 7–9（本轮） | 同步主干带入 49 个提交（`norms/`、`skills/` 指纹面文件均有改动）→ 指纹由 `f55dc22b` 变 `ea22aa15`，上一轮证据 stale | 指纹判据 fail-closed；处置 = 在 115 上重跑四层（重跑即愈），证据 082b572b |
| 步骤 10–11（本轮） | **顺序失误**：`.dsh` 镜像改动排在测试之后提交 → `.dsh` 计入指纹，提交后指纹由 `ea22aa15` 变 `7e30041`，刚产出的一轮证据又 stale | 判据 `verify-standards.md` §三 前置门禁 7（「验证前本地镜像同步」）——镜像 [必须] 先入库再测；处置 = 把镜像提交前移（`7285fa4a`）后再跑一轮，证据 8afde3d38 |
| 步骤 10（记录体例） | `norm-audit.md` 收口记录行因 PowerShell here-string 吃字符残损为 `orms/core/...` | 已修为 `` `norms/core/AGENTS-docs.md:130` ``（随本轮提交）；审计正文仍保留当时判定事实不回改 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.27-align-declaration-surface | 全覆盖（R-1..R-5 → D1..D7 → 三层 needed 通过标准） | 对齐 | `test-plan.md` 覆盖取舍节显式列 R-1..R-5 与各层判定面；`design.md` 决策逐条有理由与否决备选；三层均 `needed` 且证据落地 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 2026.11.27-align-declaration-surface | mixed | `and-norm-audit`（norm 面）/ 不适用（code 面） | pass：可复核 CRITICAL 0；WARNING 2；SUGGESTION 3 | `dev-notes/feature/2026.11.27-align-declaration-surface/test-reports/norm-audit.md` |

code 面按路由记「不适用（无 audit 面）」（判据 `closeout-orchestration.md` §三）。`check_norms.py` 确定性脚本 rc=0（errors=0 / warnings=11，与 master 基线同数，本轮未新增）。审计的两条 WARNING 已于 c1f91133 收口（页脚三处 + `§1.8` 锚），复跑 `check_norms` 仍 rc=0。合并带入的 master 侧改动属其各自批次的审计面（本批不重复审）。

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| F-02（更新） | F | 入口迭代解析缺口在**引擎侧**同样存在（`resolve_iteration` 要求页脚 `**分支**`）；本轮修复合入后与 master 的门禁重构共存（相对 master 仅 +12/-3），`resolve_iteration` 实测仍 `ok` | 更新既有 F-02 行：记「引擎侧已修（3359b93d）并在合并后生效（1617db18），入口侧待核」 |
| 待登记-1 | F | 三处规范页脚「最后更新 / 版本」未随正文改动更新（`norms/core/AGENTS-docs.md:161`、`norms/core/AGENTS-glossary.md:74`、`norms/flow/AGENTS-test-flow.md:118`） | **本轮已修**（c1f91133：3.11→3.12 / 1.5→1.6 / 1.0→1.1，日期刷 2026-11-27）；无需再登记 |
| 待登记-2 | F | `norms/core/AGENTS-docs.md:130` 新增的文件内引用只写「见本节「迭代身份权威（声明制）」」未给 `§x.y` 锚，违 `AGENTS.md` §六.4 | **本轮已修**（c1f91133：改为「见 §1.8「迭代身份权威（声明制）」」）；无需再登记 |
| 待登记-3 | F | `verify-standards.md:40` 门禁正文内联受管面清单，与 `check_bom_free.py` 的 `MANAGED_DIRS` 两处维护（§六.7 单源风险） | 拟立 `single-source-managed-face-list`（或由 F-146 类 checker 通用化一并裁决） |
| 待登记-4 | F | 11 条既有 `norm-ref-direction` advisory 长期同数滞留（F-178 对象），本轮未新增 | 无需新行，随 F-178 处理 |
| 待登记-5 | F | `verify-standards.md` §三 行 10 的报告体例校验命令与实际 CLI 不符（记 `--type qualify <路径>`，实际 `--report <路径>`，脚本无位置参数） | 拟立 `fix-report-schema-cli-reference`（一行文档修正 + 可选：脚本兼容位置参数） |
| 待登记-6 | F | F-165（起草报告落点固定、同日多迭代撞 add/add）在本批实测复发（与 `deploy-entry-family`、`session-domain-closeout` 三份同日同路径） | 由 `session-domain-closeout` 分支的 `fix-iteration-draft-report-scope` 承接（改 `draft-standards.md` §五 落点 + 唯一性约束）；本批只按新形态自我改名，不改标准 |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | 23（andops）/ 25（cli） | — | — | 无（集群与 pytest 缓存已热，较上一轮 121 / 267 显著缩短） |
| systest | 14 | 240 | -94% | 无 |
| static | — | — | — | 无 |
| e2e | —（summary 无 timing，F-168 既有缺口） | — | — | 无 |

## 图例（optional）

- 短把手：<迭代> = `2026.11.27-align-declaration-surface`；<change> = 本批三条 change（`align-docs-layout-declaration` / `purge-legacy-iteration-identity` / `normalize-utf8-bom-guard`）。
