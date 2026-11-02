# Design

## Context

动机见 `proposal.md` 的 Why。这里只记约束与现状事实。

- 门禁引擎是**纯标准库单文件**：`skills/_shared/worktree_merge_check.py`，同时被 `and-feature-qualify`（`--completeness-only`）与 `and-feature-admit`（G3）消费。
- `rekey-test-evidence-and-retire-tier` 已在分支侧删净档位：分支上该文件对 `tier` 的命中数为 **0**，其用例对 `tier` 的命中全是负向断言（`assert "tier" not in r`）。
- `anchor-tier-to-change-delta`（master 侧，2026-11-01 归档）新增了档位机器：直接符号 7 个、仅服务于它们的传递符号 4 个、CLI 参数 1 个、docstring 一段。
- 合并采用「冲突块取 `rekey` 侧」，于是**块内引用消失、块外定义留存**。未解合并树里可直接观测到：
  - `TIER_EXCLUDES` 等 7 个直接符号仍在定义处；
  - `--base` 的 `add_argument` 在块外，而唯一调用点 `base=a.base` 在块内；
  - `judge` docstring 中「档位判据 / `base` / `tier_basis` / `has_code_tasks`」整段在块外（master 新增行，`rekey` 侧无对应行可冲突）。
- 无第三方 `import worktree_merge_check` 的符号级引用：全仓只有测试模块整模块 `import worktree_merge_check`。
- 执行前提：这些残留**只存在于合并之后**。合并前它们在 master 上是活的档位机器，不是死代码。

## Goals / Non-Goals

**Goals:**

- 让「档位机器是否还在门禁引擎里」成为**机器可判定**的事实，而不是靠人读代码。
- 让删除边界由**引用可达性**给出，而不是由一份人工名单给出。
- 让门禁引擎的对外形态（CLI 参数、判定 JSON 键、docstring）只描述一条通道。

**Non-Goals:**

- 不改判定行为：`allowed` / `reasons` / `per_layer` / `task_completeness` / `evidence_source` / `plan_source` 语义与取值全不变。
- 不动执行档位（`profile`）与 `unit-only` 措辞。
- 不改历史 `dev-notes/governance/*` 与 `openspec/changes/archive/**`。
- 不引入新的检查脚本入口。

## Decisions

### D1 删除边界由引用可达性闭包给出

从两个「根」出发求闭包：

```text
根 1：CLI 参数 --base            （外部可观测面）
根 2：delta_tier(...)            （档位判定的入口函数）

反复做：若某符号的全部引用者都在待删集合内，则它进入待删集合
```

按此规则得到：

| 层级 | 符号 |
|------|------|
| 直接孤儿（根与根的直连） | `TIER_EXCLUDES`、`TIER_BASIS_DELTA`、`TIER_BASIS_TASK_KEYWORDS`、`_git`、`resolve_base`、`changed_files`、`delta_tier` |
| 传递孤儿（仅被上一层引用） | `DOC_SUFFIXES`、`DEFAULT_BASE_REFS`、`same_path`、`normalize` |
| 外部面 | `--base` 参数 + `main()` 里对它的转发 |

**为什么不按人工名单删**：上一轮人工盘点只列出 7 个直接符号，漏掉了 4 个传递孤儿。名单是人维护的，闭包是代码给出的。

**为什么不保留「以后可能有用」的小工具**：`normalize` / `same_path` 都是 5 行以内的纯函数，需要时从 git 历史取回的成本远低于「读代码时误判档位仍在生效」的成本。

### D2 回潮守卫用 pytest 断言，不新增检查脚本

守卫写成 `test_worktree_merge_check.py` 里的一个用例，断言三件事：

1. 模块内不存在档位符号的**定义**（`def` / 顶层赋值）。
2. `judge` 输出字典不含 `tier` / `tier_basis` / `tier_trigger_files` 键。
3. `--help` 文本不含 `--base`。

**备选与否决**：

| 备选 | 否决理由 |
|------|----------|
| 新增 `check_gate_engine.py` 独立脚本 | 要进 `check_*` 套件与收口装配面，收益只是「更显眼」，代价是多一个入口要维护 |
| 只在 docstring / 文档里写「已退休」 | 下一轮合并、rebase、重新取某侧都可能把它带回来，文字约束不了 git |
| 用 `grep` 式字符串匹配整份源码 | 会把注释里正当提及「档位已退休」判成违规；断言应落在**定义形态**与**对外契约**上 |

### D3 `judge` docstring 整段重写，而不是逐句删

残留段落与 `rekey` 侧的抬头混在一起（抬头一行在冲突块内、其余段落在块外）。逐句删容易留下半句。做法：以 `rekey` 侧 docstring 为基准整段替换，只保留「计划表态 → G3」与 `change_dir` / `expected_fingerprint` / `feature` 三段参数说明。

### D4 取代声明落在 `rekey` 的 proposal，不改归档

`archive/2026-11-01-anchor-tier-to-change-delta/` 是历史事实，不回改（`norms/AGENTS-openspec.md` §二 的「前向失效，不回改」同构写法）。取代关系记在**仍在工作台上**的 `rekey-test-evidence-and-retire-tier/proposal.md`：

> 本变更取代 `archive/2026-11-01-anchor-tier-to-change-delta` 的档位判据（该判据自本变更起前向失效，归档不回改）。

**为什么不新造「supersede」概念**：本仓已有这套措辞，复用即可，避免第二个同义表述。

### D5 生成物与文档分开走两条路

| 目标 | 手段 | 约束 |
|------|------|------|
| `docs/technical/skill-system/governance-loop.md` 门禁口径 | 手改 | 该行两侧逐字节相同，合并不会修它 |
| `.opencode/commands/and-feature-admit.md` 的 `description` | `and update` 再生 | **只能在主工作树**执行；被 CLI 的 `rejectLinkedWorktreeTarget` 拒绝于 linked worktree（`cli/src/commands.ts`） |
| `.opencode/skills/_shared/worktree_merge_check.py` | `local_copy_sync.py` | 与上一条互斥：feature worktree 用镜像工具、主工作树用 `and update` |

`and update` 报「0 处变更」是一条**验收**：它同时证明手改内容与镜像内容没有漂移。

### D6 执行时机固定为「合并落地之后」

本 change 的 apply 门槛不是「任务写完」，而是「`feature/add-host-clean-skill` 已进入 master」。合并前 apply 会删掉仍在生效的档位机器，直接改变门禁行为——那是 `rekey` 的决策，不是本 change 的。

## Risks / Trade-offs

- [Risk] 删掉 `normalize` / `same_path` 后，未来有人需要它们却不知道历史里有 → Mitigation：二者都是纯函数，从 `git log -S "def normalize"` 可取回；且本 change 的提交信息显式写明删除清单。
- [Risk] 守卫用「定义形态」断言，若未来有人把档位符号改个名字重新加回，守卫抓不到 → Mitigation：这是刻意取舍——守卫防的是**这次合并造成的残留回流**，不是禁止任何人重新设计判定；重新引入必须走新 change，届时会重新写测试。
- [Risk] 删除 `--base` 破坏外部调用方 → Mitigation：已全仓扫描，唯一实用调用点在 `main()` 自身与测试；仓库外无消费者（门禁不是发布物）。
- [Risk] `and update` 在 linked worktree 直接失败，误以为「生成物已同步」 → Mitigation：D5 把执行位置写死为主工作树，并以「0 处变更」作为自检信号。
- [Risk] 本 change 长时间不 apply，残留期间有人按旧 docstring 传 `--base` → Mitigation：`--base` 仍被接受（不报错），只是不再影响判定，属低危误导；proposal 已把「越晚清理越危险」写为动因。

## Migration Plan

纯删除 + 文档修正，无数据迁移。

1. 合并落地后，在 change 的专属 worktree 内 apply。
2. 回滚 = `git revert` 单个提交；删除的符号从提交历史可取回。
3. 生成物由入口再生，回滚后重跑一次 `and update` 即可复原。

## Open Questions

（无——删除边界、守卫形态、取代声明落点均已在上文决策；余下只有执行时机这一外部依赖，已由 D6 固定。）
