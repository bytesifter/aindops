# 共享引擎：模块所有权与调用矩阵

## 1. 定位与读者

- **本文**：`skills/_shared/` 的**所有权设计与调用方矩阵**——哪些机制被哪些 skill 消费、为什么这样切分。模块的契约正文（判定口径）以 `skills/_shared/references/` 为唯一权威，本文只指针不复述。
- **上游**：共享引擎组件构成见 [`../../architecture/application.md`](../../architecture/application.md) §4。

## 2. 所有权切分的设计理由

- **机械判定交脚本**（`../../norms/AGENTS-skill.md` §四「脚本 vs LLM 边界」）：取数（worktree / 分支 / change 清单）、复合判定（merge 完备性）、镜像同步等可枚举逻辑下沉 Python 模块；skill 只做编排与语义判断。
- **同口径单一权威**：`worktree_merge_check` 同时被 qualify（前置门禁）与 admit（合并门禁）消费——同一 merge 判据一份实现，两侧不可能漂移。备选「各 skill 自带判定」被否：口径分叉正是要消灭的缺陷。
- **只读性**：`_shared` 运行时模块全部只读（盘点 / 判定 / 同步校验），写操作一律归编排 skill——与「运动员不裁判」的审计域切分同理（`business.md` §2）。

## 3. 运行时模块调用矩阵

| 模块 | 职责 | 调用方 skill | 契约落点 |
|------|------|-------------|---------|
| `worktree_inventory.py` | worktree / 分支 / 会话盘点 | `and-feature-admit` | `references/inventory-contract.md` |
| `worktree_classify.py` | 对象状态归类（双信号模型） | `and-env-tidy`、`and-feature-admit` | `references/classify-contract.md` |
| `worktree_gate.py` | 准入门禁判定 | `and-feature-admit` | `references/gate-contract.md` |
| `worktree_merge_check.py` | change 完备性判定（三态） | `and-feature-qualify`、`and-feature-admit` | 同上（口径同一） |
| `worktree_branch_changes.py` | worktree 携带 change 集合（命名 ∪ diff ∪ 未提交） | `and-feature-qualify` | — |
| `worktree_ops_gate.py` | 操作门禁（可逆 / 记账边界） | `and-feature-qualify` | — |
| `local_copy_sync.py` | feature worktree skills/ → `.opencode/skills/` 本地镜像（会话读到本轮改动） | `and-feature-qualify` | — |
| `skill_cache.py` | skill 资源缓存 | `and-article-validate` | — |
| `iteration_metrics.py` | 迭代度量数据 | （暂无 skill 直接调用，分析用） | — |

> 矩阵与 `skills/_shared/*.py` 实际文件一一对应（2026-10-24 核对）；契约正文以 `references/` 各文件为权威。

## 4. 检查器族与契约文件

- **检查器族**（`skills/_shared/tests/check_*.py`，11 个）：守卫确定性校验——五面一致（I1）、旧名退役（I2）、指针式 spec（I3）、模态统一（I4）、对齐版本（I5）等；消费方为 `and-norm-audit` Step1 与收口套件（位置的唯一声明处在根 `../../AGENTS.md` §六）。
- **契约文件**（`skills/_shared/references/`）：`base-definition.md`（运行时裁决依据）、`safety-redlines.md`（安全地板）、`inventory-contract.md` / `gate-contract.md` / `classify-contract.md`（盘点 / 门禁 / 归类口径）、`verification-pipeline.md`（验证执行顺序契约）。

## 5. 本地镜像的设计理由

feature worktree 侧 `.opencode/skills/` 由 `local_copy_sync.py` 从当前 worktree `skills/` 镜像（验证前必须同步），使会话运行期读到本轮改动；master 侧副本由 `and update` 再生（`../../openspec/specs/andops-cli/`）。[禁止] 跨 worktree 取源——镜像只服务本 worktree 的自举验证，跨源会引入未合并代码。

**最后更新**：2026-10-24
**版本**：1.0
**相关文件**：../../architecture/application.md §4（共享引擎组件表）、../../skills/_shared/references/base-definition.md（裁决依据）
