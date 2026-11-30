# 评估标准（aind-feature-assess 内部权威）

本文件是 `aind-feature-assess` 的**操作标准**：定义输入、机械调用、语义检查、输出与交接。判据正文在 `../../_shared/references/gate-rubric.md`；本文件只写执行面，不复述判据。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、调用时序

```text
qualify（取证后、推送前） ──> aind-feature-assess ──> findings + disposition ──> 流程决定是否推送
admit（合并门禁）          ──> aind-feature-assess ──> findings + disposition ──> 流程决定是否合并
```

- 两次输入不同（qualify 用当前 worktree / HEAD；admit 用 feature ref），判据同一份。
- [禁止] 评估器自己推进流程；调用方读取结论后自行 stop / 继续。

## 二、输入

| 输入 | 必填 | 来源 |
|---|---|---|
| `dir` | 是 | 仓库 / worktree |
| `ref` | 是 | `HEAD` 或 `feature/<分支>` |
| `base` | 是 | `master` |
| `iteration` | 否 | 分支解析；缺省由引擎解析 |
| `profile` | 是 | `delivery` / `unit-only` / `smoke` |
| `semantic` | 否 | AI 产出的语义 findings JSON |

## 三、机械调用

```bash
python ../_shared/worktree_merge_check.py --dir <dir> --branch <branch> --ref <ref> --profile <profile>
```

- 读取 JSON：`allowed` / `reasons` / `docs_triad` / `iteration_binding` / `task_completeness` / `per_layer` / `pure_doc` / `machine_pinning`。
- 映射规则见 `gate-rubric.md` §二；[禁止] 重写引擎判据。`machine_pinning` 为 advisory 原始信号（条目 ≠ 违规）：机械面映射为 `warning` findings（不入 disposition 闭集），语义面按 §四 `machine_pinning_judgment` 判定。

## 四、语义检查

AI 按 `gate-rubric.md` §三 逐项产出 findings：

1. `triad_chain`：R 项 → 技术决策 → needed 层通过标准，链覆盖无缺口。
2. `evidence_shape`：`summary.json` 的 status / carrier / 指纹 / 计数与声明一致。
3. `task_judgment`：未完成任务属 apply 未完成还是 archive 放行；未判即 `needs_human`。
4. `content_face`：内容面对应审计已跑、结论足够；调而不记即 fail。
5. `waiver`：`not_needed` 有非空理由，且与执行面一致；沉默从严。
6. `machine_pinning_judgment`：对引擎 `machine_pinning.items` 逐条按 `./norms/flow/AGENTS-deploy.md` §九「change 工件的机器取值口径（三态）」判定——`dated=true`（历史事实形态）→ `pass`（从宽，带日期的历史实测不改写）；未 dated 的指令式条目 → `warning`（提示改写为机制表述）；条目为空 / `exempted_changes`（指针主题）→ 不产 finding。[禁止] 将条目直接判 `fail`（advisory 非阻断）。

- 每条 [必须] 带 `source`（文件 + 行 / 报告路径）；无来源 → `unknown`。
- [禁止] 用「机械判定已放行」豁免语义复核。

## 五、输出

```json
{
  "findings": [
    {"gate": "docs_triad.requirements", "status": "pass", "source": "worktree_merge_check.py", "reason": "ok"}
  ],
  "recommended_disposition": "allow|block|needs_human"
}
```

- 不含 `allowed`；不含 gate 动作。
- 流程把 findings 表嵌入自己的报告；评估器不另造报告文件。

## 六、disposition

```text
任一 fail -> block
任一 unknown / needs_human -> needs_human
全部 pass -> allow
```

- `block` / `needs_human` 是**建议**，不是阻断；流程可叠加安全红线后自行决定。
- 流程的决定 [必须] 记录：读到的 disposition + 自己的 allowed + 理由。

## 七、边界

- 只读；不写主干、不合并、不归档、不推送。
- 不替代审计；只消费审计报告。
- 不替代引擎；只映射引擎字段。
- 不定义报告格式；报告归 `report-contract.md`。

**最后更新**：2026-11-13
**版本**：0.2.0
**相关文件**：`../../_shared/references/gate-rubric.md`、`../../_shared/worktree_merge_check.py`、`../../_shared/references/evidence-contract.md`
