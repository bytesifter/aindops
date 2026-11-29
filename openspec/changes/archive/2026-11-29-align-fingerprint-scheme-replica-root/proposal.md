# Proposal

## Why

同一份引擎在源面与分发面算出两个不同的指纹口径，导致门禁把「自己刚产出的证据」判成口径不可比（伪阻断）。2026-11-29 本树实测：

| 面 | `_MODULE_ROOT` | `FINGERPRINT_EXCLUDES` | `fingerprint_scheme()` |
|---|---|---|---|
| 源 `skills/_shared/` | 仓根 | 声明清单（含重复 `tasks.md`） | `aeba16f6acd1` |
| 分发 `.dsh/skills/_shared/` | `<仓根>/.dsh` | 内置兜底清单 | `0adb34168f2f` |

成因是取根方式：`skills/_shared/worktree_merge_check.py:415` 与 `skills/_shared/declaration_root.py:26-28` 都用 `Path(__file__).resolve().parents[2]`——分发副本落在 `<仓根>/.dsh/skills/_shared/` 时解析到 `<仓根>/.dsh/`，读不到 `norms/agents-defaults.yaml`，静默回落到内置兜底。

后果（已实际发生，台账 F-173）：20261126-223246 准入轮，同一 change 用镜像副本跑 `allowed=false`（4 条口径不可比 + shell-syntax stale），换仓根源副本同参跑 `allowed=true` 全绿。执行者只有两条路——误诊重跑真机测试，或凭经验换副本绕过；两条都让门禁的可执行性失真。

同一缺陷在声明面还有第二个可观测症状：分发副本人 `declaration_root` 每次都打印 `[declaration-root] 未读到 norms\agents-defaults.yaml，回落内置兜底清单`——**假告警**（本仓 `hosts.dirs` 与兜底恰好同值，行为侥幸正确，但对下游项目一旦声明值不同于兜底就会真错）。

修后口径收回 `aeba16f6acd1`，与仓内 186 份存量证据一致（实测 1280 份 `summary.json`：186 份 `aeba16f6acd1`、38 份 `0bb77c301f39`、36 份 `b04fd26ff859`、1020 份缺字段），不新增「不可比」面。

## What Changes

- **新增单一取根原语** `skills/_shared/repo_root.py`：`resolve(anchor)` 次序 = `git rev-parse --show-toplevel` → 沿父链找含 `norms/agents-defaults.yaml` 的目录 → `None`。
- **`worktree_merge_check.py`**：`FINGERPRINT_EXCLUDES` 的读取根改用新原语（`_MODULE_ROOT` 降为最后兜底）；既有 `_resolve_repo_root(anchor)`（:688-702，其 docstring 已点名 F-173 同族缺陷）改为委托新原语，消除同文件两份取根实现。
- **`declaration_root.py`**：`_repo_root()` 改用新原语；解析失败回 `parents[2]`（保持既有行为，不抛错），使假告警只在**真**读不到声明文件时出现。
- **回归用例**：临时 git 仓库 + 把 `skills/_shared/` 复制到 `<tmp>/.dsh/skills/_shared/`，importlib 加载副本，断言副本的 `FINGERPRINT_EXCLUDES` 与 `fingerprint_scheme()` 等于源面结果、`declaration_root.HOST_DIRS` 取到声明值而非兜底。
- **镜像同步**：`local_copy_sync.py` 刷 `.dsh/skills/`（副本即被测面，必须同时修）。
- [禁止] 顺手去重 `fingerprint.excludes` 里的重复 `tasks.md`——那是台账 F-174 的对象；本 change 动它会改变 `fingerprint_scheme()`，使 186 份 `aeba16f6acd1` 证据全部失配。
- [禁止] 改排除面集合本身、改算法 id `sha256-ls-tree-v1`、改指纹绑定方式（绑代码树而非 commit）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/repo_root.py`（新增）
- `skills/_shared/worktree_merge_check.py`（`_MODULE_ROOT` / `FINGERPRINT_EXCLUDES` / `_resolve_repo_root`）
- `skills/_shared/declaration_root.py`（`_repo_root`）
- `skills/_shared/tests/`（新增 `test_repo_root.py`；`test_worktree_merge_check.py` 与 `test_declaration_root.py` 增分发面用例）
- `.dsh/skills/`（镜像同步）
- 台账承接：F-173

## 上游引用

- 指纹口径标识与三态比较语义：`skills/_shared/references/evidence-contract.md`
- 代码指纹的排除面单一权威与路径段匹配规则：`norms/flow/AGENTS-test-flow.md` §1.2
- 排除面取值面（唯一权威，本 change 不动其内容）：`norms/agents-defaults.yaml` `fingerprint.excludes`
- 声明面根探测规则：`skills/_shared/references/base-definition.md` §六
- 准入 / 准出对证据口径的消费：`skills/and-feature-assess/references/gate-rubric.md`、`skills/and-feature-qualify/references/verify-standards.md` §三
- 台账：F-173（同批不同对象：F-174 = 排除面去重）

## 触碰路径

```text
skills/_shared/repo_root.py
skills/_shared/worktree_merge_check.py
skills/_shared/declaration_root.py
skills/_shared/tests/
.dsh/skills/
```
