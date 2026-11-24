# Design

## Context

- `dispatch-plan`（`.dsh/skills/_shared/scripts/ledger/ledger.py` :1154 注册）现状：读全部开放行、按总分降序、在途集从 `承接:` 派生、弃选理由两类。
- 台账「证据（短指针）」列已是反引号路径形态（如实测批次 3 四行的证据列均含 `docs/reference/objects.md:18`、`skills/and-workitem-dispatch/SKILL.md` 等），可机械抽取。
- 台账写动作是 **master 侧单写者**（`AGENTS-docs.md` §1.8），`dev-notes/` 与 `openspec/changes/<name>/` 的改动不随 feature 分支进入合并，故不应计入冲突面。
- 用户裁决（派发时点）：声明式路径集 + 冲突提示 + payload 留痕。

## Goals / Non-Goals

**Goals**

- 派发时能机械回答「这批与在途批次会不会抢同一批文件」，结论可复核、跨批次可复用。
- 判定进事件流，下一轮 `dispatch-plan` 直接读出在途批次的路径集，无需重算。
- change 工件获得「触碰面」的单一声明位。

**Non-Goals**

- 不做自动阻断：人确认仍是唯一门（与现有第 2 步一致）。
- 不做代码级语义冲突分析（同文件不同函数不判冲突）。
- 不回溯改造全部历史 change 工件；缺声明的批次走 `derived` 回退。

## Decisions

### D1 声明面放 change 工件 `## 触碰路径` 小节

`proposal.md` 末尾增一个二级标题「触碰路径」小节；小节内一个 fenced 代码块，每行一个路径；`dir/` 结尾表示前缀匹配，`*` 作单段通配。
- 理由：proposal 是 propose 阶段必然产出的工件，且是「这条 change 动什么」的自然位置；`tasks.md` 过细、`.openspec.yaml` 非人读面。
- 备选：`.openspec.yaml` 增 `touch_paths` 字段——人读与可维护性差，否决。

### D2 候选路径集来源分两档

- `declared`：change 已立且 `proposal.md` 含 `## 触碰路径` → 以声明为准。
- `derived`：change 未立（派发常态）→ 从该台账行「证据（短指针）」「影响」「去向」列提取行内反引号路径（正则 `` `([^`]+)` `` 后截断 `:行号`），去重后作为估计集，并在输出中标 `derived`。
- 理由：声明在派发时点往往不存在（change 由 propose 后置生成），必须有可用的机械回退，否则并行判据对当前批次永远 `undeclared`。
- 约束：`derived` 集 [禁止] 当权威——只用于提示；冲突结论标注来源。

### D3 默认排除面

冲突面默认排除 `dev-notes/`（含台账投影与事件流）与 `openspec/changes/`（工作台自身）：前者由 master 侧单写者提交、不进 feature 分支；后者按 change 目录隔离。

- 理由：F-132 的实证冲突正是 `dev-notes/issues.md` 两分支同改——这类路径若能进入冲突面，任何两次派发都会互相冲突，判据反而失效。
- 约束：`dev-notes/` 下的迭代目录（`dev-notes/feature/<迭代>/`）属于分支产物，[必须] 保留在冲突面（不能因前缀整段排除）。

### D4 `parallel` 段并入 `dispatch-plan`，不新增子命令

输出结构：
```json
"parallel": {
  "in_flight": [{"feat_dir": "...", "changes": ["..."], "paths": [...], "source": "declared|derived|payload"}],
  "candidates": [{"id": "D-29", "paths": [...], "source": "derived"}],
  "conflicts": [{"candidate": "D-29", "batch": "entry-contract-convergence", "shared_paths": ["skills/"]}],
  "suggestion": "parallel_ok | conflict_hint | undeclared"
}
```
- `suggestion` 取值：任一批次路径集为空 → `undeclared`；`conflicts` 非空 → `conflict_hint`；否则 `parallel_ok`。
- 理由：派发取数是一件事，拆子命令会让调用方多跑一步并自行拼装。

### D5 留痕键名与语义

`dispatch` 事件 `payload` 增两键：`触碰路径集`（本批候选路径合并集，逗号分隔）与 `并行判定`（`parallel_ok` / `conflict_hint(<批名>)` / `undeclared`）。后续 `dispatch-plan` 读已派发批次的这两键作为在途批次的路径集来源（优先 change 工件声明，其次 payload）。

### D6 判定不阻断

冲突只进 `findings` 与呈现，不改 `candidates` 排序、不改 `rejected` 理由闭集（弃选理由仍只有「暂缓未触发复议点」「在途」两类）。

- 理由：判据是辅助，把「并行与否」变成硬门会重演 F-132 的反面——人为绕行。

## Risks / Trade-offs

- [Risk] `derived` 路径集不完整（证据列只写关键路径）→ 冲突漏报 → 呈现时标注来源，人可据此补全；并在 skill 里要求派发时人工确认候选触碰面。
- [Risk] 路径归一化误判（`skills/` 前缀与 `skills/_shared/scripts/ledger/ledger.py` 是否算冲突）→ 前缀匹配视为冲突（保守），并在输出里给 `shared_paths` 明细供人判断。
- [Trade-off] 不做语义级冲突（同文件不同函数）→ 判据偏保守，可接受。

## Migration Plan

1. 引擎增路径抽取与 `parallel` 段，既有输出字段不变（向后兼容）。
2. `dispatch` payload 两键为新增键，历史事件无该键时按 `undeclared` 处理。
3. skill / 标准文档同步（`SKILL.md` 第 2 步、`ledger-standards.md` §8.1）。
4. 回滚：`parallel` 段为纯增，删除即回到现状；payload 键为附加，不影响旧事件解析。

## Open Questions

无。
