# 迭代需求（2026.11.10 add-dsh-target）

## 需求清单

| 标识 | 需求 | 来源 |
|---|---|---|
| R-1 | andops 能在 DSH 宿主上装配 and-* 技能（`.dsh/skills`，无命令面），且 opencode 装配面不回归 | `openspec/changes/add-dsh-target/proposal.md` |
| R-2 | 声明面根由「含 `andops.yaml` 的宿主目录」探测决定，双份即判分裂（fail-closed） | 同上 D2 |
| R-3 | 部署清单为单份，记 `targets` 与逐宿主 faces；`and update` 缺省更新全部已装宿主 | 同上 D3/D4 |
| R-4 | 迭代身份由迭代 `README.md` 页脚声明（批次 + change 清单）；worktree/分支与迭代、change 均解绑 | `openspec/changes/iteration-as-declared-unit/proposal.md` |
| R-5 | 准出/准入门禁校验「携带 change ↔ 迭代清单」双向一致，并逐 change/逐迭代判完整度；档位含 `removal` | 同上 D2/D3 |
| R-6 | DSH 状态读取面（会话/工作树/项目）可读且降级可执行（本迭代仅登记，未开工） | `openspec/changes/add-dsh-state-reader/proposal.md` |

## 优先级

R-1 > R-2 > R-3 > R-4 > R-5 > R-6。R-1 至 R-3 为本迭代主交付；R-4 至 R-5 为规则修正；R-6 仅登记，不在本迭代验收范围。

## 判据摘要

- R-1：`init --target dsh` 后 `.dsh/skills/and-*` 存在、无 `commands/`；缺省 `init` 行为不变。
- R-2：声明面根探测四态（opencode / dsh / 分裂 / 未装）单测通过。
- R-3：双宿主项目 `update` 缺省覆盖两宿主；重复执行幂等（`status=unchanged`）。
- R-4：页脚 schema 为 `**批次**` + `**change 清单**`，不要求分支全 ref。
- R-5：`iteration_binding` 对孤儿 change 与「声明了没做」fail-closed；`removal` 档豁免三件套。
- R-6：本迭代不验收（`add-dsh-state-reader` 任务完成度 0）。

## 下游承接项

- `add-dsh-state-reader` 承接 R-6，独立 worktree 与独立迭代声明。
- 清理器安全缺陷（opencode 批量 `worktree remove --force --force`）另案，不在本迭代。

## 填写规则

本文件收本迭代需求清单（R-<n> 标识 + 需求 + 来源）、优先级、判据摘要与下游承接项；不写实现细节（归 `design.md`）。
