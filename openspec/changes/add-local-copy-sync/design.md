# Design：add-local-copy-sync

## Context

三个已核实的事实框定方案空间（详见探索结论）：① `and update` 的正源是 AndOps 仓库 `skills/` 目录，feature worktree 侧被禁止执行（源是主工作树）；② copy-sync 的 walk 口径 = 顶层 `and-*/` 与 `_shared/`、SKIP `__pycache__`；③ qualify 验证闭环发生在 feature worktree，会话运行时加载 `.opencode/skills/` 副本。另：上一 change（add-modality-guard-and-spec-version-sync）已建立 I4（skills 全域模态守卫，`_shared/tests/` 豁免）与 I5（spec 对齐版本等值），本 change 的产物都在其扫描域内。

## Goals / Non-Goals

**Goals:**

- feature worktree 内副本不同步时，存在一个**在同层可用**的修复动作（本地镜像）
- qualify 验证前副本必然同步：测试的 skill = 本轮改的 skill
- copy-sync 恢复 unit 层必绿，消除「预期红 / 手抄 / 推后」的人治空间

**Non-Goals:**

- 不改 `and update` / andops-cli 行为契约（本地镜像不是 CLI 动词）
- 不改 copy-sync 判定逻辑（逐字节、全量口径不变，只改 docstring 修复句）
- 不做增量同步 / 时间戳优化（口径从简：全量镜像，幂等）
- 不动 `.opencode/commands/`（由 CLI 从 SKILL.md 生成，非逐字节副本，归 `and update`）

## Decisions

**D1 形态：共享脚本（`skills/_shared/local_copy_sync.py`），不是 CLI 动词**
理由：a) 与检查器同层同语言——copy-sync 在 `_shared/tests/`，修复动作放 `_shared/` 根，一个能力一个文件；b) CLI 有版本发布链，feature worktree 里的会话用的是全局安装的旧版 `and`，加动词要等 CLI 发版才可用——自举悖论，脚本则随仓库分发即时可用；c) `_shared/worktree_*.py` 已确立「机械层归共享脚本」先例。备选 `and update --local`：因自举悖论否决。

**D2 镜像口径：与 copy-sync 严格一致（and-\* + _shared，SKIP \_\_pycache\_\_，全量镜像）**
脚本自带 walk（不 import tests/ 下的 checker，避免测试目录反向依赖）；用测试锚定两口径一致（对同一 tmp 树分别跑 walk，断言文件集合相等）。方向单向：源 → 副本，[禁止] 反向。[禁止] 跨 worktree 取源：脚本内断言源路径 = 当前 worktree 的 `skills/`（以脚本自身所在路径推导），防误用为主工作树源。

**D3 D4 落点：verify-standards §二前置门禁之后、§三闭环之前，条件性同步步**
适用判定 = `git diff master --name-only` 命中 `skills/`（含未提交）；适用则跑本地镜像并留痕，不适用记「不适用（本轮未改 skills/）」继续。放闭环外而非步骤内：它是验证的**前置准备**（保证被测物正确），不是验证步骤本身。SKILL.md 加对应条件性义务一条。版本 bump：SKILL.md 0.4.5 → 0.5.0（新增行为，minor）、verify-standards 1.9 → 2.0。

**D4 I5 自洽回写：qualify spec 对齐行随 bump 同步（0.4.5 → 0.5.0）**
本 change 是 I5 守卫的第一个消费者：行为变更 bump version 后，若不同步对齐行，守卫当场转红——任务清单显式包含此步，作为机制自洽的实证。

**D5 copy-sync 修复句分场景（唯一改动点）**
docstring 修复路径改为：feature 侧 → `python skills/_shared/local_copy_sync.py`；master 侧 → `and update`。判定逻辑零改动。

## Risks / Trade-offs

- [两套同步机制场景混淆（本地镜像误用在 master / and update 误用在 feature）] → §五 分场景条款写死边界 + 脚本自举断言（D2）+ checker 修复句分场景指路（D5）
- [全量镜像在副本侧删除「源没有的文件」，误删手工放置物？] → 副本面本就归工具所有（safety-redlines 已声明 `.opencode` 生成物由工具拥有、不承载人工改动），镜像即再生，删除合法；测试覆盖 only_dst 清除行为
- [I4 自伤：新脚本 docstring 用词踩模态守卫] → 新脚本全文用 `[必须]/[禁止]` 表述，不出现字面禁词（apply 时手跑守卫验证）
- [qualify 忘跑同步步] → copy-sync 仍在 unit 层兜底：忘跑则检查器红，修复动作（本地镜像）就在同层可用——闭环成立
- [与 add-modality-guard change 的副本发散叠加] → 本 change 实施时跑一次本地镜像即同时修复（连带收益，见 proposal Impact）

## Migration Plan

apply 顺序：① local_copy_sync.py + 单测 → ② copy-sync 修复句 → ③ 规范 §五 + 元数据 → ④ qualify 接线（义务 + 同步步 + 版本 bump）→ ⑤ spec 对齐行回写 → ⑥ 本 worktree 跑一次本地镜像 + 终检（copy-sync / I4 / I5 / check_norms / pytest 全绿）。回滚 = 删脚本与文本还原，无持久状态；副本侧再跑 `and update`（master）即可再生。

## Open Questions

（无——形态、口径、落点均已定；`.opencode/commands/` 不入镜像范围若实施中发现 commands 漂移干扰验证，属新发现另议。）
