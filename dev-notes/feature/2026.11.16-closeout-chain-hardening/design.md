# 迭代技术方案：2026.11.16-closeout-chain-hardening

- 分支：feature/closeout-chain-hardening
- 批次：2026.11.16

## 背景与约束

本迭代把「收口链」（qualify / admit / tidy / discard）的四个断点一次修齐：对象面缺失（看不见）、回收通道缺失（删不了）、标准重复与豁免双语义（判不一致）、证据落点错误（不断再生残留）。四份 change 的完整动机见各自 `openspec/changes/<name>/proposal.md` 的 Why 段。

约束（不可违反）：

- 执行入口分属固定：qualify 在 feature worktree；admit / tidy / discard 在 master worktree（判据 `skills/_shared/references/safety-redlines.md` §一）。
- 安全地板正文只在 `safety-redlines.md`；skill 标准与 SKILL 只写指针（`norms/AGENTS-skill.md` §四）。
- `skills/_shared/references/*.md` 属 L3 契约：不得出现 `add -A` / `branch -d` / `merge --no-ff` / `kubectl` 字面（`check_no_action_verbs.py` 守卫）；动作字面归消费 skill。
- 本仓 `openspec/` 不设 specs，四个 change 均 `skip_specs: true`。
- 可删性判据、回收四态账、生命周期对象表的唯一权威分别是 `safety-redlines.md` §三 / `reclaim-contract.md` §二·§三 / `lifecycle-object-contract.md` §二·§三；本迭代只增不改其闭集语义。

## 决策摘要

| # | 决策 | 落点 |
|---|---|---|
| D1 | 盘点新增字段用**失败语义 `null` + `*_source`**（未观测 ≠ 空集），三类由二元组投影而非三个数组 | `worktree_inventory.py`、`inventory-contract.md` |
| D2 | `dsh_sessions` 改**单次 scan 双出口**：`build_sessions` 签名与输出逐字段不变，新增归档候选面 | `dsh_sessions.py` |
| D3 | stash 的「可还原」用**可达对象集**判定（判据的机械投影） | `worktree_inventory.py` |
| D4 | 三类对象进报告用**三个新契约小节**（只增不改，既有三节名称 / 列语义 / 位置全不动） | `governance-report.md` |
| D5 | 五段跨 skill 重复收敛到**单一正文** `closeout-orchestration.md`；安全红线**不搬**（仍在地板） | `_shared/references/`、四份 SKILL |
| D6 | tidy 的盘点委托改**复用优先、缺失自跑并记因**（`inventory_source`），替代名存实亡的「无报告即停」 | `and-env-tidy/SKILL.md`、`governance-standards.md` |
| D7 | 两份标准只留**编排**；判据正文全部指针化，并以测试断言「指针可达」 | `verify-standards.md`、`integration-standards.md` |
| D8 | 豁免**语义分离**：计划表态 = 证据义务豁免（T1/G3）；T2 = 集成覆盖（按 profile，不继承），跳层须独立确认 | `gate-rubric.md`、两标准 |
| D9 | admit 门禁读 **feature worktree**；T2 用**每轮独立 detached 树**；T2 证据入库前复跑 checker | `integration-standards.md` §8 |
| D10 | 可删性判据按**内容可还原性**改写（判据①「无不可还原内容」+ 判据③「每条被删内容都有 ref 可达落点」），消除①与③自相矛盾 | `safety-redlines.md` §三 |
| D11 | 三条删除通道可判定化：干净直删 / 白名单清理 / 甲档；**白名单 git clean 不属 `--force`**，并禁 `clean -x`、非 git 手段、手写通配 | 同上 |
| D12 | 目标机分支残留按 **`refs/heads` 差集**枚举，祖先判定在**本机对象库**做（[禁止] 逐条 ssh） | `worktree_inventory.py` |
| D13 | `blocked` 行按 §4.3 推进（`audit` → `reclaimed`、`delete` → `deleted`），只推进 `state`/`last_action`、不改历史语义 | `lifecycle-object-contract.md` |
| D14 | 入口 `prune` 与 `recycle` 防护落在**入口侧**（git 归 skill、runtime 归入口的分界不变） | `deploy/deploy.sh` |
| D15 | 证据落**一次性域** + **收证回传**；「证据不入工作树」以目标机工作树 `git status --porcelain -uall` 为空为判据 | `norms/AGENTS-test.md` §3.2、两标准 |
| D16 | e2e 契约步**不继承证据面**（`env -u EV_ROOT -u EV_LATEST`），其余演练步不变 | `deploy.sh`、`entry-contract.test.sh` |
| D17 | 落点外游离物从只读清单升级为 **owner 三分动作表**；tidy 仍 [禁止] 自行删除 | `governance-standards.md`、报告模板 |

## 关键取舍

- **对齐通道被实测否证**（原计划让 `git merge --ff-only master` 使工作区变干净）：spike 证明 git 只判目标路径是否待写、不做内容比对，同路径同内容的未跟踪件照样被拒；且实跑本仓样本时 ff 成功但工作区仍脏（副本在 master 不存在的坏目录名下）。故**通道 1 收为「本来已干净」**，所有「脏但可还原」走通道 2。这是本迭代最重要的负结果，记录在 `closeout-reclaim-channel` design §D3 以免后人重试。
- **忽略文件是原判据的真盲区**：只含忽略件的现场 `git worktree remove` 会静默连带删除；且 `--ignored` 按目录聚合、`-uall` 也不展开忽略目录 → 取证必须 `--ignored=matching -uall` + 目录条目二次展开。两次演练才把命令修正到可用。
- **不合并 qualify / admit**：入口与写权限是安全边界，合并会让「谁 writes master」不可判。
- **存量 21 棵 / 103 条不随本迭代删除**：候选 ≠ 授权；真实删除演练（reclaim 5.2 / 5.3 / 9.2）与台账关闭（9.4）留给 master 侧一轮，本迭代只交判据、通道、防护与候选面。
- **入口测试不在执行机跑**：执行机无 POSIX bash（`bash` 为 WSL 桩，就绪三态③）；`deploy.sh` 与契约套件只做目标机 stdin 语法校验，运行级验证待推送后由目标机轮次执行。
- **`check_norms` 的调用参数**：正确形态是 `check_norms.py <repo-root>`（即 `.`）；用 `norms` 作参数会产生 20 项「文件缺失」假红，[禁止] 以该形态判定规范检查结果。

## 下游承接项

- **运维轮次**：master 侧一轮执行 reclaim 门槛项（真实删除演练 + 台账关闭）；目标机轮次跑 `deploy/tests/entry-contract.test.sh` 与 preventio 的实测判据。
- **`deploy/deploy.sh` 的 `prune`**：当前为「空集免采 + 计划输出 + 未执行声明」的最小实现，候选判据（`AGENTS-deploy.md` §3.2 四步）尚待补齐，F-53 因此只部分闭合。
- **`docs/`**：`delivery.md` S3 缝与 §6 例外、`assessment.md` 消费面、`operator.md` T1/T2 分栏与三通道、`reclaim.md` §3.1、`contracts/evidence.md` §4 指针均已同步。
- **台账**：F-38 / F-46 / F-50 / F-51 / F-53 / F-54 / F-36 与 F-30 / F-31 / F-42 / F-43 / F-44 由 master 侧按落地状态更新。

**最后更新**：2026-11-16
**版本**：0.1
