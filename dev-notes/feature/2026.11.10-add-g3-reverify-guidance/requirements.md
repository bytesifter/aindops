# 迭代需求：add-g3-reverify-guidance

- 分支：feature/add-g3-reverify-guidance
- 批次：2026.11.10

## 需求清单

- R-1 G3 判定阻断（`allowed=false`）时，`judge()` 结果体附 `reverify` 重验指引块，含四字段：`expected_fingerprint`（等于当前代码指纹）、`needed_layers`（激活层义务单位清单）、`machine_pointer`（装配面机器标识）、`master_ahead_commits`（主干落后提交数）；放行时 `reverify` 为 `null`。
- R-2 `machine_pointer` 读工作树相对装配面 `.opencode/machines/active` 单行（去空白）；文件缺失或内容畸形 → `null` 并在 notes 提示，判定面零影响。
- R-3 `master_ahead_commits` 经 `git rev-list --count <当前分支>..master`（本地 master ref）计算；执行失败或无 master ref → `null`。
- R-4 指引块与判定路径同构：纯文档豁免场景 `needed_layers` 全空；表态段畸形 → 全层视同 needed；声明面缺失 → 退化义务单位。`reverify` 不参与判定、不是豁免通道。
- R-5 双 skill（and-feature-qualify / and-feature-admit）门禁段各加一句透传声明（契约权威指引擎 docstring，不复制字段清单）并提升 `SKILL.md` 版本。
- R-6 引擎 docstring 增 `reverify` 输出契约段（四字段语义、判定时刻快照语义、「不参与判定、不是豁免通道」声明）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 本 change 核心行为：无 reverify 块即 change 未交付 |
| R-4 | P0 | 指引不误导是行为正确性的一部分（同构断裂 = 指引与判定矛盾） |
| R-2 | P1 | 字段完整性：缺失降级不阻断交付，但降级行为必须确定 |
| R-3 | P1 | 字段完整性：同 R-2 |
| R-5 | P1 | 消费方声明：缺声明则 skill 侧无契约入口，机械行为已由 R-1 覆盖 |
| R-6 | P1 | 契约权威落点：R-5 指针声明的前提 |

## 判据摘要

- R-1：pytest 阻断场景断言四字段存在且 `expected_fingerprint == code_fingerprint(dirpath)`；放行场景断言 `reverify is None`
- R-2：无装配面文件用例断言 `machine_pointer is None` 且 `allowed` 判定不变
- R-3：无 master ref 用例断言 `master_ahead_commits is None`
- R-4：三态投影用例（纯文档豁免 / 表态段畸形 / 声明面缺失）全绿
- R-5：`python skills/_shared/tests/check_skill_contracts.py` 退出码 0
- R-6：fixture 上跑引擎输出 JSON 含 `reverify` 字段，docstring 与实现一致（人工核对留痕）
- 整体：`python -m pytest skills/_shared/tests/ -q` 退出码 0；`openspec validate add-g3-reverify-guidance --type change --strict` 退出码 0

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
