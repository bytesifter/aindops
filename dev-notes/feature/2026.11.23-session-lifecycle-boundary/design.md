# 迭代技术方案：session-lifecycle-boundary

- 分支：feature/session-lifecycle-boundary
- 批次：2026.11.23

## 背景与约束

- 宿主原生能力（worktree 创建 / 会话归档 / 定时触发 / 子代理编排）与环境环治理语义的边界此前仅一行「模型 / 工具：宿主所有，AndOps 不拥有」（`compatibility.md:75`），无对象级判据；三类失配症状已登记（F-95 事实权威错位 / F-151 通道与模型缺口 / D-19 触发面悬置），D-31 为三者共同前置。
- `skills/_shared/` 是随包复制分发面：权威源 = 根 `skills/`，副本 `.dsh/skills/` 经 copy-sync 同步（`check_skill_copy_sync` 守卫）。
- `lifecycle-object-contract.md` A 表闭集有 checker 断言（`check_lifecycle_object_list.py`）；本仓不设 specs（AGENTS.md §六.9），change 走 `skip_specs: true`。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 动作级划线：机械层让渡宿主通道，裁决层（何时 / 凭何证据 / 是否允许）AndOps 坚守，事实权威在宿主 | 与 B 表 `executor` 列同构；F-95 / F-151 / D-19 症状全是「裁决层用了不可信事实 / 缺通道」 | 对象级硬切否决——`archive-session` 已是「裁决 AndOps + 执行宿主」混合态，硬切会使 B 表失真 |
| D2 | 表头法默认值 + 例外格：人只写例外格，全量行义务收缩为逐行确认 | 25 行 × 6 列逐格手填必腐化 | 全格手填否决——维护成本不可持续 |
| D3 | 落点 = 随包契约 `skills/_shared/references/host-boundary.md` | 机械消费方全在目标项目现场消费分发副本 | norms 否决（强绑宿主实况、事实随宿主漂移无版本线）；docs/architecture 否决（目标项目现场不可达） |
| D4 | 行集守卫独立脚本 `check_host_boundary_rows.py`；对象行集 ≡ A 闭集 ∪ 预留白名单，设施行旁路 | 侵入面最小（不并入 lifecycle checker）；两态白名单（child-session）随 F-151 摘除 | 并入 `check_lifecycle_object_list.py` 否决——两份契约两个 checker，失败定位更清晰 |
| D5 | `blocked-host` 不进静态归属格：宿主无通道 = `N/A（理由）`，通道补齐后按能力协商升「宿主通道」 | 归属格四值闭集纯净（谁执行），可用性演化走槽位与协商（怎么升），两轴不混 | 格内嵌 blocked-host 否决——混淆「谁执行」与「通道可用性」 |
| D6 | 宿主能力槽位以指针消费 `inventory-contract.md` 能力登记表，本表只记消费映射 + 缺口发现 | 槽位（能不能做）已有唯一权威，复述即双权威 | 边界表内建独立实况表否决——单一权威纪律（AGENTS.md §六.7） |

## 关键取舍

- 全量行集（人裁决）换完备性，代价以「表头法 + 行集守卫 + 非触达区模板化」内化；非触达区 23 行机械化呈现，逐行确认义务由守卫断言兜底。
- 台账原拟「边界表入 compatibility.md §4」随全量裁决改为「指针 + 行名摘要」，全量表落随包契约——台账行去向已在本迭代页脚 change 清单内承载，语义偏移已留痕。
- 触达区行集 = 3 生效对象 + 1 预留 + 2 设施行：scheduled-trigger / subagent-orchestration 非 A 表对象，以「种类=设施」标注入表（D-19 / F-151 立项时裁决是否升格）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | A/B 表仅增指针注记，闭集与断言不变 | 否 | 无 |
