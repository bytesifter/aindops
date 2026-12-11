# 验证报告模板（aind-feature-qualify）

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

本模板是**验证报告（qualify-report）结构的唯一权威**（`aind-feature-qualify` 的 `references/verify-standards.md` §八 只定义落点与规则，结构以本文件为准）。报告写入 `dev-notes/feature/<迭代>/test-reports/qualify-report.md`，随验证产物提交入库。

**受众面**（三面定义见 `norms/core/AGENTS-writing.md` §11.1）：**人读面** = 要点 + 各区小节 + 各节尾说明（可自由重排）；**交接面** = 各区表格的固定列语义（供下游 AI 逐列复判）；机器读面 = 无。固定列 [禁止] 改名或改列语义，交接面落点 [禁止] 随人读面重排而改动。

**写入时机**：门禁判定区在验证闭环开始前填实（前置门禁留痕）；步骤表随闭环逐格填实；偏差记账与语义对齐结论收尾定稿。报告随验证产物一并提交推送（产物必达）。

```markdown
# 验证报告 <feature>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 分支：<当前分支>
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery / smoke
- 验证标准版本：<references/verify-standards.md 版本>
- 代码指纹：<被测树 code_fingerprint>

## 要点（先看这里）

- 本轮验证：<结论一句话>
- 证据：<layer>/<unit> <n> pass、e2e <n> case pass、checks/<name> rc=<n>、<layer> exempt（按实际产出填写；多 token 以「、」分隔）
- 需要你处理 / 异常：<无 / 摘要>

<示例：「本轮验证：全链绿，11 步全执行、无阻塞；证据：unit/aindops 723 pass、unit/cli 117 pass、systest/andops 29 pass、e2e 1 case pass、checks/shell-syntax rc=0；无异常」>

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete / incomplete(人判放行) / undecidable(人判结论) | <判定依据> |
| 迭代解析 / 三件套齐备 | <迭代解析=ok / R=ok|exempt / D=ok|exempt / T=ok|exempt / 互引=ok|exempt> | <`docs_triad` 机械值 + AI 语义结论，判据 §1.8> |
| 形态声明 / 复核结果 | 未声明 / 纯文档+passed / 纯文档+failed / 纯文档+未知取值 | <引擎 `pure_doc` 留痕（declared / review / violations 摘要）> |
| 本地镜像同步 | 已同步 / 不适用(本轮未改 skills/) | <同步结果> |
| 环境快照 | <机器名>（解析自 <宿主目录>/machines/active） | <§九 机器声明面入参口径；解析时间> |
| 机器名硬编码自查 | 无命中 / 命中 N 条(M 条 dated) / 豁免(指针主题) | <`machine_pinning` 字段；advisory 非阻断，判据 §九 三态口径> |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 / 不适用 / 阻塞 | <commit 或理由> |
| 2. 同步主干 | 执行 / 不适用 / 阻塞 | <merge 结果或理由> |
| 3. 冲突解决 | 执行 / 不适用 / 阻塞 | <解法或理由> |
| 4. 一致性核对 | 执行 / 不适用(无关联 change) / 阻塞 | <可复核 CRITICAL 数；明细落 consistency-report.md> |
| 5. 推送 | 执行 / 不适用 / 阻塞 | <push 结果或理由> |
| 6. 检出 | 执行 / 不适用 / 阻塞 | <目标机工作树或理由> |
| 7. 单元测试 | 执行 / 不适用 / 阻塞 | <各被测单位结局> |
| 8. 构建/部署 | 执行 / 不适用 / 阻塞 | <build / up 结果或理由> |
| 9. 系统内 / 端到端 | 执行 / 不适用 / 阻塞 | <各层结局> |
| 10. 证据 | 执行 / 不适用 / 阻塞 | <落点与豁免通道> |
| 11. 提交并推送 | 执行 / 不适用 / 阻塞 | <提交结果> |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| <步骤 / 层 / 核对> | <事实> | <三态处置条款或档位条款> |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| <迭代目录名> | <全覆盖 / 缺口明细> | 对齐 / 不对齐 | <AI 判定依据> |

## 内容面审计

> 按迭代页脚 `**内容面**` 路由（判据 = `../../_shared/references/closeout-orchestration.md` §三）：`article` → `aind-article-validate` / `norm` → `aind-project-audit` / `design` → `aind-project-audit` / `mixed` 逐个；`code` 面记「不适用（无 audit 面）」。结论 [必须] 落本节，[禁止] 调而不记。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|----|----------|------|--------------------------|------|
| <迭代目录名> | <article / norm / design / code> | <skill 名 / 不适用> | <pass / findings N / needs_human> | <路径 或 一句话> |

## 实施发现 + 去向 / 待登记清单

> 交接面（`../../skills/_shared/references/ledger-contract.md`）：本区是 `aind-feature-admit` 关闭台账条目的输入；一行一条，[禁止] 省略本节。

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| <新 F-xx 或 既有编号> | <D / F> | <实施中发现> | <拟立 change 名 / 更新既有行 / 交 master 侧关闭> |

## 阶段耗时与目标（optional）

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit | <timing.terminal_elapsed 或 —> | <—> | <—> | <无 / 事实性建议> |
| systest | <timing.terminal_elapsed 或 —> | <deploy.stage_target_seconds> | <(本轮-目标)/目标> | <无 / worker 调整事实建议（不自动执行）> |
| static | <—> | <—> | <—> | <—> |
| e2e | <—> | <—> | <—> | <—> |

<数据源 = 各层 `summary.json` 的 `timing` / `parallelism` 字段（本轮起产出；存量证据无字段记「—」，不阻断）；目标值 = `norms/agents-defaults.yaml` 的 `deploy.stage_target_seconds`（项目本地可覆盖）。建议列只记事实性建议（如「systest 连续 N 轮超目标，下轮 change 评估 worker 调整」），[禁止] 视为已执行；调参经正常 change 由人裁决。>

## 图例（optional）

- 短把手：<迭代> = 当前分支对应的迭代目录名（`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`）；<change> = 该分支携带的 change。
```

## 三件套内容指纹（optional）

| 文件 | sha256 |
|------|--------|
| requirements.md | <sha256> |
| design.md | <sha256> |
| test-plan.md | <sha256> |

<用途 = 准入侧语义复判承继：admit 重算同三文件指纹，相等 -> 记 `inherited`（承继准出结论，仅复核机械面）；不等（删 / 改文档）-> 照旧全量复判。判据见 `../references/gate-rubric.md` §三 `triad_chain`；三件套豁免或缺失时本节记原因。>

## 填写规则

- **要点**：结论先行，3 条以内；汇总验证结论 / 证据产出 / 待处理异常；短句一句一断言（密度对齐骨架内示例句，[禁止] 照抄示例内容）。**证据行 [必须] 按固定语法写**（`<layer>/<unit> <n> pass` / `e2e <n> case pass` / `checks/<name> rc=<n>` / `<layer> exempt`，多 token 以「、」分隔）——准出前据此与 `latest/` 证据面逐项对拍（判据 `./skills/_shared/tests/check_report_schema.py` 的 `--evidence-root`）。
- **门禁判定**：四项前置判定 [必须] 在进入闭环前逐行留痕。迭代解析状态与三件套 `docs_triad` 机械值照抄引擎输出（取值 `ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，判据 `./norms/core/AGENTS-docs.md` §1.8「纯文档迭代豁免」），判据 `./norms/core/AGENTS-docs.md` §1.8），语义结论由 AI 留痕；形态声明 / 复核结果行照抄引擎输出 `pure_doc`（`declared` = 页脚 `**形态**` 声明值；`review` ∈ `not_declared` / `passed` / `failed` / `unknown_value`；`failed` 时 [必须] 附 `violations` 越界路径摘要）；change 完整性三态判定与理由按 `skills/aind-feature-qualify/references/verify-standards.md` §二（未完成任务 [必须] 交人判）；本地镜像同步按 §二 执行并留痕。**环境快照**行 [必须] 记当轮机器声明面解析值与解析时间（判据 `./norms/flow/AGENTS-deploy.md` §九 机器指针格式）；**机器名硬编码自查**行转录引擎 `machine_pinning` 字段（条目 ≠ 违规，合规判定交 aind-feature-assess；advisory 非阻断，`skills/aind-feature-qualify/references/verify-standards.md` §二 末段）。
- **步骤表**：11 步逐行填三态结局（执行 / 不适用 / 阻塞，定义见 verify-standards §三），[禁止] 删行；「不适用」写无内容原因，「阻塞」即停下并在要点区提示。步骤 4 行记核对退出判定，finding 明细落 `consistency-report.md`（verify-standards §六）。
- **偏差记账**：所有「记账 + 继续」类失败逐条落此（verify-standards §七），写明判定依据（三态处置条款或档位条款），使事后可判「为何没停下」。
- **格子锚点化**：判定依据 / 理由列写条款锚（`文件 §锚`）+ 短事实，[禁止] 在单元格内铺陈完整论证；完整论证移至该节尾说明（人读区）。
- **三件套语义对齐结论**：逐迭代记「R 项 → 技术决策 → needed 层通过标准」链覆盖结论与理由（语义判据见 `./norms/core/AGENTS-docs.md` §1.8），与门禁判定同刻或收尾定稿。
- **档位差异**：`delivery` 报告 = 摘要 + 明细；`smoke` 报告 = 仅摘要（档位定义见 verify-standards「档位（profile）」节）。
- **内容面审计**：一行一面，按页脚 `**内容面**` 取值填；`code` 面写「不适用（无 audit 面）」，[禁止] 省略本节（省略即「调而不记」）。
- **阶段耗时与目标**：数据源 = 各层 `summary.json` 的 `timing`（submit/terminal/collected 三点 + elapsed，入口产出）与 `parallelism`（worker 数留痕）；本轮起的证据有字段即填，存量证据无字段记「—」（字段可选，不阻断）；目标值取 `norms/agents-defaults.yaml` 的 `deploy.stage_target_seconds`；建议列只记事实性建议（建议自动，执行经人——调参落正常 change），[禁止] 把建议记为已执行；`smoke` 档位该表随明细省略。
- 报告 [必须] 独立于被删除的会话存在；随验证产物提交入库（产物必达，verify-standards §八）。

## 版本记录

- 2026-11-16：补「内容面审计」节（原计划的 W2 前序不成立，本 change 落）；F-6 字段复核无缺项。

- 2026-11-05：初版（wire-plan-stance-assembly：终结「验证报告」幽灵概念，四区结构正典化——头部 / 门禁判定 / 验证闭环步骤 / 偏差记账与三方案语义对齐结论）
- 2026-11-08：受众三面声明（人读面 / 交接面 / 机器读面落点，见 `norms/core/AGENTS-writing.md` §11.1）+ 要点示范句 + 填写规则增「格子锚点化」
- 2026-11-08：随 dev-notes 动作分类学改版——门禁判定表新增「形态声明 / 复核结果」行（转录引擎 `pure_doc` 留痕）；三件套取值枚举加 `exempt`；短把手迭代路径改 `dev-notes/feature/`
- 2026-11-12：新增「阶段耗时与目标」小节（add-test-parallelism-aind-stage-metering：summary 计量字段对照 `deploy.stage_target_seconds`，建议自动、执行经人；smoke 档随明细省略）
- 2026-11-13：门禁判定表新增「环境快照 / 机器名硬编码自查」两行（add-machine-pinning-guard：当轮 `machines/active` 解析值留痕供 admit 复判 + `machine_pinning` advisory 转录，条目 ≠ 违规、非阻断）
