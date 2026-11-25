# 目标机基线对齐实测（F-141 / change `fix-target-reclaim-baseline`）

- 执行时点：2026-11-24
- 现场：目标机 101，`~/.andops/repos/andops.git`（bare）+ `~/.andops/worktrees/andops/master`（基准工作树）

## 一、基线陈旧复现

| 项 | 值 |
|---|---|
| 对齐前 bare `master` | `8bd1d6f1301a0a0b40f650aeb5dcdeba8dc6e709`（2026-11-21 尖端） |
| 本机 `origin/master`（fetch 后） | `8bba241c90663c2f736449f883fd7f9f5cf0eb3a` |
| 基准工作树 HEAD | `8bd1d6f1…`（与 bare 同步，同为陈旧） |

## 二、git 语义实测（本 change 的关键发现）

`branch -d` 的「已合并」检查**先看 upstream、再看 HEAD**：

| ref | upstream | bare 陈旧时 `branch -d` | 结论 |
|---|---|---|---|
| `feature/ledger-reliability-norm-surface` @ `9ba76ba4` | 有（已合并） | **rc=0 删除成功**（告警「merged to upstream but not yet merged to HEAD」） | 与基线**无关** |
| `feature/session-lifecycle-boundary` @ `58612186` | **无** | 对齐前按 HEAD 判（陈旧即假拒） | 判据体 = HEAD |

故「是否需要对基」由 `%(upstream)` 决定；「基线陈旧 → 假拒」只发生在**无 upstream** 的 ref 上。
原登记口径「基线落后使乙档 `-d` 判据失效」成立，但触发面需收紧为「无 upstream 的孤儿 ref」。

## 三、对齐执行与结果

```
git -C ~/.andops/worktrees/andops/master fetch origin master   # 604e5d67..8bba241c
git -C ~/.andops/worktrees/andops/master merge --ff-only FETCH_HEAD
```

| 项 | 值 |
|---|---|
| 对齐后 bare `master` | `8bba241c90663c2f736449f883fd7f9f5cf0eb3a` = `origin/master` ✓ |
| 对齐后无 upstream 已合并 ref 删除 | `feature/session-lifecycle-boundary` → `Deleted branch … (was 58612186)`，rc=0 |
| 对齐后 bare 剩余 ref | `feature/skill-contract-alignment`（有 upstream）、`master` |

对齐只做快进（`--ff-only`），不改写任何提交；前后 SHA 双留痕（上表）。

## 四、未触发项

- **未合并孤儿**：本轮目标机无未并入 `origin/master` 的分支 ref（0 候选）→「`unmerged` 保留 + 记因」路径未触发；
  [禁止] 虚构对象验证。规则已落 `discard-standards.md` §五 / §八 与 `integration-standards.md` §五.1，下一轮遇真实对象时按此判定。

**最后更新**：2026-11-24
**版本**：0.1.0
