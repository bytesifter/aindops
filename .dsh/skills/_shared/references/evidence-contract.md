<!-- andops:snapshot from norms/core/evidence-contract.md @ b3569f745ad0 -->
﻿# 证据契约（Evidence Contract）
> 类型：**契约**

本文件是 AINDops 2.x **证据制品的跨 skill 契约**：定义证据单元、字段、状态、路径与消费关系。层定义 / 义务 / 证据形状的规则正文归 `./norms/core/AGENTS-test.md` §1.1；证据形状见 `./norms/flow/AGENTS-test-flow.md` §1.2；执行顺序归 `./verification-pipeline.md`；本文件只做跨 skill 的制品契约，不复述上述正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、证据单元

一个证据单元 = **层 × 被测单位**（或检查名）：

```text
evidence = summary.json（机器读） + report.md（人读）
```

- 机器读面 `summary.json` 是门禁唯一判定输入；[禁止] 解析 `report.md` 正文推断结论。
- 人读面 `report.md` 是解释与现场；不参与门禁。
- 证据由**入口** `test --collect` 派生；[禁止] 手写 / 手抄 `summary.json`。

## 二、summary.json 必填字段

| 字段 | 语义 |
|---|---|
| `status` | `pass` / `fail` / `skipped` / `not_executed` |
| `counts` | 通过 / 失败 / 跳过 / `invalid_skips` |
| `carrier` | 执行载体（`shared-runner` / `local` / …） |
| `code_fingerprint` | 被测树指纹 |
| `fingerprint_scheme` | 指纹口径标识（排除面元组 + 算法 id 的规范哈希，12 位）；缺该字段 = 旧证据，判 `missing` |
| `timestamp` | 证据生成时刻 |
| `layer` | `unit` / `systest` / `e2e` / `static` |
| `unit` | 被测单位 / 检查名 |

- `status=fail` 含 `invalid_skips>0`；`status=not_executed` 仍 [必须] 有证据文件（失败与未执行都是证据）。
- **指纹比较三态**（口径维度，机械判据唯一实现 = `./skills/_shared/worktree_merge_check.py` 的 `compare_evidence_fingerprint`）：
  - `comparable`：口径与指纹都一致 → 按 `status` 判定；
  - `incomparable`：口径不同 → 阻断，理由 [必须] 打印双方 `scheme` 与指纹前 7 位；[禁止] 记「未执行」；
  - `missing`：证据无 `fingerprint_scheme` 或 `code_fingerprint`（旧件）→ 阻断，视同未取证（重跑即愈）；
  - `stale`：口径一致但指纹不同 → 证据过期，视同未执行。
- 指纹与待判代码不一致 → 证据视同未执行；[禁止] 以「之前跑过」放行。

## 三、生产者 / 消费者

| 角色 | 谁 | 行为 |
|---|---|---|
| 生产者 | 项目入口 `test --layer` / `--async` + `--collect` | 产出 `summary.json` + `report.md` |
| 消费者 | `aind-feature-admit` G3 / `aind-feature-qualify` 报告 | 只读 `summary.json`；按层 × 单位对账 |
| 只读旁路 | 审计 / 人 | 读证据，不写证据 |

## 四、路径

| 场景 | 落点 |
|---|---|
| 迭代内 | `dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/` |
| master 集成 | `dev-notes/governance/<ts>/evidence/<层>/<被测单位>/` |
| 非迭代执行单元 | 显式 `EV_ROOT` 指定的临时面（不入库、不常驻、轮次即弃） |
| 原始留档 | 证据根下 `runs/<ts>-<指纹前 7 位>/` |

- 目录名只是组织标签；门禁按 `code_fingerprint` 寻址（见 `./norms/flow/AGENTS-test-flow.md` §1.2）。
- [禁止] 第三处证据根；[禁止] 只留目标机不回传。

[必须] **显式 `EV_ROOT` 的合法性判据**（判据权威在本节）：① 必须是绝对路径（`/` 或 `X:/` 起头）；② [禁止] 含全角冒号 `：` 与反斜杠 `\`（前者是「整段路径被当目录名」的典型指纹）；③ 落点必须在**仓库根**、`~/.aindops` 或**执行机临时根**（`/tmp` / `$TMPDIR` / `/var/tmp`）内。任一不满足 → 入口 [必须] 拒跑并回显原值，[禁止] 以相对路径或损坏路径落出目录；`EV_LATEST` 只允许 `.` 或单段目录名。

- **目标机运行期落点与「证据不入工作树」判据**：正文唯一权威 = `./norms/flow/AGENTS-test-flow.md` §1.2（本文件只留指针，不复述落点规则与判据命令）。

## 五、校验

- 结构 / 字段：`./report-contract.md` + `./skills/_shared/templates/reports/test.md`。
- 台账 / 证据齐备：`check_issue_ledger.py` 不负责；证据齐备由 `worktree_merge_check.py` 的 G3 判定。
- `summary.json` 不得手写：由入口 collect 派生，审计可复核。

## 六、边界

- 本契约不做门禁判定；门禁只看 `summary.json` + 指纹 + carrier（执行载体）。
- 本契约不定义层义务；层义务归 `AGENTS-test.md`。
- 本契约不定义报告正文；报告正文归 `report-contract.md`。

**最后更新**：2026-12-10
**版本**：2.5
**相关文件**：`./norms/core/AGENTS-test.md`（§1.1）、`./norms/flow/AGENTS-test-flow.md`（§1.2）、`./verification-pipeline.md`、`./report-contract.md`、`./skills/_shared/templates/reports/test.md`
