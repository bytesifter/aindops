# Tasks

## 1. Spike 与通道定型（结论已产出，后续任务按其执行）

- [x] 1.1 在本地 `dsh-712307ae-1487` 执行 `git merge --ff-only master` 并记录结果：fast-forward 成功（`f0a24373..f2c85873`），但 18 件未跟踪件原样保留、工作区仍脏 → 对齐不产生可删态；随后 `git reset --hard f0a24373` 回退并复核 `head=f0a24373` / `branch=feature/machine-pinning-guard` / `dirty=18` 与 spike 前一致。验证：design §D3 spike 1 的三值复核记录。
- [x] 1.2 仓外临时库复现「同路径、内容逐字节相同的未跟踪件 + `git merge --ff-only`」：记录 `error: ... would be overwritten by merge` 与退出码 1、工作区无变化。验证：design §D3 spike 2。
- [x] 1.3 仓外临时库复现忽略文件行为：只含忽略件时 `git worktree remove` 退出 0 且忽略件被连带删除；未跟踪 + 忽略时退出 128（`contains modified or untracked files`）。验证：design §D3 spike 3。
- [ ] 1.4 把「通道 1 退到通道 2」的 fallback 与忽略文件覆盖写成评审可核对的结论，并在 change 评审时确认通道口径与非目标边界。验证：评审无异议记录（design §D3 / §D1 文本为准）。

## 2. 判据正文改写（`skills/_shared/references/safety-redlines.md` §三）

- [x] 2.1 判据①改写为「无**不可还原**内容」，同步改写判据③为「每条被删内容都有 ref 可达落点（`HEAD` 受跟踪，或满足 ① 的证据）」，消除两者自相矛盾。验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0，且 §三 文本含 `same-path-equal` / `blob-reachable` 两个证据标签。
- [x] 2.2 在 §三 补「白名单驱动的 `git clean -fd -- <路径>` / `git restore` 不属 `--force`」的边界条款，并写死三条禁止：`[禁止]` `git clean -x`、`[禁止]` 非 git 手段（`rm` / `Remove-Item`）、`[禁止]` 手写通配白名单。验证：`check_skill_contracts.py` rc=0，且文本自检命中三条禁止句。
- [x] 2.3 把 §三 的三条通道写成可判定序列（通道 1 已干净直删 / 通道 2 白名单清理 / 通道 3 甲档），保留「删除终态四项核查」不变。验证：`check_skill_contracts.py` rc=0；逐通道与 design §D3 对照无缺口。

## 3. 回收契约对齐（`skills/_shared/references/reclaim-contract.md` §二 / §三）

- [x] 3.1 §二 判据表「本地工作树 / 目标机工作树」行改为「无不可还原内容（两档证据 + 忽略文件）+ 删除终态四项核查」，并指向 §三 通道。验证：`check_skill_contracts.py` rc=0。
- [x] 3.2 §三 四态账补 `path`（`clean` / `whitelist` / `authorized`）与 `proof`（`same-path-equal` / `blob-reachable`）字段，并说明「对齐可回收」是路径标签、四态闭集不变。验证：`check_skill_contracts.py` rc=0；四态表仍为 4 行。
- [x] 3.3 引用方向自检：§二 / §三 不回指消费方；消费方句子以「[必须] 按 §三 通道执行」承载义务，本地不重写判据。验证：`python skills/_shared/tests/check_norms.py` 与本 change 无关但需 rc=0（确认未误改 norms），并人工 diff 复核无第二份判据正文。

## 4. admit / discard 改为指针

- [x] 4.1 `skills/and-feature-admit/SKILL.md` 的合并后回收义务句改为「[必须] 按 `safety-redlines.md` §三 通道 1/2 执行；含不可还原件记异常交 discard 甲档」，删除本地判据复述。验证：`check_skill_contracts.py` rc=0；`grep` 该文件不再出现「三条判据」类正文。
- [x] 4.2 `skills/and-feature-discard/references/discard-standards.md` §五 乙档删除序列改为通道 2 的步骤序列（逐件取证 → 白名单落报告 → `git clean` → `worktree remove` → `branch -d`），并去掉「未跟踪件一律不应删」的旧口径。验证：`check_skill_contracts.py` rc=0；文本含「白名单」与 `proof`。
- [x] 4.3 `skills/and-feature-discard/SKILL.md` 的义务 / 候选口径同步（乙档不再因未跟踪件一律判「不应删」）。验证：`check_skill_contracts.py` rc=0。
- [x] 4.4 三处指针化复核：逐条对照，确认无判据正文复制、无与 §三 强度不一的重复规则。验证：人工 diff 复核记录 + `check_skill_contracts.py` rc=0。

## 5. 目标机通道（ssh 直驱 git 载体动作）

- [x] 5.1 定义目标机取证步骤（只读）：`git -C <wt> status --porcelain --ignored` + 逐件 `git hash-object`，产出 `path | blob | proof` 清单。验证：在任一目标机残留上执行，清单行数 = 该现场未跟踪 + 忽略件总数。
- [ ] 5.2 定义并落地通道 2 的目标机执行序列（白名单 `git clean -fd --` → `git worktree remove` → bare 仓 `git branch -d`），并写明失败纪律：git 拒绝即该对象停、记原因、继续其他对象。验证：对单个已合并残留执行后，`git worktree list` 项数减一且「删除终态四项核查」三态判定为已收敛。
- [ ] 5.3 目标机批量演练：对报告中「通道 2 可回收」的对象逐条执行，每条记四态 + `path` + `proof`。验证：演练后 `git worktree list` = `master` 工作树 + 通道 3 授权保留集（逐条有授权记录，无其他工作树），逐条四态无 `失败`。

## 6. F-53 入口 `prune`（条件性：入口未暴露则记原因跳过，不阻断）

- [ ] 6.1（**部分完成**：`prune` 动词已落 usage / 分发 / 幂等实现；`bash -n` 经目标机 stdin 校验通过（不落目标机文件）。待验：`deploy.sh --help` 与 `deploy/tests/` 用例须在目标机 base clone 的 worktree 内运行，依赖本分支推送后由 qualify/admit 轮执行——执行机无 POSIX bash（`bash` 为 WSL 桩，就绪三态③）） — `deploy/deploy.sh` 补 `prune` 动词（usage + 分发 + 幂等实现，输入为机器侧 registry 占用画像），未实现时在报告记原因。验证：`bash deploy/deploy.sh --help` 含 `prune`；`deploy/tests/` 用例 rc=0。
- [ ] 6.2 治理侧（tidy / discard）的 prune 调用点从「入口未暴露 → 记原因」改为真实调用，并保留「人工确认后清理」前提。验证：`check_skill_contracts.py` rc=0；一次 prune 干跑输出四态。

## 7. F-36 `recycle` 共享镜像判据

- [ ] 7.1（**部分完成**：两条保护已落（含 Running pod 的 ns 拒收回 / `*/runner-*` 保留集不进候选）；`bash -n` 经目标机 stdin 校验通过。待验：`deploy/tests/` 两条新用例同上受限） — `deploy/deploy.sh` 的 recycle 判据增两项：含 Running pod 的 ns 拒收回；集群共享 runner 镜像不进入候选（保留集）。验证：`deploy/tests/` 新增两用例（Running ns 不回收 / runner tag 不在候选）rc=0。
- [x] 7.2 `reclaim-contract.md` §二 的「ns + 镜像 tag」判据行补指针（不复制四步正文）。验证：`check_skill_contracts.py` rc=0。

## 8. F-51 C 表 `blocked` 行终态

- [x] 8.1 `skills/_shared/references/lifecycle-object-contract.md` 定义 `blocked → reclaimed/deleted` 的 owner 与触发器（`audit` 发现对象已消失 → `reclaimed`；经授权 `delete` 完成 → `deleted`），并写明「同行 `state` 可推进、归档后不回改历史语义」。验证：`python skills/_shared/tests/check_lifecycle_object_list.py` rc=0。
- [x] 8.2 tidy 的 `audit` 与 discard 的 `delete` 结果回写该行 `state` 的指针补齐。验证：`check_skill_contracts.py` rc=0。

## 9. 集成验收

- [x] 9.1 全量守卫：`check_skill_contracts.py`、`check_lifecycle_object_list.py`、`check_no_action_verbs.py` 均 rc=0；`pytest skills/_shared/tests -q` 全绿。
- [ ] 9.2 活锁断开演练：从最近一份治理报告的「已合并载体残留」取对象，按通道 1/2/3 分流执行一轮。验证：① 本地 `git worktree list` 只剩当前会话工作树（+ master）；② 目标机 `git worktree list` 只剩 master + 通道 3 授权保留集；③ 报告逐条含 `path` / `proof` / 四态。
- [x] 9.3 文档投影：`docs/architecture/contracts/reclaim.md`、`docs/user-guide/operator.md` 的回收段按三通道同步（指针式）。验证：`python skills/_shared/tests/check_docs.py` rc=0。
- [ ] 9.4 台账：F-38 关闭（依据 = 本 change + 9.2 演练报告）；F-51 / F-53 / F-36 按实际落地状态更新。验证：`python skills/_shared/tests/check_issue_ledger.py` rc=0。

## Workflow follow-up

- 归档本 change 需在 9.2 演练通过后，由 `and-feature-admit` 在 master 侧执行（`openspec archive closeout-reclaim-channel`）。
- F-53 / F-36 若因条件未满足被跳过，须在台账写明「条件未满足」并留可判定复议触发点。
