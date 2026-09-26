# Design

## Context

本 change 将团队规范中心的 skill 部署方式从"每 skill 一个 sync.sh 手工复制"统一为"opencode `skills` 数组直接指向仓库 skills 目录"。动机见 proposal.md - Why。约束：不改变任何 skill 的行为契约（skip_specs）；validate-article 运行时依赖 `cache.py`（SKILL.md 引用 `<本skill目录>/cache.py`），`_shared/skill_cache.py` 同时被 `tests/test_cache.py` 引用（`sys.path.insert(0, .../_shared)` + `import skill_cache`）。

## Goals / Non-Goals

**Goals:**
- 全部 skill 通过 opencode 原生 `skills` 数组发现，源码即部署，去掉手工同步
- worktree-manage 可经 `/` 斜杠直接触发
- validate-article 删除 sync.sh 后运行时自包含（cache.py 源码自带）

**Non-Goals:**
- 不改变任何 skill 的行为/判定逻辑（skip_specs）
- 不改动 `~/.config/opencode/skills/` 里第三方（arkcli-*）skill
- 不引入 HTTP catalog 分发（团队远程拉取留作未来）

## Decisions

### D1 部署机制：opencode `skills` 数组指向仓库目录，替代 sync.sh

**决策**：在全局 `~/.config/opencode/opencode.json` 顶层加 `"skills": ["D:/code/myagents.md/skills"]`，删除全部 5 个 sync.sh。

**理由**：opencode 官方支持 `skills` 数组注册本地目录为 skill 源（绝对路径原样使用），扫描目录下各含 SKILL.md 的子目录；仓库 `skills/` 下每个 skill 子目录恰好匹配。源码即部署——改源码立即生效，无需复制，消除 5 份重复脚本的维护成本。

**备选 A**：保留 sync.sh 模式——每个 skill 一份脚本、改动需重新同步、新增 skill 易漏，否决。
**备选 B**：HTTP catalog（index.json 远程分发）——团队远程同步最强，但需先有静态托管，本机场景无必要，留未来。

### D2 validate-article 缓存迁移：复制为源码自带 cache.py，保留 _shared

**决策**：`cp skills/_shared/skill_cache.py → skills/validate-article/cache.py`，`_shared/skill_cache.py` 保留不删。

**理由**：SKILL.md 运行时调用 `<本skill目录>/cache.py`（原由 sync.sh 部署时拷贝）；改为源码自带后删 sync.sh 不影响运行。`_shared/` 不能删——`tests/test_cache.py` 第 13 行 `import skill_cache` 且 sys.path 指向 `_shared`，删除会挂掉测试。

**备选**：SKILL.md 改引 `../_shared/skill_cache.py` 跨目录相对路径——依赖 skill 源目录布局假设，且打破 skill 自包含，否决。

### D3 slash 触发：worktree-manage 用 frontmatter `slash: true`

**决策**：`skills/worktree-manage/SKILL.md` frontmatter 加 `slash: true`，使其出现在 `/` 交互命令目录。

**理由**：官方文档 `slash` 字段（默认 false 隐藏）——`true` 时 skill 出现在交互命令目录，可直接 `/worktree-manage` 触发；且 worktree-manage 本身是交互式 skill（读会话→生成候选→人确认），走 skill 加载流程最自然。只给 worktree-manage 加（用户已确认），其他 audit/validate 为低频一次性校验，不占用 `/` 目录。

**备选**：做成 `.opencode/commands/worktree.md` command——适合无交互、一次成型的操作；worktree-manage 要人确认，skill 路径更贴合，否决。

### D4 配置位置：全局而非项目

**决策**：`skills` 数组加在 `~/.config/opencode/opencode.json`（全局），不加在仓库 `.opencode/opencode.json`。

**理由**：这些 skill 是团队级、跨项目使用的，全局配置所有项目可见；若放项目配置则只有 myagents.md 仓库自身可用，违背"团队规范中心"定位。

## Risks / Trade-offs

- [主仓库与 worktree 时间差：当前 worktree 未合并，全局 skills 数组指向主仓库路径，worktree-manage 尚未出现在主仓库] → 用户手动合并后即完整；其余 5 个 skill 主仓库已有，不受影响
- [删除 sync.sh 后其他机器仍用旧副本] → 团队 clone 主仓库后各成员各自配置一次全局 skills 数组；旧 sync.sh 已从源码移除，不会再新增
- [validate-article cache.py 与 _shared 双份副本漂移] → 单一权威仍为 `_shared/skill_cache.py`（注释标注），未来改共享模块需同步 cache.py 副本；可接受（两文件当前一致）
- [全局配置含绝对路径 D:/code/myagents.md，换机器需改] → 团队成员各自指向本机 clone 路径，属预期；README 或 docs 注明配置方法

## Migration Plan

1. apply：复制 cache.py、加 slash、删 5 个 sync.sh（本 worktree 内）
2. apply 后手动（仓库外）：在 `~/.config/opencode/opencode.json` 加 `"skills": ["D:/code/myagents.md/skills"]`
3. 用户手动将 worktree 合并回主仓库 master
4. 回滚：撤销 skills 数组配置、恢复 sync.sh（git 历史可恢复）、删除 cache.py 副本

## Open Questions

无——部署路径、slash 范围、cache 迁移方案均已确认。
