# Design

## Context

- 义务已写但无消费点：`norms/core/AGENTS-project.md` §5.2 `:205-209`（临时资源统一 `temp/`、提交前清理、[禁止] 根目录散落）+ 自检清单项 `:301`；而 qualify / admit 义务段、门禁三件套、`gate-rubric.md` 全文检索临时 / 残留 / 卫生 / 清理均零命中。
- 检测器已存在：`skills/_shared/tests/check_stray_files.py` 判据权威直接指向 §5.2，**只判 `??`（未跟踪）**，排除面 `EXCLUDED_PREFIXES`（`temp/` / `.agents/` / `.dsh/` / `.opencode/` 等，`:24-28`），退出码 0 / 1 / 2。
- 未跟踪件的现状消费：引擎 `status --porcelain -uall` 的未跟踪件只被当作**完成度证据**，没有「多余内容」分类。
- 事后删除通道已另有权威：`safety-redlines.md` §三 与 `reclaim-contract.md` 管「可还原性 + 工具生成忽略物白名单」的**事后**删除授权——不是事前提交拦截。
- 同族未接线项：`worktree_shell_clean.py` 亦未接线（F-179），但对象不同，不在本 change 范围。

## Goals / Non-Goals

**Goals**：把 §5.2 的事前义务接进准出 / 收口链，复用既有判据，让「多余内容」在提交前被拦下而不是事后逐件登记回收。

**Non-Goals**：不删除任何件；不改 §5.2 义务文本；不改 `reclaim-contract.md` 的事后删除判据；不接 `worktree_shell_clean.py`；不扩 `EXCLUDED_PREFIXES` 白名单。

## Decisions

### D1 单一判据：接线既有 checker，不新建第二份

`check_stray_files.py` 保留为判据唯一实现；为让引擎消费，把判定逻辑暴露为可 import 的函数（如 `collect_stray_files(root) -> list[str]`），退出码语义留在 `__main__`。

- **判据正文（`EXCLUDED_PREFIXES` 与「只判 `??`」）[禁止] 改动**——本 change 只做接口暴露与接线。
- 备选：在引擎里重写一份「多余内容」分类 —— 否决：两份判据必然漂移，与 §六.7 主题单一权威冲突，也与 F-179 的教训（工具交付即终态、无消费点）相反。

### D2 检测面落引擎机械面 + rubric 行

- `judge()` 输出增 `stray_files` 字段（`state` / `paths` / `judged_by`），违规路径进 `reasons`；
- `gate-rubric.md` §一 机械面增一行：`stray_files.state == violation` → `fail`（fail-closed），引用判据点 `check_stray_files.py`。
- 消费点两处：[准出] 提交前守卫、[收口] admit 复跑；两处消费**同一**函数，[禁止] 各算一遍。

### D3 执行腿分档 = 只阻断不删除（无需授权）

检测面**不删任何件**：违规只阻断提交 / 收口，处置由人决定（`git add` 正式化、迁入 `temp/`、或删除）。

- 理由：删除属不可逆动作，须走 `safety-redlines.md` §三 授权通道；而「不提交多余内容」是纯卫生义务，无需授权。把两者分开，检测才能默认开启。
- 删除路径仍归 `and-env-tidy` 清理审计 → reclaim 授权通道，本 change 不接管。

### D4 豁免面保持不变，禁止为本 change 扩白名单

`EXCLUDED_PREFIXES` 已是受管面（声明面根、宿主装配面、`temp/`）。本 change [禁止] 为其新增条目——一旦出现「这条拦不住就先加白名单」的路径，判据会退化为自证清白。

### D5 与「完成度证据」的语义分家

同一份 `porcelain -uall` 输出现在有两个消费者：完成度判定（未跟踪件 = 未提交工作，属完成度证据）与卫生判定（未跟踪件 = 可能的多余内容）。[必须] 在 `stray_files` 字段注明 `judged_by`，且两者 [禁止] 互相替代——卫生违规不因「这是完成度证据」而放行，完成度也不因「卫生已查」而免判。

### D6 本 change 自身走 bootstrap 通道

触碰 `BOOTSTRAP_RULE_FILES` 两项（`worktree_merge_check.py` / `gate-rubric.md`），`bootstrap.required=true`：分支口径判一次 + 双指纹留痕 + 合并后 master 侧复核；bootstrap 只解锁口径自指，不豁免层证据。

## Risks / Trade-offs

- **[Risk] 误拦合法未跟踪件**（新建但尚未 `git add` 的源码）→ 缓解：只在**提交前**与**收口时**跑（此时正常源码应已入库）；`temp/` 与 `.gitignore` 覆盖的件天然不在判定面。若仍误拦，处置是 `git add` 而不是加白名单。
- **[Trade-off] 增加一次「先 add 或先清理」的往返** → 接受：这正是 §5.2 的原定义务，此前只是没人执行。
- **[Risk] 引擎 import 另一脚本改变门禁行为而该脚本不在 `BOOTSTRAP_RULE_FILES`** → 缓解：把 `check_stray_files.py` 一并纳入门禁规则文件集的讨论，或至少在 design 留一条「未来改它须走 bootstrap」的注记；本轮按现状（不新增条目）并在 tasks 中记该风险点为 follow-up。

## Migration Plan

1. **advisory**：先接线并只输出 `stray_files` 字段与 reason，不阻断（跑一轮观察误拦率）；
2. **阻断**：`gate-rubric.md` §一 行落 `fail` 判据，两处消费点启用；
3. **bootstrap**：本 change 按 D6 双指纹留痕 + 合并后 master 侧复核；
4. **回滚**：删 `reasons` 接入即回「只记录不阻断」。

**最后更新**：2026-11-27
**版本**：1.0
