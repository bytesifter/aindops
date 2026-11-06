# Tasks

## 1. 契约与标准基座

- [x] 1.1 研读 `./norms/AGENTS-skill.md` 与 `_shared` 契约（inventory-contract / classify-contract / safety-redlines / base-definition），起草 `skills/and-worktree-audit/references/audit-standards.md` 骨架：价值四档 A-D 判据、非价值 E1-E4 清单判据、主要内容三层合成口径——验证：每条判据可追溯到 proposal「Why」的陷阱或本次校准集证据（文件 + 现场名）
- [x] 1.2 扩展 `skills/_shared/worktree_inventory.py` 采集字段：领先提交主题（`git log master..<branch> --oneline`）、ahead/behind 计数（vs master 与 vs origin）、逐 worktree `openspec list --json` 的 change 任务完成度——验证：`skills/_shared/tests/` 新增单元用例全绿且既有用例零回归（扩展字段为可选键，tidy 既有消费不变）

## 2. master 核销与滞后镜像判定（脚本层）

- [x] 2.1 新增 master 归档核销模块：对 worktree 内 change 在 master `openspec/changes/archive/` 按目录名匹配同名归档并统计归档 tasks 勾选数，双判据失配即入待人工确认——验证：单元测试以真实滞后副本为 fixture（upgrade-buildkit 0/23 对归档 23/23、add-owner-gate 12/13 对归档 13/13）加一个存疑案例，三态全绿
- [x] 2.2 新增滞后镜像判定：worktree 未提交内容与 master blob 逐文件对照，相等记 E4 候选——验证：单元测试覆盖相等 / 不等 / 存疑三态，存疑一律不静默作废

## 3. skill 编排层

- [x] 3.1 编写 `skills/and-worktree-audit/SKILL.md`：frontmatter（name / version / description 含做什么·输入·输出·反触发）+ 正文必备章（执行入口=master worktree、入参、安全红线（只读不自动修）、义务、停止纪律、标准驱动指针、反触发、与共享模块协作边界）——验证：`skills/_shared/tests/check_skill_contracts.py` 通过，正文不超过 500 行
- [x] 3.2 定稿 `references/audit-standards.md`：报告口径（一行结论 + 价值榜「会话标题 | 主要内容 | 档位 | 下一步 | 证据指针」+ E 对账清单 + 待人工确认区）+ 档位处置分类纪律（不引入严重度分级）——验证：报告可由 L0-L2 脚本 JSON 输出加 L3 推理直接生成，无需额外取数
- [x] 3.3 本地镜像自举：运行 `skills/_shared/local_copy_sync.py` 将本 worktree `skills/` 镜像到 `.opencode/skills/` 副本——验证：`skills/_shared/tests/check_skill_copy_sync.py` 通过（副本一致，会话运行期可加载）

## 4. 端到端验证

- [x] 4.1 产出本 change 测试计划 `dev-notes/test-plans/add-worktree-audit-skill/README.md`（unit / systest / e2e 分层表态与范围，对齐 `./norms/AGENTS-test.md` 测试计划要求）——验证：文件存在且覆盖全部交付面（采集扩展 / 核销模块 / SKILL.md / 报告口径）
- [x] 4.2 用当前项目真实现场做一次只读试运行——验证：试运行报告的档位判定与本次手工盘点结论一致（约 1.5 个有价值现场）或差异逐条可解释；四个陷阱现场（add-runner-go-image / rebind-115-draft / upgrade-buildkit / add-owner-gate）全部按预期分档
- [x] 4.3 opencode API 不可达回退演练——验证：走 inventory-contract 的 CLI 回退路径，`session_source` / `project_id_source` 记因正确，报告仍产出且缺数对象显式标注
- [x] 4.4 核对 audit 家族报告提交惯例（读 and-implementation-audit 落点与提交纪律），对 design「报告是否承担 git 提交义务」定稿并回写 audit-standards.md——验证：决策落文且与 audit 家族惯例一致
- [x] 4.5 收口套件校验：`check_norms.py` 与 `check_skill_contracts.py` 全绿——验证：两检查器零 error

## Workflow follow-up

- 走 and-feature-qualify 完成准出：分层测试（unit / systest / e2e）证据入库、推送 feature 分支。
- 走 and-feature-admit 完成 feature→master 合并、变更归档与 master 集成验证。
