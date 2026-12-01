# 分层测试证据模板（aind-feature-qualify）

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

本模板给出 aind-feature-qualify 测试证据人读面（`report.md`）的**形状示例**：`summary.json` + `report.md` 双文件布局与字段约定的唯一权威在 `./norms/flow/AGENTS-test-flow.md` §1.2（双文件 = 机器读面 + 人读面的实现形态，`norms/core/AGENTS-writing.md` §11.3），`report.md` 实际渲染结构以入口 `deploy.sh` `evidence_emit` 产出为准（渲染面与模板的既有差异由渲染面权威解释）。每份证据由两个文件组成：

**受众面**（三面定义见 `norms/core/AGENTS-writing.md` §11.1）：**机器读面** = `summary.json`（门禁判定唯一输入）；**人读面** = `report.md`（渲染面）；交接面 = 无。

```
dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/summary.json   机器读（判定唯一输入）
dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/report.md      人读（由 summary.json 渲染）
dev-notes/feature/<迭代>/test-reports/latest/e2e/summary.json + report.md   端到端整项目一份
```

**与门禁的接口**：`aind-feature-admit` 的合并门禁（`worktree_merge_check.py`）只读 `summary.json` 的 `status` 与 `code_fingerprint`，[禁止] 解析 `report.md` 正文推断结论。

**字段对应**：`report.md` 的每个数字 [必须] 直接来自同目录 `summary.json`，[禁止] 手抄或另算。

## `summary.json` 形状

形状与入口 `deploy.sh` `evidence_emit` 产出逐字段一致：

```json
{
  "layer": "unit",
  "unit": "<被测单位名>",
  "status": "pass",
  "code_fingerprint": "<64 位十六进制>",
  "timestamp": "<ISO-8601 时间>",
  "counts": {
    "cases": 10,
    "passed": 10,
    "failed": 0,
    "errors": 0,
    "skipped": 0,
    "not_executed": 0
  },
  "carrier": "shared-runner",
  "reason": "<仅 status 非 pass 且原因非空时携带>"
}
```

- `status` 三态：`pass` / `fail` / `not_executed`；非 `pass` 时 [必须] 附 `reason`（条件字段，`pass` 时不写）。
- `carrier`：执行载体，口径唯一权威 = `./norms/flow/AGENTS-test-flow.md` §1.2（unit / systest 随入口装配产出携带，端到端 / 退化单位无声明省略字段）；取值源 = 声明面 `test_units` 的 `carrier`（`./norms/flow/AGENTS-deploy.md` §10.1）；无字段的历史证据由门禁放行（存量兼容），有字段则与声明对账、不符判过期。
- `counts` 未采集 [必须] 写 `null`，[禁止] 写 `0`（`0` 只表示「采集到且为零」）。
- 端到端证据 `unit` 写 `null`（整项目一份，无被测单位）。

## `report.md` 结构

```markdown
# <层>测试证据 <feature> / <被测单位>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 层：unit / systest / e2e
- 被测单位：<被测单位名>（端到端写「整个项目」；义务清单见 `deploy/project.yaml` 的 `test_units`，`norms/core/AGENTS-test.md` §1.1）
- 分支：<feature/<change>>
- 档位（profile）：delivery / smoke
- 代码指纹：<前 12 位>
- 执行载体：<声明面 carrier（如 shared-runner）；无声明（e2e / 退化）省略本行>
- 标准版本：<references/verify-standards.md 版本>

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | <N 或 —> |
| 通过 | <N 或 —> |
| 失败 | <N 或 —> |
| 错误 | <N 或 —> |
| 跳过 | <N 或 —>（无理由跳过 <N>） |
| 未执行 | <N 或 —> |
| 结论 | pass / fail / not_executed |
| 原因 | <status 非 pass 时必填> |

## 用例数变化

- 相对上一轮：<+N / -N / 首轮>

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| <name> | 通过 / 失败 / 错误 / 跳过 / 未执行 | <跳过须写理由> |

## 关键风险

- <...>
```

## 填写规则

- **数字**：摘要各数字 [必须] 与 `summary.json` 的 `counts` 一一对应；未采集渲染为 `—`，[禁止] 渲染为 `0`。
- **结论**：直接取 `status`；`not_executed` 时 [必须] 写原因（如无环境 / 层未激活）。
- **跳过**：[必须] 写理由；门禁对 `invalid_skips > 0` 判 `fail`（判定器通用规则——入口 `evidence_emit` 产出的计数桶不携带该键，空理由跳过由 AI 门禁层语义复核兜底，见 `../../aind-feature-admit/references/integration-standards.md` AI 门禁层检查项）。
- **零用例 / 全部跳过**：判 `not_executed`，[禁止] 判 `pass`。
- **用例数变化**：相对同一「层 × 被测单位」上一份证据；首轮写「首轮」。只作提示，不作门禁判据。
- **档位**：`delivery` 出「摘要 + 明细」；`smoke` 只出「摘要」（明细可省）。
- 证据 [必须] 随分支提交入库（证据留存 + 远端可消费）。

**最后更新**：2026-11-08
**版本**：2.3
