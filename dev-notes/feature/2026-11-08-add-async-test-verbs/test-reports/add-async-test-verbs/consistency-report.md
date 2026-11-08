# change↔代码一致性核对报告（consistency-report）

> and-feature-qualify 步骤 4 产物；只读核对（openspec-verify-change 工作流 + openspec validate）；档位 `profile=delivery`。
> 核对对象 = 前置门禁口径重取的 change 列表（本步重取，不复用门禁时刻快照）。

## 结论字段

**本核对的退出判定：可复核 CRITICAL 数：0**

## 核对对象（本步重取）

| change | source | 任务完整性 | validate |
|--------|--------|-----------|----------|
| add-async-test-verbs | branch（当前分支命名命中） | 17/17 complete | valid |
| adjust-iteration-batch-granularity | diff（分支相对 master 的 diff 命中） | 8/8 complete | valid |

两 change 均声明 `skip_specs`（本体系 §六.9：openspec/ 仅作变更工作台不设 specs，零 deltas accepted）。

## Finding 分组

### CRITICAL（带 `<file>:<lines>` 证据 → 停下；无 → 记账）

无。

### WARNING

无。

### SUGGESTION

无。

## 分维度判定记录

### add-async-test-verbs

| 检查 | 判定 | 依据 |
|------|------|------|
| Task Completion | 通过（17/17） | openspec instructions apply progress=17/17，state=all_done |
| Spec Coverage / Requirement Implementation Mapping / Scenario Coverage | **Not applicable** | `.openspec.yaml` skip_specs=true（零 deltas——本体系变更工作台形态，无 spec 级行为变更声明） |
| Design Adherence | 通过 | D1-D9 决策逐条对照实现：D1 句柄形态（契约 (8-a)/(9-a) 断言 + 真机句柄 fp8 一致）、D2 rc 词汇四态（(10-a) 断言）、D3 轮询回放去重（(10-d)）、D4 心跳两形态（(10-b)/(10-c)）、D5 B2 双腿（(10-d) + 真机谱对照 spike）、D6 一次性域嵌套 ns + GC 挂点（(9-b)/(11-a)/(11-c)）、D7 defaults 两键（5.2 消费链证明）、D8 底座拆分（(8) 组 + (7) 组回归等价）、D9 离线桩组（(8)-(11) 本体）；116 断言机械面覆盖，真机批跑补外部效度 |
| Code Pattern Consistency | 通过 | verb_* 函数形态 / def_deploy_key 默认值接线（沿 def_key 既有模式）/ log-die 报错面 / 桩数据形态出处注释纪律，均与 deploy.sh 既有模式一致 |

### adjust-iteration-batch-granularity

| 检查 | 判定 | 依据 |
|------|------|------|
| Task Completion | 通过（8/8） | openspec instructions apply progress=8/8，state=all_done |
| Spec Coverage 等 | **Not applicable** | skip_specs=true（同上） |
| Design Adherence | 通过 | D1 受理日批次（模板与 docs 迁移提交 `07ddff9`）；D2 两正则收紧（`skills/_shared/dev_notes_layout.py` / `worktree_merge_check.py` 在 diff）；D3 `iter_dir()` 日粒度（deploy.sh 在 diff，契约 (6i) 组覆盖日格式命中 / 页脚确认 / fail-closed / 回落报缺）；D4 存量边界条款（norms/AGENTS-docs.md 在 diff）；D5 iter_dir 最小场景组（(6i) 组）；D6 双 change 同迭代承载（本迭代目录即现行形态） |
| Code Pattern Consistency | 通过 | pytest 套件随 change 同步更新（test_dev_notes_templates.py / test_worktree_merge_check.py 在 diff），模板骨架与受限解析器同源 |

## 判定依据说明

- 两 change 的 spec 依赖检查（Spec Coverage / Requirement Implementation Mapping / Scenario Coverage）为 **Not applicable**（skip_specs 声明、零 deltas），不计入 skipped-check 与归档就绪度评估。
- 本核对为只读，未修改任何代码或 change 产物。
- 本报告 [禁止] 作为 and-feature-admit 合并门禁（G3）输入——G3 只消费分层证据的 summary.json。
