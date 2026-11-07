# Tasks

## 1. 采集引擎扩展（脚本层）

- [x] 1.1 载体感知活跃字段：`worktree_inventory.py` 新增 `last_activity` 三挂点（现场型 per-site = max(目录内会话 `time_updated` 最大值, committerdate) 既有口径 / 分支型 per-branch = committerdate / master 登记型 per-change = `openspec/changes/<name>/` master 最后提交时间，未提交记 `registered-uncommitted`）与 `stale_days`——验证：单元测试三挂点各备 fixture，`None` 按存疑处理，既有键与 tidy 消费零回归
- [x] 1.2 B 形态分支侧 tasks 读取：`git show <branch>:openspec/changes/<name>/tasks.md` 可选键，分支无现场时挂 change 行——验证：单元测试覆盖有副本 / 分支缺文件 / 读取失败三态，失败按存疑不臆断为「无任务」
- [x] 1.3 `references/inventory-contract.md` 契约同步：新键语义、载体挂点、版本记录——验证：契约与实现字段一一对应，tidy classify-contract 动作语义零改动

## 2. 判定标准换代（audit-standards.md 0.3 → 0.4）

- [x] 2.1 §三判据换代：在途 = 未完成 × 活跃（载体三源取活跃 + 14 天政策线 + 未提交登记视为新生）；看板行 = change（进度 done/total | 载体形态 | 会话亲缘 | 活跃 | 值得？ | 可以？ | 建议下一步）；生命周期三行降为分组；载体三分入榜；C 档迁移处置侧——验证：每条判据可追溯到 design Decision 1-4 且全部机械可判（证据指针字段齐备）
- [x] 2.2 值得/可以双轴 2×2 判据：值得 = 目标成立且未被取代（陷阱 2 机制）；可以 = 无冲突 + 阻塞解除 + 非滞后镜像（A 档判据 3/4 + L2.5 结论）；四象限处置语义成文——验证：各象限处置去向明确且与 tidy / discard 动作分离不破
- [x] 2.3 §七报告三块结构 + §五活跃信号合成口径（含载体取源映射）定稿；§八提交义务与 E1-E4 判据原样保留——验证：报告可由 JSON + L3 推理直接组装，「零在途」可空头条成文

## 3. skill 编排层（SKILL.md）

- [x] 3.1 四层流水线插入 L2.5 证据预消化步：mismatch 四分类（冲突标记 / 过期副本 / 死路径残影 / 真未知），仅真未知上送——验证：`check_skill_contracts.py` 通过，编排层只持指针不写死判据（norms 边界）
- [x] 3.2 报告口径指针同步 + 版本记录（0.3 → 0.4 判据换代注记）——验证：SKILL.md 与 audit-standards 引用一致，无规范正文复述

## 4. 装配与守卫

- [x] 4.1 `local_copy_sync.py` 镜像 `skills/` 至 `.opencode/skills/`——验证：`check_skill_copy_sync.py` 通过（副本一致，会话运行期可加载）
- [x] 4.2 收口套件校验：`check_norms.py` + `check_skill_contracts.py`——验证：两检查器零 error

## 5. 端到端验证

- [x] 5.1 测试计划 `dev-notes/test-plans/recast-worktree-audit-into-inflight-discovery/README.md`（unit / systest / e2e 分层表态，对齐 norms/AGENTS-test.md）——验证：文件存在且覆盖全部交付面（引擎新键 / 标准换代 / 编排插入 / 报告结构）
- [x] 5.2 真实现场只读试运行：载体三分各自现形——[A] 用既有 feature worktree 与本 change 自身（master 直接实施：登记与实施同在 master 站点，顺带核对站点行的在途表达）；[B] 无自然实例以单元 fixture 兜底；[C] 快瞬态——登记未提交的 change 数日内即被提交或归档（`pin-host-baseline-and-gate-provision` 即实例：本任务起草时它尚未提交、实施前已归档），天然标本不可依赖，机械覆盖归 1.1 单元 fixture，e2e 层当轮恰有天然 C 标本则顺带核对、没有则不阻塞——验证：看板读数与人工对账一致，每行字段有证据指针，「零在途」头条语义核对通过
- [x] 5.3 L2.5 收敛验证：以正式轮 quiet-knight 61 处不等 / add-host-clean-skill 卡死合并为 fixture（两 worktree 若已先被 tidy 收走，则以已提交的正式轮报告 `dev-notes/analysis/20261106-worktree-audit-full-run.md` 录证回放）——验证：预消化后待人工确认区仅剩真未知或空，残影 / 过期副本类均附定谳证据

## Workflow follow-up

- 准出（master 直接实施，2026-11-07 用户裁决）：守卫套件全绿 + 分层测试证据入 `dev-notes/test-reports/recast-worktree-audit-into-inflight-discovery/`，显式路径提交并推送 master。
- `openspec archive` 归档本 change（对齐 pin-host 先例的 chore(archive) 收口）。
