# 改绑 101 硬编码假设静态检索留痕（rebind-andops-machine-101-temp 任务 3.1）

- 时间：2026-11-08（本 change apply 会话就地执行）
- 执行位置：rebind worktree（feature/rebind-andops-machine-101-temp @ 307fdf7）
- 检索对象：与 11-06 反向——本分支把缺省指针 115 → 101，故检索全仓对 **115（`192.168.31.115`）** 的硬编码假设；101 侧假设已在 11-06 先例 `dev-notes/analysis/20261106-rebind-115-hardcode-sweep.md` 全量裁决（保留件均按意图维持）
- 检索范围：本分支全仓（`git grep`，排除 `.git`；历史面单独分类）
- 检索词：`192.168.31.115`（IP 硬编码）、`machines/115` / `115.env` / `active.*115`（指针与机器名假设）
- **结论先行：实现面零需改**——生产代码（`deploy/` `norms/` `docs/` `cli/`）与技能实现面零命中 115 假设；全仓唯一非历史保留命中 = `115.env` 本体声明（改绑≠删机，回程 change 翻回 115 时即其恢复时刻）；测试内指针引用均为自建 fixture 写值（指针值无关，不读缺省指针）。

## 一、IP 硬编码命中分类与裁决

| 类 | 落点 | 命中数 | 裁决 | 依据 |
|----|------|--------|------|------|
| A1 本体声明 | `.opencode/machines/115.env`（HOST / REGISTRY / BUILD_HOST） | 3 | **保留** | 115 为机器声明面实体，临时改绑不改机（`.opencode/machines/active` 才是指针）；回程 change 翻回 115 时直接复用，零重建 |
| A2 历史证据 | `dev-notes/**`（governance / analysis / test-reports 等） | 多处 | **保留（历史证据不改）** | 证据记录当时事实；AGENTS-docs 历史面不变更原则 |
| A3 归档工作台 | `openspec/changes/archive/**`（rebind-andops-machine-115 等归档件） | 多处 | **保留（归档只读）** | 已归档 change 是历史决策记录 |
| A4 本 change 工作台 | `openspec/changes/rebind-andops-machine-101-temp/{proposal,design,tasks}.md` | 3 | **保留（任务描述自身）** | 均为任务 3.1 / 3.2 对检索词的字面引用，非实现假设 |

## 二、机器名 / 指针假设命中与裁决

| 落点 | 命中 | 裁决 |
|------|------|------|
| `skills/and-machine-manage/tests/check-host-baseline.test.sh:37-38` | 自建临时仓写 `active=101` + `101.env`（fixture） | **保留（fixture）**——自建临时仓、指针写值自带，不读缺省指针，对本次翻转不敏感 |
| `skills/and-machine-manage/tests/check-ingress-probe.test.sh:38-39` | 同上（fixture） | **保留（fixture）**，同上 |
| `skills/and-machine-manage/tests/owner-gate.test.sh:85,143` | 注释注入面说明；按名直读真实 `101.env`（剥离 `OWNER_GATE` 后复制进临时仓） | **保留**——按名直读、非指针读取；本分支指针翻回 101 后输入与缺省机一致。沿 11-06 登记的文件名级依赖观察项不变（回程 change 需复验，见下） |
| `skills/and-machine-manage/tests/provision-dag.test.sh:17` | 注释提及 101.env 注入面 | 注释，保留 |
| `skills/and-machine-manage/tests/registry-ui-surface.test.sh:5,25` | 注释提及 `machines/active` 解析语义 | **无假设**（指针语义描述，非写值） |
| `skills/and-env-ready/tests/read-face-contract.test.sh:29` | 自建临时仓写 `active=test`（fixture） | **保留（fixture）**——指针值无关 |
| `skills/and-env-ready/**`、`skills/and-env-tidy\|admit\|qualify` | 均为指针语义描述 | 无假设 |
| `deploy/` `norms/` `docs/` `cli/` | **零命中** | 生产面无机器绑定 ✓ |
| `deploy/tests/` | 零命中（静态检索） | 无机器绑定 ✓；动态路径由任务 3.2 目标机套件实证 |

## 三、遗留观察项（不在本 change 处理）

1. `owner-gate.test.sh:143` 对 `101.env` 的文件名级依赖（11-06 已登记）：按名直读不受指针影响，过渡期与回程后均成立；唯一失效场景是未来删除 `101.env` 本体（不在任何在途 change 范围）。
2. 回程 change（115 恢复后翻回）执行 3.1 时应复刻本检索（检索对象换回 101 假设），并复验上条观察项。

## 四、检索命令留痕

```bash
git grep -n '192\.168\.31\.115' -- deploy/ norms/ docs/ cli/ skills/ ':!skills/*/tests/'   # 空（实现面）
git grep -l '192\.168\.31\.115' -- ':!dev-notes' ':!openspec'   # 仅 .opencode/machines/115.env
git grep -n -E 'machines/115|115\.env|active.*115|115.*active' -- '*.sh' '*.py' '*.md' '*.yaml' ':!dev-notes' ':!openspec'   # 空
git grep -n -E '115\.env|192\.168\.31\.115' -- skills/ deploy/ .opencode/skills/   # 空
git grep -n 'machines/active' -- skills/and-machine-manage/tests/ skills/and-env-ready/tests/ deploy/tests/   # 上表 fixture 五件
git grep -n '101.env' -- 'skills/and-machine-manage/tests/'   # 上表 fixture / 按名直读件
```

**最后更新**：2026-11-08
**版本**：1.0
