# Design: define-openspec-admission-criteria

## Context

动机与范围见 `proposal.md`。约束：

- **判据唯一权威**：`AGENTS-workbench.md` §一「适用场景」是准入判据的现行唯一权威（该文件 §一 自带「本小节是边界表述的唯一权威源」声明）；补判据只能改这一处，不得在登记 / 派发 / 收口侧各写一份（§六.7）。
- **既有反向约束**：`AGENTS-project.md:216`「[禁止] 直接向 master 提交开发工作」——「开发工作」未定义是两侧合规的直接成因。
- **既有先例（非 change 直提 master 已存在）**：台账写动作由 `ledger.py append` 在 master 侧独立提交（D-12 裁决），从不开 change。轻量通道本质是把这一既有事实一般化并机械化，不是新造路径。
- **门禁现实**：红树禁止入库（F-44 裁决）、收口链要求证据。轻量通道若绕过 checker 即等于开洞。
- **共享触碰面**：同树 `add-trigger-mechanical-signals`（D-35）已建 `norms/agents-defaults.yaml` 的 `triggers:` 段承载「路径 → 规范」映射；本 change 的规模判据复用同一路径集，不造第二份路径清单。

## Goals / Non-Goals

**Goals:**

- 任一小改可机械判定「该不该开 change」，判定可复核、可留痕。
- 免开通道有机械守卫，不是自述式豁免。
- 「开发工作」定义落地，消除 `AGENTS-project.md:216` 与轻量通道的冲突。

**Non-Goals:**

- 不缩短「必须开 change」的改动仍需的全套工件（proposal / design / tasks）。
- 不改 `AGENTS.md` §六.9（openspec 仍是变更工作台、仍不设 specs）。
- 不给 `norms/` / `skills/` / `cli/` / `deploy/` 开轻量通道（见 D2 白名单）。
- 不追溯存量提交。

## Decisions

### D1 三件都落，不作三选一

负向面 / 规模阈值 / 免开通道互补：

```
负向面      -> 给「何时不用」的画像（可读判据）
规模阈值    -> 给「能小到什么程度」的可复核线（机械判据）
免开通道    -> 给「不用 change 时怎么合法落地」的路径（落地判据）
        缺一：判据仍不可复核 或 缺口仍在
```

**否决的替代**：只落负向面（判定仍靠体感，无阈值即不可复核）；只落通道（无阈值即「谁都能说自己是小改」）。

### D2 白名单与阈值落 `norms/agents-defaults.yaml` 的 `admission:` 段

```yaml
admission:
  lightweight:
    paths:            # 白名单（仓库根相对；dir/ 表目录）
      - "docs/"
      - "articles/"
      - "dev-notes/"
    exclude:          # 白名单内的排除面（单写者纪律 / ledger CLI 提交面）
      - "dev-notes/issues.md"
      - "dev-notes/backlog.md"
      - "dev-notes/milestones.md"
      - "dev-notes/tasks.md"
      - "dev-notes/ledger/"
    max_files: 3
    max_changed_lines: 60
    trailer: "Lightweight-Channel"
```

**白名单只收 `docs/` · `articles/` · `dev-notes/`**：`norms/` 的「措辞修订」看似最小，但规范正文改动会影响所有下游读面，必须走 change 审；`skills/` 与 `cli/` 是行为契约面；`deploy/` 是部署域。三者一律不开通道。

**`dev-notes/` 的排除面**：台账三册（issues / backlog / milestones）与 `ledger/` 事件流由 `ledger.py append` 单写者提交，是**既有豁免**，不属轻量通道的授权范围——把它们列进白名单会把「台账纪律」与「轻量通道」两个机制混为一谈。

阈值（3 文件 / 60 行）取「措辞级修订的典型量」，落取值面以便迭代调整（§六.5）。

### D3 留痕 = commit trailer，不新建目录

格式：`Lightweight-Channel: <理由>`（理由非空）。

**否决的替代**：① 新建 `dev-notes/lightweight/` 目录（每笔小改一文件，体积与噪音都涨）；② 记台账行（台账是三册闭集，不属于「改动记录」语义，会污染登记判型）。

trailer 的收益：git 历史天然留痕、零新落点、`git log --grep` 可查；成本：可能与 `--amend` / squash 习惯冲突（记入风险）。

### D4 守卫硬判（与 D-35 的 advisory 对照）

`check_lightweight_channel.py` 校验四项，任一不符即 rc=1：

1. trailer 存在且理由非空；
2. 触碰路径 ⊆ 白名单且 ∉ 排除面；
3. `files ≤ max_files` 且 `changed_lines ≤ max_changed_lines`；
4. 不含行为契约变更（`skills/**/SKILL.md`、`cli/**`、`deploy/**`、`norms/**`）。

**为什么是硬判而不是 advisory**（与 D-35 相反）：轻量通道授的是「免全流程」的授权，若可 advisory 忽略，等于授权可自证；而 D-35 的信号只提示「应加载」，不授权任何路径，故可 advisory。

### D5 `AGENTS-project.md` §5.3 补「开发工作」定义

补一句：本条的「开发工作」= 触碰行为契约 / 部署面 / 规范正文的改动；文档措辞类改动按 `AGENTS-workbench.md` §一 轻量通道处置。这样 §5.3 与 §一 互指且不冲突。

### D6 与 D-35 共享触碰面定义

规模判据的路径集来自同一轮 diff；白名单与 `triggers:` 的 `paths` 是不同的数据（前者是授权面、后者是加载提示面），但都住 `agents-defaults.yaml`，同轮维护。

## Risks / Trade-offs

- **[风险] trailer 可被手工伪造以绕过 change** → 缓解：守卫四项同时校验，单有 trailer 不足；且 `changed_lines` 与路径白名单是硬线。
- **[风险] 阈值过松导致实质改动走通道** → 缓解：阈值落取值面可迭代收紧；`norms/` / `skills/` / `cli/` / `deploy/` 不在白名单，实质改动无法进通道。
- **[风险] 与「红树禁止入库」冲突（通道提交不过 checker）** → 缓解：tasks 要求轻量通道提交前 [必须] 跑 `ledger.py precommit` + `check_norms` + `check_bom_free`；通道只豁免 change 工件，不豁免门禁。
- **[风险] 与台账单写者纪律混淆** → 缓解：D2 排除面显式列出台账四册与 `ledger/`。
- **[风险] BREAKING 流程面被下游误解为「可以随便直提 master」** → 缓解：`AGENTS-workbench.md` §一 写明白名单 / 阈值 / 守卫三件套齐全才可走通道；`AGENTS-project.md` §5.3 同步指针。
- **[权衡] 新增一个 checker 与一条 trailer 约定** → 收益是把「小改无合法路径」的缺口闭合且可机械复核；代价是提交习惯多一个 trailer。

## Migration Plan

1. 顺序：`admission:` 段 → checker + 单测 → §一 判据三条 → §5.3 定义补句。
2. 回滚：`git revert`；已用通道提交的存量不追溯（trailer 保留为历史事实）。
3. 下游：`admission:` 段随 `aind update` 分发；下游项目可经声明面覆盖白名单与阈值。
4. 承接：D-35 的 `triggers:` 段与本节 `admission:` 段同住取值面，落地顺序建议 D-35 先（本 change 的路径集判定可复用其实现）。

**最后更新**：2026-12-09
