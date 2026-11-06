# Proposal

## Why

验证流水线契约检查器（`skills/_shared/tests/check_verification_pipeline.py`）的锚点配对存在缺陷：`check_norm_refs` 把行内每个 `§锚` 绑给「锚点之前最近的 norm 引用」（`before[-1]`），不认路径边界。复合行（norm 引用与 `references/*.md` 路径及各自 `§锚` 同行）中，references 路径后的锚被误绑给 norms 文件，产生「章节锚不存在」假阳性 → unit RED → 合并门禁 G3 机械拦下。同一缺陷一天内两次发难：master 自身 admit 集成验证 unit 2 失败（`8e1e8eb` T2 记录，随即 `24fcb81` 拆行缓解并登记「真实修复另案」）；runner-go 堆叠分支（分叉早于拆行）继承复合行，在 2026-11-06 admit 被拦、两个过门禁 change 人质化。缓解只能救当次，欠账（另案）现予兑现。

## What Changes

- `check_norm_refs` 锚点认领语义改为**边界法**：行内任意路径类 token 终止前一 norm 引用的认领；每个锚点仅绑给「与本锚点之间无其他路径 token」的最近 norm 引用；无认领者则跳过校验（锚归属非 norms 路径，不在本检查器契约范围）
- 配对逻辑提取为可测纯函数（回归测试直接喂合成行，不依赖真实 skills 树），`check_norm_refs` 保留行走与读树职责
- 校验面**不变**：仍仅校验 norms 引用的章节锚（判据⑤契约文本零改动）；`references/*.md` 锚不纳入校验——扩面校验涉及全 skills 树 52 行新校验面，属潜在后续迭代，不在本 change（裁决：边界法，2026-11-06）
- 新增回归测试覆盖：复合行不再误报 / 单引用行行为不变 / 多引用行取最近 / 无认领跳过 / 真阳性保留（锚真缺失仍检出）

## Capabilities

### New Capabilities

（无——spec 机制已由 remove-specs 退役（`AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无——本 change 为检查器内部实现修复，无 spec 级行为变化；检查器契约（判据⑤文本）与 norms / 能力行为面零改动。）

## Impact

- **代码**：`skills/_shared/tests/check_verification_pipeline.py`（唯一实现文件）+ `skills/_shared/tests/test_check_verification_pipeline.py`（新增回归用例）。
- **装配面**：`.opencode/skills/_shared/tests/` 副本经 `local_copy_sync.py` 镜像同步入库（改动命中 `skills/`，镜像同步义务；验证的 skill = 本轮改的 skill）。
- **行为面**：仅消除假阳性——复合行写作从此合法（未来 norm 引用与 references 引用同行的合法复合行不再触发误报）；不新增任何校验面；master 现行树（`24fcb81` 拆行后）扫描结果零变化。
- **契约面零变更**：判据⑤、`skills/_shared/references/verification-pipeline.md`、norms/ 一律不动。
- **分支策略**：独立小分支（`feature/fix-anchor-line-pairing`，自 master `21f26f3` 分叉），与 runner-go 堆叠重生互不阻塞、互不人质。
