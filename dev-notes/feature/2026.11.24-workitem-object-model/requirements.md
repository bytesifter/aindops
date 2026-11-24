# 迭代需求：workitem-object-model

- 分支：feature/workitem-object-model
- 批次：2026.11.24

## 需求清单

- R-1 台账引擎改为册注册表单一权威：册键 → 投影文件 / 编号前缀 / 开放行键 / checker 单点声明，render / replay / query / stats / dispatch-plan / precommit / append 提交一律按册集合遍历，消除散落的 `("F","D")` 元组。
- R-2 新增 M（里程碑）册：`dev-notes/milestones.md` 可渲染、可重放、可查询、可统计、可派发，十列开放表与五列索引段由 `check_milestone_ledger.py` 守卫。
- R-3 新增 `retype` 事件：重定类型保留编号（改前缀），append-only 追加，源册投影移除、目标册投影落行，目标册重号拒绝。
- R-4 存量全量甄别：开放行逐行判 F / D / M（另标 T 候选），产出清单（108 行，M 候选 6、T 候选 3、保持 99）并给出执行位置交接口径。
- R-5 台账规范与文档同步：`AGENTS-docs.md` §1.8 白名单扩到四处、`layout.dev_notes` 增两册、`objects.md` 治理对象补 M/T、台账四 skill 的册闭集与 `and-workitem-grade` 的「T 不适用」、证据指纹排除面增 `milestones.md`。
- R-6 新增 T（任务）册：`dev-notes/tasks.md` 六列开放表（无评分列）、`待办` / `进行中` 状态闭集、终态入索引、`check_task_ledger.py` 守卫「关联」跨册可解析。
- R-7 T 不参与定级与派发：`dispatch-plan` 的册集合排除 T，`and-workitem-grade` 对 T 停并提示。
- R-8 触碰路径声明面：change `proposal.md` 支持 `## 触碰路径` 机器可解析小节，`AGENTS-openspec.md` 声明该约定及回退口径。
- R-9 `dispatch-plan` 增 `parallel` 段：在途批次路径集（声明 / payload / 派生）与候选路径集比对，输出 `conflicts` / `batch_conflicts` / `suggestion`。
- R-10 并行判定留痕：`dispatch` 事件 payload 支持 `触碰路径集` / `并行判定` 两键，并在后续取数时读回。
- R-11 派发呈现义务：`and-workitem-dispatch` 第 2 步必须呈现并行判定与冲突路径，并给合批 / 拆批建议（判定不阻断）。
- R-12 规范裁决：`AGENTS-openspec.md`「分支兜底」增批次派发例外（判据三条），单 change 规则保留，派发标准只留指针。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 本次必达：后续三册全部依赖册注册表，缺则其余需求无法落地 |
| R-2 | P0 | 本次必达：M 册是本迭代两条台账需求的载体之一 |
| R-3 | P0 | 本次必达：重定类型是「保留编号」的唯一机械通道，缺则甄别清单无法执行 |
| R-4 | P1 | 产出为判定清单 + 交接记录，可由人在 master 侧执行，失败不破坏引擎 |
| R-5 | P1 | 规范同步随 R-1/R-2/R-6/R-7 交付，属一致性面；漏改由 checker 暴露 |
| R-6 | P0 | 本次必达：T 册是四对象模型的另一半 |
| R-7 | P0 | 本次必达：若不排除，T 行会污染派发取数与定级语义 |
| R-8 | P0 | 本次必达：并行判定的声明面，缺则判定永远回退 derive |
| R-9 | P0 | 本次必达：判据本体；错判即重演 F-132 合并冲突 |
| R-10 | P1 | 留痕为增强面，缺则下批重新派生，不阻断当批派发 |
| R-11 | P1 | skill 呈现义务，属流程约束；漏写由契约守卫与评审暴露 |
| R-12 | P1 | 纯规范裁决，文本改动；错则批次派发在规范下重新不可达 |

## 判据摘要

- R-1：`git grep '"F", "D"' skills/_shared/scripts/ledger/ledger.py` 0 命中；`pytest skills/_shared/tests/test_workitem_ledger.py` 全绿。
- R-2：`ledger.py render --root .` 生成 `dev-notes/milestones.md`；`check_milestone_ledger.py` rc=0；`precommit` 含 M 册前缀。
- R-3：单测构造 D→M 往返，两册投影与期望一致；目标册同号时 `append` 返回 invalid 且事件未落盘。
- R-4：清单行数 = `ledger.py stats` 开放行总数；表 A 6 条、表 B 3 条、表 C 99 条；移交条目写入迭代 README 与 change tasks。
- R-5：`check_norms.py .` rc=0；`check_skill_contracts.py` 0 命中；`test_worktree_merge_check.py -k fingerprint_excludes_parity` 通过。
- R-6：`ledger.py render --root .` 生成 `dev-notes/tasks.md`；`check_task_ledger.py` rc=0；四 checker `precommit` ok。
- R-7：`dispatch-plan` 候选与 rejected 中无 `T-*`（单测断言）；`and-workitem-grade` SKILL 明示 T 不适用。
- R-8：`touch_paths()` 对含小节 change 返回路径、对缺小节返回 None、对正文里的行内同名提及不误判（单测）。
- R-9：`dispatch-plan` 输出含 `parallel` 四键；冲突判定单测（declared 交集→conflict_hint、零交集→parallel_ok、空集→undeclared）。
- R-10：`validate_event` 放行两键；`parallel.in_flight[].source == "payload"` 单测通过。
- R-11：`check_skill_contracts.py` 0 命中；SKILL 第 2 步含「并行判定 + 冲突路径 + 合批 / 拆批建议」文本。
- R-12：`AGENTS-openspec.md` 检索「批次派发例外」命中且判据三条齐备；`check_norms.py .` rc=0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有经 `and init/update` 安装本体系的下游项目 | 新增 `dev-notes/milestones.md` 与 `dev-notes/tasks.md` 两本台账（或 checker 对缺失册改为「跳过并记因」）；`AGENTS-docs.md` §1.8 白名单与 `layout.dev_notes` 随分发更新 | 是 | 待立（建议 `seed-ledger-pages-on-update`）：现状 `precommit` 在缺册时 rc=2，下游升级后会直接红 |
