# 授权单元回收实测（F-87 / change `close-residue-ref-loop`）

- 执行时点：2026-11-24
- 现场：目标机 101，`~/.andops/repos/andops.git`（bare）
- 对象：单元 = 目标机工作树 + `feature/skill-contract-alignment`（其 checkout 分支 ref）

## 一、单元成员与取证

| 成员 | 身份 | 尖端 SHA | 可删性 |
|---|---|---|---|
| 工作树 | `/root/.andops/worktrees/andops/feature/skill-contract-alignment` | `f35433d4ae…` | `git status --porcelain -uall` = 0 行（通道 1 已干净） |
| 分支 ref | `feature/skill-contract-alignment`（目标机 bare） | `f35433d4aea29bcc782aa081edb055117215f6d8` | 对 `origin/master`（`8bba241c`）`merge-base --is-ancestor` = true |

两者属**同一授权单元**：一次授权覆盖「树 + 其 checkout 的 ref」，不拆两轮。

## 二、执行序列（先树后 ref）

| 步骤 | 命令 | 结果 |
|---|---|---|
| 1 | `git -C <bare> worktree add <路径> feature/skill-contract-alignment`（suplly 单元树） | rc=0，HEAD `f35433d4` |
| 2 | `git -C <树> status --porcelain -uall` | 0 行（`path=clean`，`proof=null`） |
| 3 | `git -C <bare> worktree remove <路径>` | rc=0（无 `--force`） |
| 4 | `git -C <bare> branch -d feature/skill-contract-alignment` | rc=0，`Deleted branch … (was f35433d4)` |

## 三、终态（四态账 + 收敛）

| 成员 | 四态 | path | proof | 证据 |
|---|---|---|---|---|
| 工作树 | 已回收 | `clean` | `null` | 删除 rc=0；`worktree list` 不再含该路径 |
| 分支 ref | 已回收 | `clean` | `null` | 删除 rc=0；`for-each-ref refs/heads` 仅剩 `master` |

目标机终态：`worktree list` = bare + `master` 两项；`refs/heads` = `master` 一项 → 该单元完全收敛，**未产生第二轮授权**（F-87 的原缺口即「树删完、ref 下一轮才进候选」）。

## 四、未触发项

- **未合并单元**：本轮目标机无未并入 `origin/master` 的 ref（0 候选）→「甲档逐对象授权」回归路径未触发；[禁止] 虚构对象。授权单元口径不改变甲档门槛。

**最后更新**：2026-11-24
**版本**：0.1.0
