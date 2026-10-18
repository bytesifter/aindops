# 集成测试报告：harden-skill-rename-residue

- **范围**：源仓重生成、旧名终检（R3）复跑、下游自愈（`mynewapi`）、在飞 change 旧名引用处置。
- **用例数**：4
- **通过**：4
- **失败**：0
- **覆盖率**：不适用（本 change 为工具链 / 标识 / 门禁变更，无运行时产物）
- **关键风险**：见 §五。

## §5.1 源仓重生成

**命令**：`node cli/bin/and.js update --repo <silent-panda> --yes`（源仓模式；以本 change 新构建的 CLI 执行）

**观测**：

- `.opencode/.andops-manifest.json`：commands / skills 均为 12 个 `and-*`（含 `_shared`），**无** `and-validate-article`。
- `.opencode/commands/`：12 个 `and-*.md`，**无**旧名文件。
- `python skills/_shared/tests/check_skill_copy_sync.py` → `[4.4] 副本同步：0 处不一致`。

**结果**：pass

### §5.1 附：修复既有副本漂移（未在 proposal/design 描述，由 5.1 的 `and update` 连带修复）

`and update` 重生成副本时，同时修复了 **HEAD 上既存的副本漂移**（6 个文件），此后 `copy_sync` 才为 0：

| 文件 | HEAD 源 | HEAD 副本 | 漂移 |
|------|---------|-----------|------|
| `skills/_shared/worktree_branch_changes.py` | 8731 | 3735 | 是 |
| `skills/_shared/worktree_merge_check.py` | 11379 | 9986 | 是 |
| `skills/_shared/tests/test_worktree_branch_changes.py` | 6889 | 2325 | 是 |
| `skills/_shared/tests/test_worktree_merge_check.py` | 10781 | 9173 | 是 |
| `skills/and-feature-qualify/SKILL.md` | 6653 | 6412 | 是 |
| `skills/and-feature-qualify/references/verify-standards.md` | 14962 | 14621 | 是 |

- **认定**：只读比对 `HEAD:` blob 体积确认（源侧最后一次变更 = 合并提交 `11e8477 Merge branch 'feature/align-skill-naming'`；副本最后一次变更 = `f2b54e3`）——即**合并把源侧新内容带入、`.opencode/` 副本未随之刷新**，与本 change 的「post-merge 残留」同型。
- **后果**：运行期副本读的是**旧契约**（`and-feature-qualify` 的前置门禁「扩围 / 三态判定」在运行期并不生效）——正是 `check_skill_copy_sync.py` 要防的情形。
- **处置**：保留该修复（5.1 的验收判据 `copy_sync = 0` 本就必须如此）；**根因**（引入该漂移的 change `fix-qualify-completeness-gate-determinacy` 的 tasks 无「副本同步」任务）**另行上报**，未在本 change 展开。

## §5.2 旧名终检（R3）复跑

**命令**：

```
git grep -nE 'and-(qualify|admit|discard|tidy|readiness|release|machine|validate-article)([^-a-z]|$)' \
  -- . ':(exclude)openspec/changes/**' ':(exclude)dev-notes/**' ':(exclude)articles/**'
```

**观测**：**0 命中**（基线：改动前 **8 命中**，全部位于已删除的幽灵 spec `openspec/specs/and-qualify/spec.md` 与 `and-readiness/spec.md`）。

**结果**：pass

> 该判据即 `align-skill-naming` tasks 5.1 的原判据；它在主干上曾为红（详见 `proposal.md` Why），本 change 后复绿。

## §5.3 下游自愈（`mynewapi`）

**命令**：`node cli/bin/and.js update --repo D:/code/andops --yes`（目标 = `D:/code/mynewapi`）

**观测**：

| 断言 | 结果 |
|------|------|
| prune 清理幽灵 command | `✓ prune：已清理 command and-validate-article.md` |
| prune 清理幽灵 skill 副本 | `✓ prune：已清理 skill and-validate-article/` |
| 幽灵 command 文件已消失 | True |
| 幽灵 skill 副本已消失 | True |
| `.andops-manifest.json` 不含旧名 | 通过（无命中） |
| `and-env-ready` **S0** | **PASS**「manifest 与本地副本一致（版本一致 0.1.0）」 |

> 说明：`check.sh --repo /d/code/mynewapi` 总结论为「未就绪」，其 FAIL 项为 `C4`（缺 `deploy/envs/`）与 `I0`（缺 `deploy/deploy.sh`）——属 `mynewapi` 自身既存缺项，与本 change 无关。本 change 的目标判据 **S0** 已转绿。

**结果**：pass

## §5.4 在飞 change 旧名引用处置

**对象**：`openspec/changes/align-machine-image-reclaim-guard/`

**核查结论**：

1. **无归档复活风险**：该 change `.openspec.yaml` 为 `skip_specs: true`，且**无 `specs/` delta 目录**（proposal §Capabilities 亦明示「SHALL NOT 产生 spec delta」）。⇒ 不触发「归档按旧名写回、复活旧名 spec」机制。
2. **但存在旧名引用（超出本 change 范围）**：该 change 产物含 **25 处**旧名引用（design.md ×8、proposal.md ×9、tasks.md ×8），且引用的路径**已不存在**——例如 `skills/and-machine/scripts/lib/floor.lib.sh`（False），真实路径为 `skills/and-machine-manage/scripts/lib/floor.lib.sh`（True）。

**处置（采用任务允许的"确认无 delta 依赖、暂留"分支）**：本 change **不修改**该在飞 change 产物：① 无 delta 依赖，无复活风险；② 该 change 有独立分支（`feature/align-machine-image-reclaim-guard`）在飞，其产物维护归该 change 自身；③ 修改范围（25 处、含路径）已超出 5.4 所述"design.md 中 `and-readiness` 引用"。

**上报（见收尾汇总）**：建议为该在飞 change 单开一次"旧名路径同步"修正，或在其实现前由 `norms/AGENTS-skill.md` §二 改名纪律要求其自处置。

**结果**：pass（已记录 + 上报）

## §五、关键风险

1. **[中] `align-machine-image-reclaim-guard` 引用死路径**：其实现任务指向 `skills/and-machine/...`（不存在）。未在本次处置（超范围），已上报；若该 change 先行实现将直接失败。
2. **[低] R3 排除 `openspec/changes/**`**：故在飞 change 的旧名引用不被 R3 捕获——这正是 §5.4 需人工处置的原因；本 change 已把该纪律写入 `norms/AGENTS-skill.md` §二。
3. **[低] `silent-panda` 为 detached HEAD @ master**：本 change 产物未提交、未落 `feature/<change>` 分支；后续收口（`and-feature-qualify`）需先落分支再固化。
