# Design

## Context

现状（见 proposal.md - Why）：`cli/src/opencode.ts` 的 `deployCommands` 遍历 `registry.ts` 的 `SKILLS` 数组生成 command，`copySkills` 遍历 AndOps `skills/` 目录拷贝副本——两者都只增不删；`update` 与 `init` 共享同一 `deploy()`，`mode` 仅影响 AGENTS.md 覆盖确认。约束：目标 `.opencode/` 内存在 and- 命名空间之外的产物（openspec-* skills、opsx-* commands、用户自建项），反向清理必须以 `and-` 前缀为唯一作用域。

## Goals / Non-Goals

**Goals:**
- `and update` 把目标 `.opencode/` 同步到源的最新状态：覆盖现行项 + 删除已退役 `and-*` 项
- skill 集合单一权威：`skills/` 目录（删除 `registry.ts` 的 `SKILLS` 数组，command 由目录派生）
- 明确 `and-` 保留命名空间，为清理提供安全边界

**Non-Goals:**
- 不改 `and init` 行为（init 只在全新目标上部署，本就无残留可清）
- 不做目标侧 `openspec-*` / `opsx-*` / 用户自建项的任何管理
- 不引入 manifest/状态文件（反向清理以"源清单"实时对比，无需持久化上次部署快照）
- 不处理历史已残留项目的迁移自动化（存量项目跑一次新 `and update` 即自然收敛）

## Decisions

### D1: 反向清理以"源清单"实时对比，不引入 manifest

`and update` 时分别对比两侧：

```
commands 清理:  目标 .opencode/commands/and-*.md
                删掉 id 不在 [源 skills/ 目录的 and-* 子目录名] 的文件
skills 清理:    目标 .opencode/skills/and-*/
                删掉目录名不在 [源 skills/ 目录的 and-* 子目录名] 的目录
_shared:        源有则覆盖；源无则删目标侧 _shared/
```

- 备选：部署时写 manifest（记录"上次装了哪些"），清理只删 manifest 内的项。否决：多一份需维护的状态文件，且历史项目无 manifest；"源清单实时对比"语义更接近"同步"，天然自愈。
- 安全边界：只枚举 `and-*` 前缀（`startsWith("and-")`），`_shared` 特判跟随。其余一律跳过。

### D2: command 生成改为遍历 skills/ 目录，删除 registry 数组

`deployCommands` 的清单从 `SKILLS` 数组改为 `fs.readdir(skills/)` 中的 `and-*` 子目录；description 从各 `SKILL.md` frontmatter 读取；`_shared`（无 SKILL.md）不生成 command。`registry.ts` 删除 `SKILLS` 数组与 `SkillEntry` 接口（或保留文件仅留注释说明"权威在 skills/ 目录"）。

- 备选：保留 registry 但让它校验一致性。否决：多一份清单就多一份漂移；本 change 的目标就是单一权威。
- 风险：SKILL.md frontmatter 解析需容错——无 description 字段时回退为空串，避免生成失败。

### D3: 确认门禁与报告

清理属于写操作，纳入现有确认门禁（无 `--yes` 时列出将删项请求确认）。清理完成后逐项报告"已清理 and-<id>"，与现有 `✓ command:...` 风格一致。

### D4: 命名空间约定落地位置

`and-` 保留命名空间约定写入：① CLI spec（本 change 已加 Requirement）；② `cli/README.md` 的注意区（面向使用方）。不改 norms/ 规范正文——该约定是 CLI 行为契约的一部分，归 spec 管辖（§六.9 规范与 spec 边界）。

## Risks / Trade-offs

- [误删用户自建的 and-* 项] → `and-` 前缀声明为保留区 + 确认门禁（列出将删项）；极端情况用户可 `git checkout` 恢复（`.opencode/` 随 git 走）
- [SKILL.md frontmatter 解析失败导致 command 缺 description] → 解析容错回退空串；command 模板对空 description 仍可渲染
- [存量项目残留需逐个收敛] → 非风险：每个项目执行一次 `and update` 即清理，属预期行为（用户已确认手动执行修复 myagent）
- [清理顺序：先删旧再拷新可能导致瞬时缺 command] → 无实际影响：同一次 update 内完成，opencode 不跨进程感知中间态
