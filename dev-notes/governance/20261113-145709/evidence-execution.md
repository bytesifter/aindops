# 集成验证执行留档（master 集成验证，20261113-145709）

- 执行入口：目标机 101 `~/.andops/worktrees/andops/master`（HEAD `16b2dec`，与 `origin/master` 一致）
- 代码指纹：`7d444c50c3a8c994f7ba75f01e0c41418b9a333c463cb703c7f909956aef6326`（全层一致）
- 入口就绪：`check --json` → `{"overall":"pass"}`
- 预热：入口未暴露 `warm` → 不适用

| 步 | 形态 | 句柄 / 结果 | 证据目录（目标机时间戳） |
|----|------|-------------|--------------------------|
| unit/andops | `test --layer unit --async` → `wait` → `collect` | 416/416 pass（`runner rc=0`） | `20261113-153611/evidence/unit/andops` + runs |
| unit/cli | 同上 | 112/114 + 2 skipped（`runner rc=0`） | `20261113-153620/evidence/unit/cli` + runs |
| build | 同步 | 零清单幂等成功、零镜像 | — |
| up | 同步 | 幂等确保 ns `andops-master` | — |
| systest/andops | `test --layer systest --async` → `wait` → `collect` | 28/28 pass | `20261113-153951/evidence/systest/andops` + runs |
| e2e | 同步（[禁止] async） | pass（build → up → check → smoke → recycle ×2 → entry-contract） | `20261113-153959/evidence/e2e` + runs |

- 证据回传：上述四个目标机目录的 `evidence/` 内容已并入 `dev-notes/governance/20261113-145709/evidence/`（`unit/`、`systest/`、`e2e/`、`runs/`），目标机原始件未删。
- 已知偏差（F-27）：入口对 master 的证据根按调用时刻新建时间戳目录，submit / collect 各自一个；本条与本轮 T2 目录不同源，回传后按本档案袋归位。
- 失败与异常：无。
