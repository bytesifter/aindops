# Design

## Context

动机见 `proposal.md - Why`。当前约束（已核实）：

- `worktree_inventory.py` 的 `run()` 用 `subprocess.run([cmd...])` 字面名调用外部 CLI，`except FileNotFoundError` 返回 `127`；`fetch_changes()` 因此产出「空集 + `cli-failed`」，而 `build_inventory()` 不做分流。
- 本机实测：`shutil.which('openspec')` = `D:\Program Files\nodejs\openspec.CMD`；以该绝对路径 `list --json` rc=0、stdout 511 字节。
- DSH 会话根 = `~/.dsh/sessions/`，目录名由 cwd 编码（`mangled_name`）；本仓实测 `--D-code-andops--` 27 会话、`--D-code-andops-.agents-worktrees-dsh-7d6abda0-796d--` 与 `...-dsh-c51d59cd-9b35--` 各 1 会话；`dsh_source.resolve_project()` 只命中 master 目录，`dsh_sessions.scan(project_dir)` 只扫该目录。
- `dsh_sessions.scan` 取 `cwd` 为「首帧 cwd or projcache `identity.cwd`」，两者都是**启动时值**，不是工作树归属的证据。
- `worktree_classify` 读 `inventory["sessions"]` / `changes` 等字段，当前不读任何源状态；`build_inventory` 已产出 `source_reasons`，但 classify 未消费。
- `worktree_merge_check` 的 change 门控走 `worktree_branch_changes.change_statuses_with_source`，失败时已拒绝（F-28 记「gate 则拒绝」），措辞与 classify 不一致。
- 本仓 `openspec/` 不设 specs，`.openspec.yaml` 已声明 `skip_specs: true`。

## Goals / Non-Goals

**Goals:**

- 三处 fail-open 收敛为「数据面不可信 → 拒判」，且拒判原因可指着源与字段。
- 会话归属从「启动 cwd」改为「宿主会话目录」，使「某工作树有无会话」可复核。
- 数据面状态只有一个计算点（inventory），classify 与 gate 只消费。

**Non-Goals:**

- 不改 `worktree_branch_changes.py` 的携带集口径。
- 不扩 `disposal` 闭集（仍 `solidify` / `cleanup` / `recycle` / `keep` / `stuck` / `purge` / `pending_merge`），只增 `undecidable` 标记。
- 不覆盖 opencode 宿主的会话目录形态（本仓现为 DSH；opencode 路径保持现状，源状态同样上报）。
- 不在本 change 修正已归档 change 的证据或台账。

## Decisions

### D1 外部命令解析：统一走 `resolve_executable`

**选择**：新增 `resolve_executable(name)`（`shutil.which`，Windows 由 which 处理 PATHEXT），`run()` 接收解析后的路径；解析失败返回 `(None, "unresolved:<name>")`，`fetch_changes()` 返回 `([], "unresolved:openspec")`，`build_inventory()` 据此写 `data_plane.changes`。

**理由**：which 与 Windows shim 的语义由标准库保证，实测 rc=0；`run()` 保留 `FileNotFoundError` 捕获作为兜底，但不再把兜底结果当「源可用」。

**备选**：硬编码 `openspec.cmd`（否决：跨平台脆弱且重复实现 PATHEXT）；`shell=True`（否决：引号与输出解析脆弱，参考 F-12 教训）。

### D2 会话归属：以宿主会话目录为准，`mangled_name` 正向映射

**选择**：`dsh_source.project_session_dirs(master_dir)` 返回 `{dir, worktree_path}` 映射——候选 = `mangled_name(master_dir)` ∪ 对 `<repo>/.agents/worktrees/*` 逐目录算 `mangled_name`，只收 `~/.dsh/sessions` 下实际存在的目录。`dsh_sessions.scan(dirs)` 逐会话以其**所属目录**定 `directory`；会话自身 cwd 只作校验，与所属目录不符记 `attribution=mismatch`（仍以目录归属为准）。

**理由**：宿主为每个 cwd 建独立目录是结构事实（实测 3 个）；首帧 cwd / projcache 都是启动时值，正是 F-52 的失真源。正向计算避免 mangled 反解的有损与撞名。

**备选**：改读 projcache `identity.cwd` 为权威（否决：实测全部折叠 `D:\code\andops`）；反解目录名（否决：编码有损）。

### D3 归属三态：partial 视同降级

**选择**：`data_plane.attribution` 取 `ok` / `partial:<n>`（部分会话无可归属目录，附清单）/ `degraded:<reason>`（目录集不可读或 sessions 源失败）。**partial 与 degraded 对「无会话」判据等价**——都不得据此推断「该工作树没有会话」。

**理由**：partial 下「无会话」可能是漏扫，不是事实；把两者分开只用于报告呈现，不用于放行判定。

### D4 数据面三态与依赖矩阵（默认拒判）

**选择**：`data_plane` 为 `{<source>: {"status": "ok|degraded:<reason>|unobserved:<reason>", "reason": "<原文>"}}`，至少覆盖 `changes` / `sessions` / `attribution` / `target_branches` / `stashes`；保留既有 `source_reasons` 字段不动。classify 的依赖矩阵：

| 处置 | 依赖源 | 源非 ok 时 |
|---|---|---|
| `cleanup`（代码对象，含无沙箱分支） | `changes`（in-progress 门控）+ `sessions`/`attribution`（会话信号） | 降为 `keep` + `undecidable=true` + 原因前缀「数据面退化（<源>）」 |
| `recycle` | `sessions`/`attribution` | 降为 `keep` + `undecidable=true` |
| `purge`（孤儿记录） | `sessions`（活跃落点阻断） | 降为 `keep` + `undecidable=true` |
| `solidify` | 无（纯 git 状态，无条件固化） | 不变 |

旧输入缺 `data_plane` → 一律按 `degraded:legacy-input`（并置 `legacy_input=true`），即默认拒判。

**理由**：拒判只落在**清理方向**，固化方向不动——固化是保工作，方向安全。

**备选**：任一族退化即整体拒输出（否决：单源退化会吞掉无关结论，违背「逐类记因、逐对象处置」）。

### D5 门控与 classify 用同一原因码

**选择**：change 门控的**实际承载模块**（实现期修正：`worktree_merge_check.judge` 不消费盘数据，change 门控在门禁侧由 `worktree_gate.py` 的 G4、在三态判定侧由 `worktree_branch_changes.collect` 承担）在 `data_plane.changes` 非 `ok` 时输出 `changes_undecidable:<status>` 并 fail-closed；原因码由 `data_plane.changes_code()` 单一生成，classify 与 gate 共用。

**理由**：同一真相应在两处呈现同一措辞，否则治理报告与门禁报告互相矛盾（既有 `dev-notes/governance` 报告已出现过口径差异）。

### D6 观测分层：inventory 计算，下游只消费

**选择**：`data_plane` 只在 `build_inventory()` 计算；classify / gate 不重复解析源，只读字段。

**理由**：单一计算点避免两处口径漂移；classify 保持纯函数（输入 JSON → 输出处置），便于单测注入任意源状态。

## Risks / Trade-offs

- [风险] DSH 会话目录编码规则变化 → 缓解：`mangled_name` 是唯一编码点，补「目录不存在 / 匹配失败」单测；匹配失败记 degraded，不静默。
- [风险] 默认拒判使治理轮「不动」 → 缓解：报告「要点·需要你处理」显式列未可判对象与原因；这是接受的取舍（宁可不动，不可误删）。
- [风险] 旧 fixture / 旧输入无 `data_plane` → 缓解：fixture 显式补字段；`legacy-input` 分支有独立用例并断言「不产出 cleanup」。
- [风险] 多目录扫描带来额外 I/O → 缓解：只扫 mangled 命中目录，不遍历会话根全部候选；本仓会话量级 ~30。

## Migration Plan

1. 改引擎 + 补单测（本机可全绿）。
2. `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills` 镜像，`check_skill_copy_sync.py` rc=0。
3. 治理标准与契约文本更新（指针化，不复述引擎实现）。
4. 回滚：改动为代码 + 标准文本，`git revert` 即回退；`data_plane` 是新增可选字段，回退后旧消费者无兼容问题。

## 执行记录（验证，2026-11-16）

本轮实测（命令 + rc，供 verify 报告引用）：

- `python -m pytest skills/_shared/tests -q` → `487 passed`
- `python skills/_shared/tests/check_norms.py .` → rc=0
- `python skills/_shared/tests/check_contracts.py .` → rc=0
- `python skills/_shared/tests/check_skill_contracts.py` → rc=0
- `python skills/_shared/tests/check_lifecycle_object_list.py` → rc=0
- `python skills/_shared/tests/check_skill_copy_sync.py` → rc=0（`local_copy_sync.py` 后 0 处不一致）
- 实跑盘点（`--master-dir D:\code\andops`）→ `data_plane` 六项全 `ok`、`changes=2`、`sessions=21`、`attribution=ok`

## Open Questions

- 非本仓 / 目标机侧 DSH 会话目录是否也需纳入归属（目标机当前不作为治理入口）——若后续需要，另立 change。
