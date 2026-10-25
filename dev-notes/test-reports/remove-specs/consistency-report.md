# change↔代码一致性核对报告（feature/remove-specs）

- **结论字段：可复核 CRITICAL 数：0**
- 档位（profile）：delivery
- 分支：feature/remove-specs
- 核对时间：2026-10-25 14:14
- 核对口径：`_shared/worktree_branch_changes.py` 于本步**重取**（合并 master 后），命中 2 个 change：`remove-specs`（branch 口径）、`converge-openspec-workbench-norms`（diff 口径）；逐个喂入核对
- 核对方式：只读——逐条对 change 产物声明（proposal What Changes）与工作区事实取证；机械校验（守卫 / check_norms / openspec validate）随取证运行

## 过程记录（前置门禁与镜像留痕）

- 完成度判定：`worktree_merge_check.py --completeness-only` → remove-specs 21/21 complete、converge-openspec-workbench-norms 8/8 complete，前置门禁放行
- 执行入口：游离态（opencode worktree HEAD），固化为 `feature/remove-specs`（主 change 命名；converge 为同分支携带 change）
- 本地镜像同步：改动命中 `skills/`，运行 `local_copy_sync.py`（apply 期间多次 + 固化前 1 次，最终 mirrored=0 幂等；副本一致性由 `check_skill_copy_sync.py` 0 不一致佐证）
- 同步主干：`merge master --no-edit` 成功，无冲突（带入 master 新归档 add-ai-native-practice-analysis）

## remove-specs（21/21）

| 声明（What Changes） | 工作区证据 | 判定 |
|---|---|---|
| 删除 `openspec/specs/` 整体（13 份） | git 跟踪面净（`openspec validate` spec-items=0）；磁盘残留空目录壳（见 WARNING-1），已当场处置 | 一致 |
| 守卫四面化（I1 去 spec 面、删 I3/I5、residue 删悬空、retired-names 扫描面） | `check_skill_contracts.py` 运行输出「四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0」；`check_skill_residue.py` 无悬空检查 | 一致 |
| 宪法 §六.9 重写 + §六.8 Q1 作者集判据 | AGENTS.md「不设 specs」1 处、「作者集」1 处 | 一致 |
| norms 指针联动（AGENTS-skill / AGENTS-openspec） | 两文件 `openspec/specs` 引用清零（本轮 grep） | 一致 |
| config context 总图 + 白名单 | 「内容→落点总图」「跨体系引用白名单」在位；治理指针已瘦身（5.4 E 案范围） | 一致 |
| docs 指针行同步 | docs/ 域 grep `openspec/specs` 清零 | 一致 |

## converge-openspec-workbench-norms（8/8）

| 声明（What Changes） | 工作区证据 | 判定 |
|---|---|---|
| 适用场景判据立 §一 | 「适用场景」条款在位，排他锚指 §二 | 一致 |
| tasks 组织规则迁家（§二 权威正文） | §二 五块正文在位（TDD 排列表 / 三类归类 / 内容边界 / 收口指派禁令 / 闭环归上层），无委托句 | 一致 |
| 标题去旧名 | H1「OpenSpec 变更工作台规范」，「Skill 协作契约」清零 | 一致 |
| AGENTS-test §4.1 指针化 | 「唯一权威指针」小节在位；文件内无收口指派/闭环正文 | 一致 |
| 引用面同步（钩子表 5 行 + 全仓） | 钩子表「本文件 §二」×5；AGENTS-project / worktree_merge_check / admit standards 三处改指后全仓清零 | 一致 |

## Findings

### CRITICAL

（无——无可复核位置证据的 CRITICAL。）

### WARNING

- **WARNING-1**：`openspec/specs/` 空目录壳残留（`git rm` 删除跟踪文件后遗留空目录壳，git 跟踪面已净、`validate` spec-items=0）。依据：文件系统路径 `openspec/specs/`（Get-ChildItem 0 条目）。**处置**：核对时当场 Remove-Item 清除，复核已不存在；工作树零改动（纯文件系统清理）。

### SUGGESTION

（无。）

## 机械校验随录

- `check_skill_contracts.py`：0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0）
- `check_norms.py .`：0 errors / 0 warnings
- `openspec validate --all`：spec-items=0，failed=0
- `local_copy_sync.py`：幂等（mirrored=0）
