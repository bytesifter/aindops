# Design

## Context

本 change 将 6 个 skill 统一命名为 `and-*`，并使 skill 目录名 / SKILL.md name / openspec spec ID 三者对齐。动机见 proposal.md - Why。约束：纯标识重命名（skip_specs），不改任何 skill 行为契约与 spec 需求文本。

## Goals / Non-Goals

**Goals:**
- 6 个 skill 统一 `and-*` 前缀
- skill 目录 / SKILL.md name / spec ID 三者一致，消除当前 `audit-norms`↔`norm-audit` 的错位

**Non-Goals:**
- 不改 skill 行为内容（references/engine/sources.yaml）与 spec 需求文本
- 不改历史 change 中的 skill 引用
- 不改 `andops-cli` 的 command 模板逻辑（注册清单同步即可）

## Decisions

### D1 命名规则：`and-` + spec ID 语义（以 spec ID 为锚）

**决策**：新名 = `and-` + 现 spec ID（如 `norm-audit` → `and-norm-audit`），skill 目录、SKILL.md name、spec 目录三者统一用新名。

**理由**：spec ID 比 skill 目录名更规范（现 skill `audit-norms` 对应 spec `norm-audit`，spec 名更贴合语义）；以 spec ID 为锚避免二次重排。对齐后 `and-norm-audit` 一目了然是 AndOps 的规范审计 skill。

**备选**：`and-` + 现 skill 目录名（`and-audit-norms`）——延续旧错位，否决；语义压缩（`and-audit` 等）——丢失区分度（4 个 audit），否决。

### D2 重命名执行：git mv 目录 + frontmatter 同步

**决策**：用 `git mv` 移动 skill 目录与 spec 目录（保留 git 历史），同步改 SKILL.md frontmatter `name`。spec 文件内容逐字节不变，仅路径变。

**理由**：`git mv` 让 git 追踪重命名（diff 可读）；spec 内容不变则行为契约稳定（符合 skip_specs 语义）。

### D3 与 andops-cli 的联动

**决策**：`andops-cli` 的 skill 注册清单在新名上对齐（CLI 部署 `and-<新名>.md` command）；已部署的旧 command 由 `and update` 覆盖为新名、旧文件清理。

**理由**：CLI 是 skill 的分发器，注册清单必须与新名一致；`and update` 的幂等机制正好承接清理旧 command。

## Risks / Trade-offs

- [外部引用旧 skill ID 失效（如其他项目配了 worktree-manage）] → README/迁移说明提示，`and update` 重建 command
- [git mv 后大改历史文件列表，review 噪音] → git 的 rename detection（默认 50% 相似度）可识别；逐 skill 分批提交降低噪音
- [spec 目录改名与 openspec validate] → spec 内容不变、目录结构合法，validate 应通过；归档本 change 时同步验证

## Migration Plan

1. apply：逐 skill `git mv` 目录（skills/ 与 openspec/specs/）+ 改 SKILL.md name
2. `openspec validate --all` 确认 spec 目录改名后合法
3. 联动：更新 `andops-cli` 注册清单（如已实现）、`and update` 重建 command
4. 回滚：git mv 可逆（恢复目录名与 frontmatter）

## Open Questions

无——命名规则、执行方式、联动已定。
