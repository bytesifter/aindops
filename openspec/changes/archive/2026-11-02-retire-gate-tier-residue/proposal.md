# Proposal

## Why

`rekey-test-evidence-and-retire-tier` 把合并门禁的档位（tier）判定整块退休，`anchor-tier-to-change-delta` 却在同一轮把档位从「任务关键词」换锚到「增量产物类型」。两者改的是同一段代码：一个删，一个改。合并只能二选一，本仓已裁定取 `rekey` 侧。

问题在于 git 的三方合并按行裁决、不看语义。`anchor-tier` 新增的档位机器**大部分落在非冲突区**：取 `rekey` 侧后，冲突块里的**引用**被删了，冲突块外的**定义**原样留下。在未解的合并树里已能实测到三类残留：

1. **11 个定义失去全部引用者**——直接孤儿 7 个（`TIER_EXCLUDES`、`TIER_BASIS_DELTA`、`TIER_BASIS_TASK_KEYWORDS`、`_git`、`resolve_base`、`changed_files`、`delta_tier`），加上只被它们引用的传递孤儿 4 个（`DOC_SUFFIXES`、`DEFAULT_BASE_REFS`、`same_path`、`normalize`）。
2. **`--base` 参数成了空转旋钮**——`main()` 里 `base=a.base` 的调用点位于冲突块内（取 `rekey` 侧后消失），但 `add_argument("--base", ...)` 在冲突块外，留着接受参数却不再有任何消费者。
3. **`judge` 的 docstring 自相矛盾**——函数抬头是「无档位，计划是唯一通道」（`rekey` 侧），紧接着的一段却仍是「档位判据（design D1/D3）… 回退关键词判据（`has_code_tasks`）… `base` 指定增量基准 ref… 判据来源写入 `tier_basis`」。这段在 master 侧是新增行，`rekey` 侧没有对应行可冲突，于是被静默保留。

三类残留的共同性质是**它们都不会让测试变红**——死代码不影响行为，多余参数不影响默认调用，矛盾注释不影响执行。因此没有一条自动化守卫能发现它们；代价是下一个读代码的人会以为「增量判档」还在生效，并据此继续传 `--base`、按 `tier_basis` 写收口报告。

**为什么是现在**：`feature/add-host-clean-skill` 一旦合入 master，这份残留就进入主干。越晚清理，越可能有人先照着残留 docstring 写出新调用。

## What Changes

- **按引用可达性删除档位机器残留**：从 `--base` 参数与 `delta_tier` 出发，递归求「仅被待删符号引用」的闭包，把 11 个符号与 1 个参数一并删除。判据是可达性而不是人工名单——人工名单已经在上一轮算漏了 4 个传递孤儿。
- **修正 `judge` docstring**：删去档位判据 / `base` / `tier_basis` / `has_code_tasks` 整段，只保留「计划表态 → G3」这一条通道的说明。
- **新增回潮守卫**：加断言使「档位机器重新出现在门禁引擎里」成为红灯。合并、rebase、重新取某侧都可能把它带回来，而现有用例全是行为断言，抓不到死代码。
- **修正文档口径**：`docs/technical/skill-system/governance-loop.md` 仍写「档位分治 + G3 门禁口径」（该行两侧逐字节相同，属早于本次合并的陈旧漂移，合并不会修它）。改为计划表态口径。
- **记取代关系**：在 `rekey-test-evidence-and-retire-tier/proposal.md` 补一行取代声明，说明 `archive/2026-11-01-anchor-tier-to-change-delta` 的档位判据自 `rekey` 起前向失效、归档不回改。

**非目标（本轮不做）**：

- 不回改 `dev-notes/governance/*` 与 `openspec/changes/archive/**` 里的历史「档位分治」记录——它们是当时的事实。
- 不动**执行档位（profile）**：`delivery` / `unit-only` / `apply` / `report-only` 与 `unit-only` 这个词本身全部保留（`check_verification_pipeline.py` 仍在守护它）。本 change 退休的只是**门禁档位**。
- 不重做 `feature/add-host-clean-skill` 的冲突解法，不改 `rekey` 已完成的实现。
- 不处理 4 个 change 的测试计划与证据刷新（那是各自的准出义务）。

## Capabilities

### New Capabilities

（无——本 change 只清死代码、改文档口径，不引入系统行为。）

### Modified Capabilities

（无——spec 机制已由 `remove-specs` 退役，本仓不设 `openspec/specs/`（见 `AGENTS.md` §六.9）；本 change 在 `.openspec.yaml` 声明 `skip_specs: true`。）

## Impact

- **实现**：`skills/_shared/worktree_merge_check.py`（11 个定义 + `--base` 参数 + `judge` docstring）
- **测试**：`skills/_shared/tests/test_worktree_merge_check.py`（新增回潮守卫；现有行为断言不变）
- **镜像**：`.opencode/skills/_shared/worktree_merge_check.py`（由 `local_copy_sync.py` 同步，不手改）
- **文档**：`docs/technical/skill-system/governance-loop.md`（门禁口径一行）
- **工作台**：`openspec/changes/rekey-test-evidence-and-retire-tier/proposal.md`（取代声明一行）
- **生成物**：`.opencode/commands/and-feature-admit.md` 的 `description` 由 `skills/and-feature-admit/SKILL.md` 生成，须与合并后的描述一致——该文件由 `and update` 再生，只能在主工作树执行（linked worktree 被 CLI 拒绝）
- **兼容性**：门禁 CLI 移除 `--base`，本仓唯一调用方是 `main()` 自身与测试；外部无消费者。判定 JSON 早已由 `rekey` 去掉 `tier`，本 change 不再改变输出契约。
- **前提**：本 change 只能在 `feature/add-host-clean-skill` 合入 master **之后** apply——残留是合并的结果，合并前它不存在。
