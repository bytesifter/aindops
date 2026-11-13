# 迭代技术方案：fix-integration-evidence-integrity

- 分支：feature/fix-integration-evidence-integrity
- 批次：2026.11.13

## 背景与约束

- 指纹单一权威 = `worktree_merge_check.code_fingerprint`（`git ls-tree -r HEAD` 剔路径段后 sha256）；入口 `fingerprint()` 委托调用，[禁止] 另行实现。
- 既有排除判据（checker 注释）：证据自身入库不得使证据失效；治理报告非被测代码；三件套是被验证对象、必须留树内。
- 入口 `evidence_root()` master 分支按调用时刻现造 `governance/<ts>/evidence`；`EV_ROOT` / `EV_LATEST` 环境覆盖钩子已存在但 `verb_test` 无条件覆盖外部值（:1059-1062）——环境值进不来。
- change 工作台产物（proposal / design / tasks）与本三件套同仓；change 单主题边界 [禁止] 折叠其他台账项。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | `FINGERPRINT_EXCLUDES` 扩 `docs` / `articles`（路径段匹配不变） | 两面均为交付内容、非被验证对象（G3 判定面与全部测试不消费），与 `archive` 段同类防御语义一致 | 只扩 `docs`：articles 同类只差一次实测触发，一并扩避免二次立项；连扩 `openspec/changes/` 活跃目录与台账单文件：无实测失败不扩，注释记 considered-deferred |
| D2 | 环境值优先进 `evidence_root()`：双段显式完全采用（跳过迭代解析），缺省段按分支形态推导补齐，全缺省 fallback 不变 | 钉目录即显式声明证据面；机制零新增（verb_test 零改动，调用点单一） | admit 侧硬传参绕过入口：跨缝传 env 已是既有形态；改 `verb_test` 判断分支：调用点唯一，函数内聚更简单 |
| D3 | 一轮 T2 一个目录 = integration-standards §九 契约义务（[必须] 同一显式 `EV_ROOT` / `EV_LATEST`，[禁止] 逐层各自解析） | admit 是轮次唯一持有者（报告目录名 = 轮次时间戳）；入口无轮次概念推导不出 | 入口推导稳定目录：无轮次键，否；复用最新 governance 目录：并发歧义危险，否 |

## 关键取舍

- 排除面扩大使「代码相同但文档不同」的树共享指纹——接受：语义正确（同代码树 = 同证据有效面），三件套仍留树内，验证承诺面不缩。
- T2 显式 `EV_ROOT` 无机械门禁——接受：与分层执行顺序等编排义务同一执行模式（AI 编排 + 收口报告留痕）；误用最多退回旧状（目录分裂），无额外损害。
- 既有治理档案袋证据不回改——历史快照语义，排除面扩大不复活旧证据（寻址仍按指纹相等）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
