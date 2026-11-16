# change↔代码一致性核对报告

- 迭代：2026.11.16-closeout-chain-hardening
- 分支：feature/closeout-chain-hardening
- 核对时刻：2026-11-16（HEAD = 分支尖端）
- 判定档位（`profile`）：delivery
- 核对能力：openspec 自带 `verify-change` 判据（三维度：Completeness / Correctness / Coherence）
- 输入：本迭代携带的 4 个 change，**于本步重取**（不复用前置门禁快照）
  - `closeout-residue-surface`
  - `refactor-closeout-standards`
  - `closeout-reclaim-channel`
  - `closeout-evidence-prevention`
- 声明：四个 change 均 `skip_specs: true`（本仓 `openspec/` 不设 specs，`AGENTS.md` §六.9）→ **Spec Coverage / Requirement Implementation Mapping / Scenario Coverage 三维度记为「不适用（skip_specs）」**

## 可复核 CRITICAL 数：0

（定义：引用了具体 `<file>:<lines>` 证据、可直接复核位置的 CRITICAL。本报告 0 条 → 不触发停止纪律第 5 条。）

## 一、Completeness（任务完成度）

| change | 完成 | 判定 | 未完成项性质 |
|---|---|---|---|
| `closeout-residue-surface` | 29/29 | complete | — |
| `refactor-closeout-standards` | 19/19 | complete | — |
| `closeout-reclaim-channel` | 19/27 | **incomplete（8）** | 全部压在三个门槛：真实删除演练（5.2/5.3/9.2）、目标机/入口测试（6.1/6.2/7.1）、台账（9.4）+ 评审确认（1.4） |
| `closeout-evidence-prevention` | 13/18 | **incomplete（5）** | 全部压在门槛：套件运行（4.2/4.3）、目标机实测（6.1）、跨组守卫（6.2）、三件套下游项（6.3） |

**CRITICAL（无位置证据形态，不计入可复核 CRITICAL）**

- `closeout-reclaim-channel` 8 条、`closeout-evidence-prevention` 5 条任务未勾。
- **处置：人已判接受**——门槛项按裁决留到 master 侧一轮（真实删除需授权 + master 入口；入口测试需推送后目标机；台账单写者在 master 侧）。本报告如实记录，不把 13 条记为已完成。
- 建议：由 master 侧 `and-feature-admit` / 后续 discard 轮补齐；`closeout-reclaim-channel` 归档前须完成 9.2 演练。

## 二、Correctness（实现映射）

**不适用（skip_specs: true，无 delta specs 可映射）。**

作为替代证据（不作为门禁输入）：本迭代的判据落地由 465 个单元用例与七个守卫机械承担，覆盖映射见 `test-plan.md`「通过标准」。

## 三、Coherence（设计与代码一致）

### 3.1 Design Adherence（逐 change 抽样核对关键决策）

| change | 决策 | 落点证据 | 判定 |
|---|---|---|---|
| surface | D1 二元组投影（attached × merged） | `worktree_inventory.py` `_target_branch_summary` | 一致 |
| surface | D2 失败语义 `null` + `unobserved:*` | `fetch_target_branches` 四个 unobserved 分支 | 一致 |
| surface | D3 单次 scan 双出口 | `dsh_sessions.scan` + 两个公开入口 | 一致 |
| surface | D5 三小节只增不改 | `governance-report.md` 位置断言（测试） | 一致 |
| refactor | D3 豁免分离（计划只免证据义务） | `gate-rubric.md` waiver 行 + 两标准 | 一致 |
| refactor | D4 门禁读 feature worktree | `integration-standards` §3.1 | 一致 |
| refactor | D5 T2 隔离树 | `integration-standards` §8.1 | 一致 |
| reclaim | D3 通道 1 退到通道 2（spike 证伪对齐） | `safety-redlines.md` §三 三通道 | 一致（负结果已记录，未重试对齐） |
| reclaim | D2 四态闭集不变、`path`/`proof` 为投影 | `reclaim-contract.md` §三 | 一致（四态仍 4 行） |
| prevention | D1 不改入口默认证据根、消费方双段显式 | `AGENTS-test.md` §3.2（落点 + 回传指针） | 一致 |
| prevention | D3 只碰 e2e 契约步 | `deploy.sh:1276-1278` | 一致（不碰 recycle/prune 路径） |

### 3.2 Code Pattern Consistency

- 新增测试命名与既有 `test_*.py` 一致、`sys.path.insert` 引导一致、断言风格（monkeypatch 模块函数）一致。
- 新增 L3 契约 `closeout-orchestration.md` 的元数据尾部（最后更新 / 版本 / 相关文件）与同类文件一致。
- `deploy.sh` 新增 `verb_prune` 与既有 `verb_*` 同构（参数解析 + 状态输出 + return）。
- **SUGGESTION**：`deploy.sh` 的 `verb_prune` 目前为最小实现（候选判据未落地），后续补 `AGENTS-deploy.md` §3.2 四步时建议与 `verb_recycle` 的判定段同构、复用 `_recycle_image_digest` 一类原语，避免两套 registry 判定。

## 四、WARNING / SUGGESTION

- **WARNING**：`closeout-reclaim-channel` 9.2（活锁断开演练）未执行 → 该 change 的核心价值（残留在真实对象上被回收）尚无端到端证据；仅判据与通道落地。建议在 master 侧一轮里作为归档前置完成。
- **WARNING（已解除）**：e2e 层（`needed`）**已在闭环步骤 9 实际执行**——全动词演练 build→up→check→smoke→recycle×2→entry-contract，`rc=0`，`test-reports/latest/e2e/summary.json` 记 `status=pass`（`timestamp=2026-11-16T18:14:25`）。本节前一版本写作「本轮未执行（执行机无 POSIX bash）」，那是**取证前**的预判；实跑结果表明目标机侧可执行，故更正为已执行。（执行机无 POSIX bash 仍然成立，影响的是 `deploy/tests` 的运行位置，不影响 e2e 跨缝执行。）
- **SUGGESTION**：`closeout-evidence-prevention` 6.3 的 `requirements.md` 下游承接项已写入本迭代三件套，但「下游承接」的落地验证需等目标机轮次。

## 五、结论

- 可复核 CRITICAL 数：**0** → 不触发停止纪律第 5 条，闭环可继续。
- 未完成任务 13 条：**人已判接受**（门槛项归属 master 侧），本报告留痕，不作为「实现完成」记录。
- 停止纪律第 1 条（未完成任务经人判为 apply 未完成）**未命中**：本次人判为「放行至 master 侧」，非「apply 未完成即停」。

**最后更新**：2026-11-16
**版本**：0.1
