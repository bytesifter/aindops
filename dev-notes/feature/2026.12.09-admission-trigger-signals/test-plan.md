# 迭代测试计划：admission-trigger-signals

- 分支：feature/admission-trigger-signals
- 批次：2026.12.09

## 覆盖取舍

- 改动面 = 根 `AGENTS.md`（§六 重写 + §2.2 两处）· `norms/core/AGENTS-norm-authoring.md`（新增）· `norms/agents-defaults.yaml`（`triggers:` 与 `admission:` 两段）· `norms/flow/AGENTS-workbench.md` §一 · `norms/core/AGENTS-project.md` §5.3 · `skills/_shared/tests/` 两个新 checker 与其单测 · 两份 skill references 的报告模板行。
- **R-1 / R-2 / R-3（§六 二分、细则文件、中间档落点）**：判据落在静态守卫（`check_norms` 的锚解析 / 元数据 / 层归属与 `check_norm_map` 三方对拍）上，无需运行时证据；成本最低的一层即可承载。
- **R-4（触发信号）**：`check_trigger_load.py` 的取值面解析、glob 匹配、`declared` 提取与边界错误全部由 unit 覆盖（8 用例）；其与 §2.2 触发行的一致性用一次手工对照实跑承载。
- **R-5 / R-6（准入判据与轻量通道）**：`check_lightweight_channel.py` 的四项硬判（trailer / 白名单 / 阈值 / 行为契约面）由 unit 覆盖（9 用例），并以「合规样例 rc=0 / 违规样例 rc=1」的双向实跑作为判据自洽锚；该类判定是纯 git 事实 + 取值面比对，不依赖运行实例。
- **R-7（「开发工作」定义）**：判据是文本互指 + `check_norms` rc=0，静态守卫承载。
- systest 层的候选面：两个 checker 消费 `norms/agents-defaults.yaml` 取值与 git 提交事实，行为面与仓内既有 checker 套件同构；是否单列由「验证成本 x 风险」决定。
- e2e 层：不涉部署 / 目标机 / 运行实例，无端到端面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "程序面改动（根 AGENTS.md + norms/ + skills/）含两个新增 checker 与其 17 个单测；人判：三层全 needed 从严（同 relocate-workbench-norm 先例，程序面从严）；确认人：用户；2026-12-09"
  - layer: systest
    stance: needed
    reason: "同从严口径：本轮触及 skills/_shared 与规范体系，经标准入口在目标测试环境取证；确认人：用户；2026-12-09"
  - layer: e2e
    stance: needed
    reason: "同从严口径；整项目一份 e2e 义务，接受该层证据成本；确认人：用户；2026-12-09"
```

## 通过标准

- **R-1 / R-2 / R-3（§六 二分与细则文件）**：`check_norms.py .` rc=0（errors=0，`norm-ref-direction` warnings 不超过 11 基线）、`check_norm_map.py .` rc=0（49 件 / 49 行）、`check_bom_free.py .` rc=0；§六 段字节 ≤3,200 且降幅 ≥40%（实测 3,166 / −45.1%）；`§六.8 Q1` 引用点全部可解析。
- **R-4（触发信号）**：`python -m pytest skills/_shared/tests/test_check_trigger_load.py -q` 全绿（8 passed）；`check_trigger_load.py --paths AGENTS.md` 输出含 `norms/core/AGENTS-norm-authoring.md`；`--base origin/master` 的 expected 与 §2.2 触发行手工对照一致。
- **R-5 / R-6（准入判据与轻量通道）**：`python -m pytest skills/_shared/tests/test_check_lightweight_channel.py -q` 全绿（9 passed）；双向实跑 = 合规样例（`docs/` 一文件 5 行 + trailer）rc=0、违规样例（`norms/` 两文件 + trailer）rc=1。
- **R-7（「开发工作」定义）**：`check_norms.py .` rc=0 且 `AGENTS-project.md` §5.3 定义句与 `AGENTS-workbench.md` §一 互指锚可达。
