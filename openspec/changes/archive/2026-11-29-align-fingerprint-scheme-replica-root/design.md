# Design

## Context

- **两处取根同病**：`worktree_merge_check.py:415` 的 `_MODULE_ROOT = Path(__file__).resolve().parents[2]` 与 `declaration_root.py:26-28` 的 `_repo_root()` 是同一写法、同一缺陷。分发副本位于 `<仓根>/.dsh/skills/_shared/`，`parents[2]` 得到 `<仓根>/.dsh/`。
- **同文件已有正确实现**：`worktree_merge_check.py:688-702` 的 `_resolve_repo_root(anchor)` 次序 = `git rev-parse --show-toplevel` → 沿父链找含 `norms/agents-defaults.yaml` 的目录 → `None`，其 docstring 已点名本缺陷（F-173 同族）。缺陷只在于取根调用点没复用它。
- **常量在 import 期求值**：`FINGERPRINT_EXCLUDES = load_fingerprint_excludes(_MODULE_ROOT) or FALLBACK`（:416），`fingerprint_scheme()`（:458-469）默认消费该常量。所以修复必须发生在 import 期，不能推迟到调用期。
- **不得改口径值**：实测源面 `fingerprint_scheme() = aeba16f6acd1`（声明清单含重复 `tasks.md`），分发面 `= 0adb34168f2f`（兜底清单）。仓内 186 份存量证据用前者；去重会改口径，归 F-174。
- **分发约束**：新原语必须住在 `skills/_shared/` 内（随 `local_copy_sync.py` 一起镜像），不得依赖 `skills/` 之外的模块；下游项目可能无 git（纯分发目录）→ 需要 marker 父链兜底。

## Goals / Non-Goals

**Goals:**

- 源面与分发面**同一**取根结果 → `FINGERPRINT_EXCLUDES` / `fingerprint_scheme()` / `declaration_root.HOST_DIRS` 三者在两处一致。
- 取根逻辑**单份实现**（消除同文件两份 + 跨文件第三份）。
- 修复可被机械回归：临时仓 + 分发副本 import 的用例覆盖，不靠人工换副本比对。

**Non-Goals:**

- 不去重排除面（F-174）、不改排除段集合、不改算法 id、不改「绑代码树而非 commit」的指纹绑定方式。
- 不动 `declaration_root.sh`（shell 面按传入的项目目录工作，无 `parents[2]` 等价缺陷）。
- 不为下游项目的非标准布局（norms 不在仓根）新增推断；该情形走兜底并记因。
- 不重跑 / 重写任何存量证据（`fingerprint_scheme` 修后与 186 份一致，其余按 `evidence-contract.md` 的三态语义原样处置）。

## Decisions

### D1 新增 `skills/_shared/repo_root.py`，而不是复制逻辑或只用 git

- 内容：`resolve(anchor) -> Path | None`，次序 = `git rev-parse --show-toplevel` → 沿父链找 `norms/agents-defaults.yaml` → `None`。
- 理由：三处调用方（`worktree_merge_check` 常量 / `worktree_merge_check._resolve_repo_root` / `declaration_root._repo_root`）共享一份实现；复制会让「解析次序」变成三份可各自漂移的事实。
- 备选：只在 `declaration_root` 里复制 10 行。否决——同一判据两份实现，回归面翻倍，与 F-173 的成因（同判据两份实现）同型。
- 备选：复用 `declaration_root` 作为根原语。否决——`declaration_root` 的语义是「探测声明面根（宿主目录）」，塞进仓根解析会让它名实不符。

### D2 解析次序：git 优先，marker 次之

- 理由：git 给出**工作树边界**的权威答案——在本仓的批次 worktree 里，`.dsh/skills/_shared/` 解析到**该 worktree 根**（而不是主树）；两处 `norms/agents-defaults.yaml` 内容同源，故 scheme 一致，这正是期望。
- marker 兜底：下游项目可能把技能装进不带 git 的目录（或 `and init` 后未初始化仓库），此时按 `norms/agents-defaults.yaml` 存在性沿父链定位。
- 两者皆 `None` → 调用方回落各自既有兜底并记因（不抛错：指纹/声明面路径不能因取根失败而整体崩）。

### D3 常量仍在 import 期求值

- 理由：`fingerprint_scheme()` 与 `code_fingerprint()` 默认消费模块级常量；改成每次调用重解析会带来每指纹一次 yaml 读取，且让测试注入面（`excludes=` 参数）语义变得含糊。
- 实现：在 `_MODULE_ROOT` 之前新增 `_defaults_root()` 薄函数（调 `repo_root.resolve(Path(__file__))` 失败回 `_MODULE_ROOT`），`FINGERPRINT_EXCLUDES = load_fingerprint_excludes(_defaults_root()) or _FINGERPRINT_EXCLUDES_FALLBACK`。
- 备选：把解析塞进 `load_fingerprint_excludes(root)`。否决——该函数已有明确签名（root 由调用方给），缺陷在调用点。

### D4 `_MODULE_ROOT` 降级为最后兜底，不删除

- 理由：它是解析失败时的可观测落点；删除会让 `load_fingerprint_excludes` 缺少兜底根。加注释写明「仅最后兜底，正常路径由 `repo_root.resolve` 给出」。
- `_resolve_repo_root(anchor)` 保留公开签名，改为薄委托 `repo_root.resolve(anchor)`；`gate_paths_for` 等既有调用点不改。

### D5 `declaration_root._repo_root()` 失败回 `parents[2]`，不抛错

- 理由：该函数只服务 `_hosts_config()` 读 defaults；解析失败时用模块位置兜底能让「单文件被拷出去跑」的场景仍有旧行为，且 `_hosts_config` 已有「读不到即告警 + 回落」的既有语义。
- 效果：假告警消失（正常仓内副本能读到 defaults）；真读不到时才告警。

### D6 分发面回归用 importlib 加载副本，不用子进程

- 理由：副本目录内 sibling 模块齐全，`importlib.util.spec_from_file_location` + 临时把副本目录置于 `sys.path[0]` 即可真实复现 `__file__` 位置；子进程方式会引入 CLI 参数面耦合。
- 用例骨架：临时目录 `git init` → 写 `norms/agents-defaults.yaml`（与仓内不同值的 `fingerprint.excludes`）→ `shutil.copytree(skills/_shared, tmp/.dsh/skills/_shared)` → 加载副本 → 断言 `FINGERPRINT_EXCLUDES` 等于临时声明清单、`fingerprint_scheme()` 与「同样加载源面」相等。
- 依赖 git 的用例在 `git` 不可用时 `pytest.skip("git 不可用")` 并记因，不静默通过。

## Risks / Trade-offs

- **改口径即令部分存量证据不可比**：修后口径 = `aeba16f6acd1`（186 份一致），但 38 份 `0bb77c301f39` 与 36 份 `b04fd26ff859` 仍不可比 → 处置：本 change 不动它们（那是历史口径变更的既有状态）；验收只断言「修后不新增不可比面」，即分发面不再产生第三个值。
- **批次 worktree 与主树各算一次**：两处 `norms/agents-defaults.yaml` 内容同源（同一提交），scheme 相同 → 处置：用例断言「两处相等」而非「等于某个常量」；同时把 `aeba16f6acd1` 作为**当前基线**记在 tasks 里，F-174 去重时必须同步更新。
- **git 优先可能被裸目录骗过**：若 `<仓根>` 外还有外层 git 仓库（如 `.agents/worktrees` 的父仓），`rev-parse` 仍返回最近的 toplevel（worktree 根），正确；若技能被拷到某个无关仓库内，会读到该仓库的 `norms/`——处置：marker 判定要求 `norms/agents-defaults.yaml` 存在，无关仓库通常没有该文件，回落 None。
- **镜像同步引入副本脏面**：`.dsh/skills/` 随本 change 提交，属预期；由 `check_skill_copy_sync.py` 守卫。

## Open Questions

（无）
