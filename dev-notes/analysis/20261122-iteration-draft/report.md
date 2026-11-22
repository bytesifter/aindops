# 迭代三件套草案报告（2026.11.22-skill-evidence-engine）

- 时间：2026-11-22 12:0x
- 生成者：and-iteration-draft（draft 模式）
- entry_fingerprint：`{"branch":"feature/skill-evidence-engine","worktree":"D:/code/andops/.agents/worktrees/skill-evidence-engine","host":"win32-local","session":"N/A（宿主不支持会话映射）"}`

## 一、输入

| 来源 | 内容 |
|---|---|
| 迭代目录 | `dev-notes/feature/2026.11.22-skill-evidence-engine/`（页脚由本草案第一次建立；原目录只有 `test-reports/bootstrap-judgement.json`） |
| change 工件 | 五个 change 的 proposal / design / tasks（`openspec/changes/`） |
| diff 范围 | `master...HEAD`（含 3 个提交：实施、merge master、phantom 修复） |
| 台账 | F-139/F-67/F-109/F-81/F-98/F-105/F-101/F-66/F-133/F-120/F-92/F-143（本批承接）+ F-78（无承接，规划先行） |

## 二、派生映射

| 三件套条目 | 来源 |
|---|---|
| R-1 门禁口径 + 判定器身份 | F-139 / F-67（`make-fingerprint-scheme-comparable` D1/D2/D4） |
| R-2 bootstrap 通道 | F-139（同 change D3）；F-143（复核入口双可达，D4） |
| R-3 收口证据合规 | F-98 / F-105 / F-66（`closeout-evidence-chain` D1/D2/D4） |
| R-4 T2 unit 隔离 | F-101（同 change D3） |
| R-5 台账写链 | F-133 / F-120（`ledger-write-chain` D1/D2/D3） |
| R-6 副本可见 | F-92（`make-copy-sync-visible` D1/D2） |
| R-7 携带集 phantom | F-78（`fix-completeness-named-phantom` D1/D2/D3） |
| design D1–D8 | 五个 change 的 design 决策合并去重 |
| test-plan 覆盖取舍 | 按「验证成本 × 风险」：unit 主、systest 次、e2e 待裁 |

## 三、人的唯一确认点（待填）

```
layer_stances:
  - layer: unit      -> 建议 needed（纯函数判据改动，成本最低、回归价值最高）
  - layer: systest   -> 建议 needed（入口动词链，须在目标机 101 执行位跑）
  - layer: e2e       -> 建议可议（分钟级；若 not_needed 须写可复核理由）
```

**当前状态**：`test-plan.md` 的表态段仍是模板槽位（`<needed / not_needed>`），未代填。按 `AGENTS-test.md` §1.3「未表态 = 未豁免（从严）」，此刻门禁会视同三层全 needed。

## 四、结构检查（引擎 `docs_triad`，ref=HEAD）

```
requirements = ok
design       = ok
test-plan    = ok
cross_refs   = ok
reasons      = []
```

## 五、未覆盖项与偏差

1. **F-78 承接面**：该行台账为「待修且无承接」，本迭代直接实施（人下发 apply），属规划先行；admit 关闭时需人工补关或 master 侧补承接三段。
2. **执行位**：`deploy.sh check` 的「kubectl 不可用」是本机执行侧判据；已核实目标机 101 正常（`kubectl get nodes` Ready 27d、registry 200、base clone 在位）。部署与 systest/e2e 必须在目标机执行位跑。
3. **证据**：本 skill 不产证据；`test-reports/latest/**` 由 `and-feature-qualify` 产出。
4. **历史文件**：迭代 README 为首次建立（原无页脚），不存在覆盖冲突；三件套同为首次创建。
