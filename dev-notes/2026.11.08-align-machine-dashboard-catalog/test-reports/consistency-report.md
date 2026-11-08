# change↔代码一致性核对报告：align-machine-dashboard-catalog

- **结论字段**：可复核 CRITICAL 数：**0**
- **档位（profile）**：delivery
- **核对时间**：2026-11-08
- **核对方式**：openspec 自带核对能力（`openspec-verify-change` 工作流，只读）；逐 change 由宿主喂入，[禁止] 内部交互式选择
- **核对入参**：本步**重取**的前置门禁口径 change 列表（`_shared/worktree_branch_changes.py`，于固化 `77ab7f6` + 同步主干 `2905bda` 后重取）：

  | change | 任务 | source | 判定 |
  |--------|------|--------|------|
  | `align-machine-dashboard-catalog` | 14/14 | branch | complete |

- **openspec 状态**：schema `spec-driven`；`specs` 工件 `status: skipped`（`.openspec.yaml` 声明 `skip_specs: true`，本项目 `openspec/` 只作变更工作台、不设 specs，见 `AGENTS.md` §六.9）；`proposal` / `design` / `tasks` 均 `done`；`openspec validate --strict` 输出 `Change 'align-machine-dashboard-catalog' is valid`。
- **边界声明**：本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入；G3 只消费分层证据的 `summary.json`。

## 一、Summary Scorecard

| 维度 | 状态 |
|------|------|
| Completeness | **14/14 任务完成**；spec 工件按 `skip_specs: true` 跳过 → Spec Coverage / Requirement Implementation Mapping / Scenario Coverage **Not applicable**（变更声明零 spec 级行为变化） |
| Correctness | **Not applicable**（`skip_specs: true`，无 ADDED/MODIFIED 需求可映射；行为规则正文落 `machine-standards.md` §4.12 / §4.13，非 spec delta） |
| Coherence | Design Adherence：D1–D7 **逐条落地**；Code Pattern Consistency：**符合**（lib 头注释 / 无 `set -e` / 测试脚本 `pass`/`fail` 计数体例与前例同构）；1 条 WARNING（D4 实现多出「集合已一致则跳过迁移窗口」分支，design 未回写） |

## 二、CRITICAL

无（0 条）。

## 三、WARNING（记账，不阻断）

### 3.1 D4 迁移分支未被 design 覆盖（无行为冲突）

- **内容**：design D4 写「写入前 `rm -f` 清空 → 等 §12s → 重写」；实现多出一个幂等分支：当暂存集合与目标目录文件集合已一致时不进入迁移窗口（只做 `cp -f`）。
- **位置证据**：
  - 声明：`openspec/changes/align-machine-dashboard-catalog/design.md:64-70`
  - 实现：`skills/and-machine-manage/scripts/provision/configure-monitor.sh:518-528`（`desired` / `current` 比较 + `跳过迁移窗口`），写集合在 `:529`
- **判定**：**非行为冲突**。uid 变更时文件集合必然不同，仍走「清空 + 等 12s」路径；集合一致时跳过只减少无意义不可视窗口，且保持幂等。属实现优于设计的取舍，未改变 D4 的孤儿防护目标。
- **建议**：合并前把 design D4 的「每次写入前清空」改述为「集合不一致才进入迁移窗口」，避免下一位读者把实现读成偏离。本轮按 verify-standards §三「WARNING 记账继续」处理，不改代码（改 design 会使已取证指纹失效）。

## 四、SUGGESTION（记账）

| 条数 | 要点（位置证据） |
|------|------------------|
| 1 | `dashboard_domain()` 位于 `monitor-dashboards.lib.sh:36-45`，域映射与清单表同行信息分置两个位置（表 5 行 + case 5 分支）。若新增看板忘改 case，tags 会静默落 `misc`。建议让清单表直接携带 domain 列，或由测试断言「每个 uid 的 domain 不为 misc」（现测试未覆盖 `misc` 兜底）。证据：`skills/and-machine-manage/scripts/lib/monitor-dashboards.lib.sh:36-45`、`skills/and-machine-manage/tests/dashboard-catalog.test.sh:39-45` |

## 五、逐条决策核对（D1–D7）

| 决策 | 落地证据 | 判定 |
|------|----------|------|
| D1 命名面单一定义 | `monitor-dashboards.lib.sh:15-21` 五行动表（uid / 标题）；folder 于 `configure-monitor.sh:344`；tags 五项于 `:376`（上游）与 `:400` / `:466`（自产）；description 于 `:377` / `:399` / `:465`；文件名 `<uid>.json` 于 `:378` | 落地 |
| D2 revision 固定 | `norms/agents-defaults.yaml:213-214`；`prepare-monitor.sh:93-98`（`/revisions/${rev}/download`、`<id>-r<rev>.json`）；`dashboard_revision()` fail-fast 于 `monitor-dashboards.lib.sh:25-33` | 落地 |
| D3 清单表随 payload 分发 | `provision.sh:201-206`（两个 monitor payload 同一 prelude）；`prepare-monitor.sh:88-89` 与 `configure-monitor.sh:360-365` 共用同一表 | 落地 |
| D4 迁移窗口 | `configure-monitor.sh:515-529`（清空 + `sleep 12` + 迁移窗口日志）；集合一致时跳过（见 §三.1） | 落地（有记账偏离） |
| D5 jq 改写 | `configure-monitor.sh:88-91`（apt 依赖 + 缺失即 die）、`:372-378`（jq 改写四字段、其余原样） | 落地 |
| D6 自产只改标题 | `configure-monitor.sh:397-400` / `:463-466`（uid 保持、标题改、description 承载来源）；面板 `expr` 未改（`dashboard-catalog.test.sh:140` 断言原样保留） | 落地 |
| D7 一致性由测试守住 | `tests/dashboard-catalog.test.sh`（清单 5 行 / uid 唯一 / 前缀 / revision / 无 `latest` / folder / jq / 迁移窗口 / 自产标题 / 真实形状改写） | 落地 |

## 六、核对结论

- 可复核 CRITICAL 数：**0**；WARNING 1 条（D4 design 未回写，非行为冲突）；SUGGESTION 1 条。
- spec 依赖检查按 `skip_specs: true` 判 **Not applicable**，不计为「未核对」。
- 按 `references/verify-standards.md` §三 / §七：无带 `<file>:<lines>` 证据的 CRITICAL → 不触发「目标塌」，继续闭环。

**最后更新**：2026-11-08
**版本**：1.0
