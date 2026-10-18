# 分层测试证据模板（and-feature-qualify）

本模板是 **and-feature-qualify 测试证据人读面（`report.md`）结构的唯一权威**。每份证据由两面组成：

```
dev-notes/test-reports/<feature>/latest/<层>/<应用>/summary.json   机器读（判定唯一输入）
dev-notes/test-reports/<feature>/latest/<层>/<应用>/report.md      人读（由 summary.json 渲染）
dev-notes/test-reports/<feature>/latest/e2e/summary.json + report.md   端到端整项目一份
```

**与门禁的接口**：`and-feature-admit` 的合并门禁（`worktree_merge_check.py`）只读 `summary.json` 的 `status` 与 `code_fingerprint`，[禁止] 解析 `report.md` 正文推断结论。

**字段对应**：`report.md` 的每个数字 [必须] 直接来自同目录 `summary.json`，[禁止] 手抄或另算。

## `summary.json` 形状

```json
{
  "layer": "unit",
  "app": "<应用名>",
  "status": "pass",
  "reason": "",
  "code_fingerprint": "<64 位十六进制>",
  "started_at": "<YYYY-mm-dd HH:MM:SS>",
  "finished_at": "<YYYY-mm-dd HH:MM:SS>",
  "counts": {
    "tests": 10,
    "passed": 10,
    "failures": 0,
    "errors": 0,
    "skipped": 0,
    "invalid_skips": 0
  }
}
```

- `status` 三态：`pass` / `fail` / `not_executed`；非 `pass` 时 `reason` [必须] 非空。
- `counts` 未采集 [必须] 写 `null`，[禁止] 写 `0`（`0` 只表示「采集到且为零」）。
- 端到端证据 `app` 写 `null`。

## `report.md` 结构

```markdown
# <层>测试证据 <feature> / <应用>

- 时间：<YYYY-mm-dd HH:MM:SS>
- 层：unit / systest / e2e
- 应用：<应用名>（端到端写「整个项目」）
- 分支：<feature/<change>>
- 档位（profile）：delivery / smoke
- 代码指纹：<前 12 位>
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
- **跳过**：[必须] 写理由；空理由计入 `invalid_skips`，该证据判 `fail`。
- **零用例 / 全部跳过**：判 `not_executed`，[禁止] 判 `pass`。
- **用例数变化**：相对同一「层 × 应用」上一份证据；首轮写「首轮」。只作提示，不作门禁判据。
- **档位**：`delivery` 出「摘要 + 明细」；`smoke` 只出「摘要」（明细可省）。
- 证据 [必须] 随分支提交入库（证据留存 + 远端可消费）。

**最后更新**：2026-10-18
**版本**：2.0
