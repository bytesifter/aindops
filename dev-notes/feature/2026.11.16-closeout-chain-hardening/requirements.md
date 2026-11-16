# 迭代需求：2026.11.16-closeout-chain-hardening

- 分支：feature/closeout-chain-hardening
- 批次：2026.11.16

## 需求清单

- R-1 盘点面把「看不见的对象」补进 JSON：目标机 bare 仓分支 ref（含被工作树占用 / 无工作树已合并孤儿 / 无工作树未合并三类投影）、已归档会话候选、`git stash` 清单；且「未观测」必须可与「空集」区分。
- R-2 治理报告与废弃标准同步承载三类新对象：报告增三个**契约小节**（稳定名、位置固定、空集也落行），废弃候选来源扩为六小节，并写明「候选 ≠ 授权」。
- R-3 四份收口 skill（qualify / admit / tidy / discard）的五段跨 skill 近重复（门禁三件套 / 长动作异步 / 内容面审计路由 / 标准驱动 / 与共享模块协作边界）收敛为**单一正文**，SKILL 只留钩子与 §锚；安全红线正文仍只在安全地板。
- R-4 两份收口标准（`verify-standards` / `integration-standards`）收敛为**编排层**（入口 / 步骤 / 停止 / 报告角色 / profile），判据正文一律指针化且指针可达。
- R-5 豁免语义单一化：计划表态只豁免**证据义务**（T1 / G3），T2 是**集成覆盖**、不继承计划 `not_needed`，T2 跳层须独立人工确认。
- R-6 admit 门禁以 `--dir <feature worktree>` 读未合并分支的计划与证据；T2 在每轮独立 `master-t2-<时间戳>` detached 树内执行；T2 证据入库前复跑门禁。
- R-7 已合并载体的删除判据按**内容可还原性**而非「干净与否」：判据①「无不可还原内容」（`same-path-equal` / `blob-reachable` 两档证据，**忽略件并入**且目录级条目二次展开）；三条通道（干净直删 / 白名单清理 / 甲档逐对象）可判定。
- R-8 白名单驱动的 `git clean -fd -- <路径>` / `git restore --` 明确**不属** `--force`；同时禁止 `git clean -x`、非 git 手段替代、手写通配白名单。
- R-9 生命周期 C 表的 `blocked` 行有终态推进规则（`audit` → `reclaimed`、`delete` → `deleted`），owner / 触发器 / 回写字段可判，归档后不改历史语义。
- R-10 入口 `deploy.sh` 增 `prune` 动词（应用制品 / 缓存清理通道），并为 `recycle` 增两条防护（含 Running pod 的 ns 拒收回、共享 runner 镜像不进候选）。
- R-11 目标机运行期证据落**一次性域**、交付经**收证回传**（`runs/` 闭集件回传入迭代），「证据不入工作树」有可验判据（目标机分支工作树 `git status --porcelain -uall` 为空）。
- R-12 e2e 演练的入口契约步不继承调用方证据面（`EV_ROOT` / `EV_LATEST` 清除），其余演练步保持本轮证据面。
- R-13 声明落点之外的游离物从「只读清单」升级为「动作 + 验收 + 下轮复核」，按 owner（入口 / 人 / 未归类）给动作，tidy 仍 [禁止] 自行删除。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-7 / R-8 | P0 | 直接解 admit→discard→tidy 活锁（F-38）：21 棵已合并工作树两轮无法回收，主因是判据把「可还原副本」与「未知内容」同等对待 |
| R-11 / R-12 | P0 | 预防病根：不修「证据落工作树」，同等残留会持续再生，通道修好也只是追着清 |
| R-1 / R-2 | P1 | 无候选面则通道无对象可作用（103 条目标机孤儿分支、归档会话、stash 从不在盘面上） |
| R-4 / R-5 / R-6 | P1 | 收口标准重复与豁免双语义是 F-30 / F-31 / F-42 / F-43 / F-44 的共同根因 |
| R-3 | P2 | 漂移治理（结构性），不直接阻断闭环 |
| R-9 | P1 | F-51：blocked 行永久悬空，导致「已结束」与「未结束」不可分辨 |
| R-10 | P1 | F-53 / F-36：制品清理无通道、误删共享镜像可静默破坏后续全部测试 |
| R-13 | P2 | F-54：只读清单每轮重复审计同一批无主物件，无收敛 |

## 判据摘要

- R-1：`worktree_inventory.py --json` 输出含 `target_branches`（每行 `tip_sha` 匹配 `^[0-9a-f]{40}$`）、`archived_sessions`、`stashes` 三字段；未观测时字段为 `null` 且 `*_source` 以 `unobserved:` 开头（[禁止] `[]` 冒充空集）。
- R-2：`test_governance_report_template.py` 断言三小节各出现 1 次、位置在「已合并载体残留」之后 /「生命周期对象清单」之前；`discard-standards.md` grep 命中六小节名。
- R-3：四份 SKILL 各自引用 `closeout-orchestration.md` 且八章结构完备（`check_skill_contracts.py` I6 / I9 均 0 命中）。
- R-4：`test_closeout_standards.py` 断言两份标准只含编排章、判据正文 0 命中、指针逐条可达（文件存在 + 锚命中）。
- R-5：`gate-rubric.md` 含「只豁免证据义务」「不继承」，`test_closeout_gate_rubric.py` 4 条断言全绿；`test_t2_standards.py` 断言豁免不继承。
- R-6：`test_t2_standards.py` 断言 `--dir feature worktree` / `master-t2-` 隔离树 / 复跑两条 checker 三口径。
- R-7：`safety-redlines.md` §三 含 `same-path-equal` / `blob-reachable` 两标签与三条通道；`check_no_action_verbs.py` rc=0（契约不出现危险动作字面）。
- R-8：§三 文本自检命中三条禁止句；`check_skill_contracts.py` rc=0。
- R-9：`check_lifecycle_object_list.py` rc=0；§4.3 表含两个推进与 owner / 触发器 / 回写三列。
- R-10：`bash -n deploy/deploy.sh` rc=0（目标机 stdin 校验）；usage 含 `prune`；`recycle` 含 Running-pod 拒收与 `*/runner-*` 保留集。
- R-11：`norms/AGENTS-test.md` §3.2 含落点与「证据不入工作树」判据；`verify-standards` §7.1 与 `integration-standards` §8.2 四条口径（闭集 / 副本唯一性 / 验收 / 失败处置）逐项同强度。
- R-12：`deploy.sh` 契约步为 `env -u EV_ROOT -u EV_LATEST` 形态；`entry-contract.test.sh` 含 `(15-a)` 机制自证与 `(15-b)` 源码形态守卫。
- R-13：`governance-standards.md` 含 owner 三分动作表；报告模板含「物主清理 · 验收」节（`test_report_contract.py` / 模板断言 rc=0）。

## 下游承接项

- **`and-feature-admit`**：合并后回收按取消判据三通道执行（通道 3 记异常交 discard 甲档）；T2 走隔离树、证据入库前复跑门禁、收证回传四条与 qualify 同强度。
- **`and-feature-discard`**：乙档序列改为取证 → 白名单清理 → 移除 → 分支删除；「有未跟踪件一律不应删」旧口径废止；六小节候选来源。
- **`and-env-tidy`**：三类新对象审计义务；`inventory_source` 实态口径（复用优先 / 缺失自跑）；落点外游离物物主清理。
- **`and-worktree-audit`**：消费新盘点字段（`target_branches` / `archived_sessions` / `stashes`）。
- **`deploy/deploy.sh`**：`prune` 动词与 `recycle` 两条防护；e2e 契约步证据面隔离。
- **台账**：F-38（活锁根因）、F-51（blocked 行终态）、F-53（prune 通道）、F-36（共享镜像误删）、F-50（runs 回传）、F-54（落点外游离物）、F-46（EV_ROOT 泄漏）、F-30 / F-31 / F-42 / F-43 / F-44（收口标准与豁免）——由 master 侧按实际落地状态更新（本迭代不直接改台账）。

**最后更新**：2026-11-16
**版本**：0.1
