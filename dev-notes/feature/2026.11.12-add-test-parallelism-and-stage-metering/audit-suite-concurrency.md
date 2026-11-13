# spike 审计：shell 套件并发安全清单（tasks 1.1 / 1.2，设计 D2 前置）

- 审计对象：`skills/*/tests/*.test.sh` 全量 28 个（systest 层义务套件集，`deploy/project.yaml` 声明驱动）。
- 审计方法：全量 grep 四类模式——① `mktemp` 临时目录使用；② 固定 `/tmp/` 路径写入（`> /tmp/` / `mkdir -p /tmp/x` / `rm -rf /tmp/x`）；③ 仓库树写入（对 cwd=/work 的写操作）；④ 进程级 `export`（进程隔离，不跨套件）。逐命中人工甄别「真实写盘」与「守卫函数实参字面量 / 负样例脚本文本」。
- 执行环境假设：worker 池内每套件独立 bash 进程（cwd 同为 /work，互不影响 cwd / env），suite 间无共享可变状态即为安全。

## 逐套件结论（28/28）

| 套件 | 临时状态 | 结论 |
|------|---------|------|
| and-env-ready/read-face-contract | `mktemp -d`（FIX） | 可直接并行 |
| and-machine-manage/addressing | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/apparmor-unification | `mktemp -d`（TMPF） | 可直接并行 |
| and-machine-manage/capability-selection | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/check-host-baseline | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/check-ingress-probe | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/cpu-quota-default | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/dashboard-catalog | `mktemp -d`（tmpdir / rt） | 可直接并行 |
| and-machine-manage/dashboard-idle-semantics | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/floor | 守卫实参字面量（`fl_guard fs rm /tmp/nope` 等，不真写盘） | 可直接并行 |
| and-machine-manage/host-baseline-gate | `mktemp`（f）/ `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/host-baseline-manifest | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/host-watch | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/image-name-align | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/ingress-config-declared | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/invariants | 守卫实参字面量（`fl_guard fs rm ...`，不真写盘） | 可直接并行 |
| and-machine-manage/machine-env-prefix | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/observe-consistency | 守卫实参字面量（同 floor 族） | 可直接并行 |
| and-machine-manage/observe-readonly | 静态腿只读；NEG 负样例脚本文本构造（`rm -rf /tmp/andops-observe-allowlist-negative` 为写入 NEG 文件的内容，非真执行；行为腿默认 SKIP） | 可直接并行 |
| and-machine-manage/owner-coverage | `probe=/tmp/coverage-probe` 为 `fl_owner_classify` 分类函数实参（纯函数，不触盘） | 可直接并行 |
| and-machine-manage/owner-gate | `mktemp -d`（TMPM / OFFROOT / TMPA / TMPR） | 可直接并行 |
| and-machine-manage/prepare-configure-contract | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/provision-dag | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/registry-ui-surface | `mktemp -d`（TMP） | 可直接并行 |
| and-machine-manage/runner-images | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/storage-class | 只读断言（无临时状态） | 可直接并行 |
| and-machine-manage/version-compare | 纯函数断言（无临时状态） | 可直接并行 |
| and-machine-manage/version-defaults | 纯函数断言（无临时状态） | 可直接并行 |

## 结论（tasks 1.2）

- 需修：**0 处**（全量 28 套件均可直接并行；「预计 1-2 处」的疑点——`/tmp/coverage-probe` 与 `/tmp/andops-observe-allowlist-negative`——经甄别均为函数实参 / 脚本文本，非真实写盘）。
- 佐证实测：本地以两套件并发（`read-face-contract` ∥ `version-compare`）+ 同套件双实例（`version-compare` ×2）交叉执行，全部 rc=0（记录于 qualify 验证轮次）。
- 残余风险记账：worker 池内每套件继承同一 cwd（/work）——套件 [禁止] 向仓库树写入，现状 grep 无仓库写命中；该约束由审计清单背书，后续新增套件须遵守（并入 suites.log 段分隔可见性）。

**最后更新**：2026-11-12
