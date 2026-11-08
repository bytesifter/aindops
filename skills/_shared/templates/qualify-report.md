# 验证报告模板（and-feature-qualify）

本模板是**验证报告（qualify-report）结构的唯一权威**（`and-feature-qualify` 的 `references/verify-standards.md` §八 只定义落点与规则，结构以本文件为准）。报告写入 `dev-notes/test-reports/<feature>/qualify-report.md`，随验证产物提交入库。

**双面结构**：报告分**人读层**（要点 + 各区小节——可自由重排）+ **契约层**（各区固定列语义）。人读层可重排，固定列语义 [禁止] 随意改动。

**写入时机**：门禁判定区在验证闭环开始前填实（前置门禁留痕）；步骤表随闭环逐格填实；偏差记账与语义对齐结论收尾定稿。报告随验证产物一并提交推送（产物必达）。

```markdown
# 验证报告 <feature>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 分支：<当前分支>
- 档位（profile）：delivery / smoke
- 验证标准版本：<references/verify-standards.md 版本>
- 代码指纹：<被测树 code_fingerprint>

## 要点（先看这里）

- 本轮验证：<结论一句话>
- 证据：<N> 层产出（unit / systest / e2e 明细或豁免通道）
- 需要你处理 / 异常：<无 / 摘要>

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete / incomplete(人判放行) / undecidable(人判结论) | <判定依据> |
| 迭代解析 / 三件套齐备 | <迭代解析=ok / R=ok|exempt / D=ok|exempt / T=ok|exempt / 互引=ok|exempt> | <`docs_triad` 机械值 + AI 语义结论，判据 §1.8> |
| 形态声明 / 复核结果 | 未声明 / 纯文档+passed / 纯文档+failed / 纯文档+未知取值 | <引擎 `pure_doc` 留痕（declared / review / violations 摘要）> |
| 本地镜像同步 | 已同步 / 不适用(本轮未改 skills/) | <同步结果> |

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

## 图例

- 短把手：<迭代> = 当前分支对应的迭代目录名（`dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`）；<change> = 该分支携带的 change。
```

## 填写规则

- **要点**：结论先行，3 条以内；汇总验证结论 / 证据产出 / 待处理异常。
- **门禁判定**：四项前置判定 [必须] 在进入闭环前逐行留痕。迭代解析状态与三件套 `docs_triad` 机械值照抄引擎输出（取值 `ok` / `missing` / `unfilled` / `structure` / `template-broken` / `broken` / `exempt`（纯文档豁免成立，判据 `AGENTS-docs.md` §1.8「纯文档迭代豁免」），判据 `AGENTS-docs.md` §1.8），语义结论由 AI 留痕；形态声明 / 复核结果行照抄引擎输出 `pure_doc`（`declared` = 页脚 `**形态**` 声明值；`review` ∈ `not_declared` / `passed` / `failed` / `unknown_value`；`failed` 时 [必须] 附 `violations` 越界路径摘要）；change 完整性三态判定与理由按 verify-standards §二（未完成任务 [必须] 交人判）；本地镜像同步按 §二 执行并留痕。
- **步骤表**：11 步逐行填三态结局（执行 / 不适用 / 阻塞，定义见 verify-standards §三），[禁止] 删行；「不适用」写无内容原因，「阻塞」即停下并在要点区提示。步骤 4 行记核对退出判定，finding 明细落 `consistency-report.md`（verify-standards §六）。
- **偏差记账**：所有「记账 + 继续」类失败逐条落此（verify-standards §七），写明判定依据（三态处置条款或档位条款），使事后可判「为何没停下」。
- **三件套语义对齐结论**：逐迭代记「R 项 → 技术决策 → needed 层通过标准」链覆盖结论与理由（语义判据见 `AGENTS-docs.md` §1.8），与门禁判定同刻或收尾定稿。
- **档位差异**：`delivery` 报告 = 摘要 + 明细；`smoke` 报告 = 仅摘要（档位定义见 verify-standards「档位（profile）」节）。
- 报告 [必须] 独立于被删除的会话存在；随验证产物提交入库（产物必达，verify-standards §八）。

## 版本记录

- 2026-11-05：初版（wire-plan-stance-assembly：终结「验证报告」幽灵概念，四区结构正典化——头部 / 门禁判定 / 验证闭环步骤 / 偏差记账与三方案语义对齐结论）
- 2026-11-08：随 dev-notes 动作分类学改版——门禁判定表新增「形态声明 / 复核结果」行（转录引擎 `pure_doc` 留痕）；三件套取值枚举加 `exempt`；短把手迭代路径改 `dev-notes/feature/`
