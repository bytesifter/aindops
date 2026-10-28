# Tasks

## 1. §六 worktree 分治：静态门禁扩写为三段式迁移动作

- [x] 1.1 将「生成与实施（feature worktree）」小节扩写为三段式动作：判定（会话所在 worktree vs change 专属 worktree）→ 已在则原地继续 / 存在不在则迁入（[禁止]新建）/ 不存在时 propose 允许新建+迁入+建分支、apply/update [禁止]新建并以中性理由拒绝（「该 change 无存活 worktree，先确认产物落点，再由 propose 重建环境」）；验证：新增文本覆盖三个分支且与 design.md 决策 2/3/4 一致
- [x] 1.2 写入幂等键与绑定判定：change 名 ↔ worktree 名 ↔ `feature/<change>` 分支名；`worktree_create` 的 name 传 change 名；专属判定以目录名为主、分支名为辅（兜底 detached HEAD 瞬间分支尚不存在的情况）；验证：判定规则含新建后未建分支瞬间的兜底说明
- [x] 1.3 写入分支兜底与产物落盘：迁入后 [必须] 确认脱离 detached HEAD（`git branch --show-current` 非空，否则 `git switch -c feature/<change>`）；propose 产物 [推荐] 落地即提交；验证：两条均带模态标记
- [x] 1.4 写入降级行为：非 OpenCode 宿主或工具不可用时，迁移动作无法完成 [必须] 明示并改人工确认落点，[禁止] 静默跳过检查继续执行；验证：降级条目含 [必须]/[禁止] 标记

## 2. §三钩子表接线

- [x] 2.1 openspec-propose 阶段表新增「开始前 | worktree 迁移检查（三段式，见 §六）| `./norms/AGENTS-openspec.md` §六」行；验证：行格式（触发时机/检查/依据三列）与表内既有行一致
- [x] 2.2 openspec-apply-change 阶段表新增「开始实施前」迁移检查行；验证：同上且依据列指向 §六
- [x] 2.3 新增 openspec-update-change 阶段钩子节（含同一迁移检查行）；验证：节标题与表结构同其他阶段节一致
- [x] 2.4 确认 openspec-archive-change 阶段未被改动（归档前 [必须] 在 master 原样保留）；验证：git diff 中归档节无变更行

## 3. 元数据与合规校验

- [x] 3.1 更新文末元数据：最后更新改 2026-10-28、版本 2.14 → 2.15；验证：元数据无重复行、格式符合 `../AGENTS.md` §六.2
- [x] 3.2 运行规范一致性检查器 `skills/_shared/tests/check_norms.py`（绝对路径调用）；验证：脚本退出码 0
- [x] 3.3 复查新增文本表述合规：模态仅用 [必须]/[禁止]/[推荐] 方括号标记、加粗不充当模态、无 SHALL/MUST、引用为相对路径 + §锚；验证：逐条对照 `../AGENTS.md` §六.3/§六.4 无违例

## Workflow follow-up

- 分支合入 master 之后，在 master 上归档本 change（归档动作遵守 §六归档时机）。
- 本 change 的 apply 自身按新钩子自指执行（在专属 worktree 内实施并验证）。
