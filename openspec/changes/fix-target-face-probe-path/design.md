# Design

## Context

`fetch_target_side`（`skills/_shared/worktree_inventory.py:634`）现状：

- `:644` 取机器坐标（`_machine_coords`，读机器声明面）；
- `:647` `namespace = _project_namespace(master_dir)`（改名后为 `aindops`）；
- `:651` `repo = f"~/.andops/repos/{namespace}.git"`——**两个假设同时失真**：根写死旧根 `~/.andops`、仓名由 namespace 派生；目标机实际是 `~/.aindops/repos/andops.git`（D-47 登记的双根并存期：旧根 1.5G / 新根 19M）。
- `:653-660` 单段脚本三段输出，末条 `ls … || echo "#ERR ls"` 决定 ssh 整体 rc；`git -C` 失败只落 stderr，`rc` 仍 0 → `:662` 的分支永不命中，`:666-700` 继续按空 refs 解析，产出 `branches: []`。
- `:667` 唯一的面级判据是 ls 面的 `#ERR` 文本；refs / worktree 两面失败无判据。

约束：目标机为只读面（安全地板 §一 禁止目标机写）；`aind-env-tidy` / `aind-worktree-audit` / `aind-feature-admit` 消费 `source` 与 `branches` / `worktrees`；现有测试以 monkeypatch `_remote_read` 注入 `(rc, out, err)`（`test_worktree_inventory.py:250-310`）。声明面（`.dsh/aindops.yaml`）与机器声明（`.dsh/machines/101.env`）**均无 repo 名字段**。

实施顺序：本 change 在 D-47（`unify-andops-home-root`）之后合入（迭代 README）；届时根已收敛到 `~/.aindops`，双根探测中的旧根只作兼容窗口兜底，旧根移除后候选集删旧根即可。

## Goals / Non-Goals

**Goals：**

- 目标机 refs / worktree / ls 三面在 repo 存在时真观测，在 repo 缺失或命令失败时逐面记因；
- 「空集」与「未观测」在返回值上可判（`[]` vs `None`），且 `source` 能表达部分失败；
- 旧仓名（`andops`）与新仓名（`aindops`）、旧根（`~/.andops`）与新根（`~/.aindops`）的并存期可容错，探测结果留痕。

**Non-Goals：**

- 不做双根迁移或工作树搬迁（D-47 `unify-andops-home-root` 决策面）；
- 不改本地面（`fetch_local_side`）与镜像 / ns 面；
- 不引入目标机写操作（探测只用 `test -d` / `git rev-parse`）。

## Decisions

**D1 目标机 repo 定位 = 根 × 仓名的实存探测，一次 ssh 内完成。**

- 候选根 `~/.aindops`、`~/.andops`（新根优先）；候选仓名取「声明命名空间」（`aindops`）与其历史名（`andops`，来自 `norms/core/retired-names.yaml` 的旧名映射或 `git remote` 仓名兜底）。
- 命中判据：目录存在 **且** `git -C <path> rev-parse --is-bare-repository` 输出 `true`；多命中取优先级最高者，全部命中列表写入 `probe.repo_candidates` 留痕。
- 不读声明面：现状两处声明都无 repo 字段，凭空加读面会把「未声明」误当配置错误；将来声明面新增 `target.repo` 时再接（本 change 只留探测结果字段）。
- 备选：①仅探测新根——旧根存量仓会整面漏检；②沿用 namespace 派生——即现行 bug；③要求人填 repo 名——目标机现状不允许每轮手工声明。

**D2 面板协议 = 逐段哨兵 rc，整段 ssh rc 只判可达性。**

- 脚本形态：`echo <MARK>` → 该段命令 → `echo "<MARK>-rc=$?"`；三段同构。Python 解析时以 `<MARK>-rc=` 行为该面 rc，缺失即记 `rc-missing`。
- 整段 `rc != 0` 保留现行语义：`unobserved:ssh-failed:<tail>`（连接层失败）；仅当整段 rc=0 而某段 rc≠0 时，该面记 `None` + 记因，其余面照常。
- 备选：①`set -e` + 分段——目标机 bash 版本与 `pipefail` 差异会放大失败面；②只判末段 rc——现行 bug；③stderr 文本匹配——脆。

**D3 `source` 三态：`observed` / `partial:<faces>` / `unobserved:<reason>`。**

- `observed` 仅当三面全部成功（含空集）时出现；`partial` 列出失败面（`refs` / `worktrees` / `ls`）；`unobserved` 覆盖「机器坐标缺」「namespace 缺」「repo 探测失败」「ssh 不可达」。
- 返回体新增 `faces: {refs: {rc, reason}, worktrees: {...}, ls: {...}}`，供治理报告记因逐面引用。
- 备选：保持二态（`observed` / `unobserved`）并在空集上糊弄——正是本轮要修的可复核性。

**D4 空集与未观测不可混：**

- 面成功但零行 → `[]`（真空集）；面失败或哨兵缺失 → `None`，并由 `_target_worktree_summary` 的 `undecidable` 承接（已有约定，`inventory-contract.md` 若记录该语义则同步）。

**D5 worktree 目录前缀与 repo 同源解析。**

- `$root/worktrees/<repo_name>` 由解析出的（根, 仓名）派生，而不再用 namespace：目标机实况是 `/root/.aindops/worktrees/andops/`（仓名，非 namespace）。

## Risks / Trade-offs

- [探测脚本变长、目标机 shell 差异] → 只用 POSIX `for` / `if` / `[`，单测覆盖三面板协议；脚本体在单测里可直接断言。
- [新旧根同名仓并存导致歧义] → 新根优先 + `probe.repo_candidates` 全量留痕；歧义只影响取数，不影响写面（本函数只读）。
- [repo 探测多一次目录遍历] → 与三段命令合并为一次 ssh 调用，往返次数不变。
- [报告口径变化导致历史对比失真] → 报告中 `source` 前缀变化在 tidy 侧按新三态解析；下轮 tidy 重测三面并对 2026-11-28 的 100 条基线复核（F-187 原验收条件）。

## Migration Plan

无数据迁移与回滚面：纯只读取数改造，随分支合并生效；回滚 = revert 该 change。合并顺序 = D-47 先、本 change 后；本 change 分支需 rebase 到含 D-47 的 HEAD 后重跑目标机用例。合并后下一轮 `aind-env-tidy` 重测目标机三面，对照基线；差异记入治理报告。

## Open Questions

- 仓名候选是否只取 `aindops` / `andops` 两名，还是也接受 `git remote get-url origin` 的仓名？实现阶段以「探测到即用」为准，候选集写在常量里可后续扩展。
