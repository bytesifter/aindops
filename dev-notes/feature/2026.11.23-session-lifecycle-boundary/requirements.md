# 迭代需求：session-lifecycle-boundary

- 分支：feature/session-lifecycle-boundary
- 批次：2026.11.23

## 需求清单

- R-1 宿主边界表随包契约：新建 `skills/_shared/references/host-boundary.md`，裁「对象 × 动作 × 机械执行归属」——行集覆盖 `lifecycle-object-contract.md` A 表全部对象类型，含三件套表头法默认值（判定权 AndOps / 执行权按格 / 事实权威宿主 / 失败态分流）、触达区逐格推敲、非触达区零例外确认、槽位消费映射（指针能力登记表）、策略参数禁入表。
- R-2 单一权威指针回写：`compatibility.md` §4「模型 / 工具」行展开为指针 + 触达区行名摘要；`lifecycle-object-contract.md` A/B 表增边界表 §锚指针注记，[禁止] 复述格值。
- R-3 行集机器守卫：新增 `check_host_boundary_rows.py`——对象行集 ≡ A 表闭集 ∪ 预留白名单（child-session，F-151 落地后摘除）、设施行旁路且 [禁止] 与对象重名、格值双口径校验（触达区闭集 / 非触达区禁宿主通道漏入 + 零例外确认义务断言）。
- R-4 分发面一致：权威源根 `skills/` 改动后副本 `.dsh/skills/` 经 copy-sync 同步，`check_skill_copy_sync` 绿。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 全台账最高分（F-93 组证明 P0 收益型改动优先级可行）；D-19 / F-151 / F-95 三项 change 的共同前置，无它下游裁决无锚 |
| R-2 | P1 | 单一权威纪律（AGENTS.md §六.7），漂移即双权威失配 |
| R-3 | P1 | 全量行集的可维护性兑现（D4），人工记忆不可靠 |
| R-4 | P1 | 随包分发面纪律（§4.4），副本失配 = 运行期读旧契约 |

## 判据摘要

- R-1：文件落盘且行集守卫 `python skills/_shared/tests/check_host_boundary_rows.py` rc=0（A=26 / 对象行 27（预留 1）/ 设施行 2）；负样例删行即红。
- R-2：compatibility.md §4 含边界表指针与触达区行名清单；lifecycle-object-contract A/B 表引言含指针注记；`check_docs.py` / `check_norms.py` 绿。
- R-3：正样例 rc=0；沙箱负样例（删行 / 非触达区注入宿主通道）各报红一次。
- R-4：`python skills/_shared/local_copy_sync.py` 镜像数 > 0 且 `check_skill_copy_sync.py` rc=0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 宿主边界表为纯新增面，A/B 表仅增指针注记，既有行为不变 | 否 | 无 |

## 实施发现（验证报告同步留痕）

- `check_lifecycle_object_list` 存量红 17 处（`2026.11.22-docs-restructure/lifecycle.json` 实例数据，master 同态）——非本迭代引入，收口提请台账登记。
- 宿主能力槽位缺口（create_worktree / schedule / subagent 编排 / 子会话归档未入能力登记表）——已记边界表 §五，交登记表维护者收编。
