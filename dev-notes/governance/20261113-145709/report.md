# 集成收口报告 20261113-145709

- 时间：2026-11-13 14:57:09
- 应用：andops（projectID 未解析：DSH 宿主无 OpenCode 面，见「异常」）
- 执行入口：M
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md 2.9

## 要点（先看这里）

- 本轮合并 1 个分支（define-andops-2x），未合并 1 个（fix-contract-test-ns-leak，证据指纹过期）。
- 归档 1 个 change（define-andops-2x）；T1 结构提交与报告骨架提交成功并推送。
- master 集成验证三层全绿（unit 416 + 112、systest 28、e2e pass，指纹 `7d444c50`）；T2 证据与执行留档已入库并推送。
- 需要你处理 / 异常：内容面审计 norm / design 均不通过（合计 9 项确证 + 4 项待确认，非收口阻断，已登记 F-40 / F-41 / F-42）；目标机工作树未回收（交 discard 兜底，F-38）；声明面分裂按授权删除（F-39）；G1 门禁 `N/A（dsh 不支持 会话映射）`。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/define-andops-2x | 2026.11.13-define-andops-2x | define-andops-2x | unit=needed；systest / e2e=not_needed（理由非空） | R=ok / D=ok / T=ok / 互引=ok | 过（`allowed=true`；assessor `allow`） | 已合并(--no-ff, `3f06664b`，形态 ok) | 成功（分支推送后合并，远端分支已删） |

- 门禁判据：迭代解析 + 计划表态 + 三件套齐备与互引 + 迭代 ↔ change 双向一致 + G3 测试完整性，由 `worktree_merge_check.py` 确定性输出（`allowed=true`）并在临时 detached worktree（`57cf8b33`）上用 `and-feature-assess` 复核（`findings=[]`、`recommended_disposition=allow`）。
- 证据：`unit/andops` 416/416 pass、`unit/cli` 112/114 pass + 2 skipped、`checks/shell-syntax` rc=0，同指纹 `1689b96f`；`evidence_source` 记 `unit/andops`、`unit/cli` 均落迭代内 `test-reports`。
- 合并前 `before=fae222f3`、`feature=57cf8b33`；`worktree_merge_form.py` precheck=`pending`、postmerge=`ok`（`merge_sha=3f06664b`，两父正确）。
- 证据卫生观察（非阻断）：`unit/cli` 2 例跳过为平台条件（卷不可达场景），`summary.json` 未携带 `invalid_skips` 桶——该缺口已在 `skills/_shared/templates/test-report.md:94` 记为入口收集方既定形态，由 AI 门禁层语义复核兜底，本轮判 pass。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-define-andops-2x | 全覆盖：R-1..R-6 → D1..D8 → unit + static 通过标准 | 对齐 | 每条 R 有技术决策与可验收证据；needed 层（unit + static）兑现，豁免层（systest / e2e）理由非空且与执行面一致 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| define-andops-2x | 过（unit needed；systest / e2e 豁免） | 已归档（`openspec archive` → `openspec/changes/archive/2026-11-13-define-andops-2x/`） | 不应用（`skip_specs: true`，零 delta） | 是（T1 结构提交） |

- 归档资格在合并后复判：关联分支已在本轮并入 master，change 任务 45/45 完成，`openspec validate` 通过。
- 归档后置修正（本次运行产物）：`docs/architecture/README.md` 与 `docs/architecture/system-model.md` 的决策源链接由活动 change 路径改指 archive 路径，`check_docs.py` 恢复 rc=0。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: define-andops-2x master 收口（2.x 体系重构：5 线 / 8 缝 / 6 权限、契约族、docs 2.x；归档 + 台账）` | 成功 | T1 结构提交：归档产物 + 文档链接后置修正 + 台账（F-25 关闭 / F-38、F-39 登记） |
| M | `docs(admit): 集成收口报告骨架 20261113-145709` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口范围仅本次运行产物；master 预存未推送提交 `fae222f3 fixed bug`（`.dsh/.andops-manifest.json`）非本轮产物，随 T1 发布一并推送。
- 发布判据：`origin/master..master` 领先（预存 1 + 本轮 3）→ `git push origin master`，与提交解耦。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 入口就绪 `check --json` = `{"overall":"pass"}`；`build` 零清单幂等成功（零镜像）；`up` 幂等确保 ns `andops-master` |
| unit | 已执行 | `unit/andops` 416/416 pass；`unit/cli` 112/114 + 2 skipped（`runner rc=0`）；指纹 `7d444c50` |
| integration（系统内） | 已执行 | `systest/andops` 28/28 pass（`runner rc=0`）；指纹 `7d444c50` |
| e2e | 已执行 | pass（build → up → check → smoke → recycle ×2 → entry-contract）；指纹 `7d444c50` |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑；失败不阻断收口，仅出报告驱动新迭代。
- 证据：落 `dev-notes/governance/20261113-145709/evidence/`（`unit/andops`、`unit/cli`、`systest/andops`、`e2e`、`runs/`），执行留档见 `evidence-execution.md`；目标机原始件保留于 101 的 `~/.andops/worktrees/andops/master/dev-notes/governance/20261113-1536xx..153959/evidence/`。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/fix-contract-test-ns-leak | 2026.11.13-fix-contract-test-ns-leak | fix-contract-test-ns-leak | unit / systest / e2e 全 needed | 证据缺失（计划承诺未兑现：unit / systest / e2e 均未找到指纹 `ef6579b` 的证据）；`checks/shell-syntax` 证据指纹与当前代码不一致（视同未执行）；门禁 `allowed=false` |

```json
{
  "expected_fingerprint": "ef6579bb3b7ffe0e24f623eab05aacf850c4b8b9cae86b2910487b8af3dcd94d",
  "needed_layers": {
    "unit": ["andops", "cli"],
    "systest": ["andops"],
    "e2e": null
  },
  "machine_pointer": "101",
  "master_ahead_commits": 30
}
```

- 该分支另记：change `fix-contract-test-ns-leak` 任务 9/10（in-progress，未完成项属 apply 未收口）——门禁未带 `--change` 时不参与判定，仅作交接事实。
- 交接：回 `and-feature-qualify` 按上述指纹与义务面重验并刷新证据后重新准出。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.13-define-andops-2x | mixed | and-norm-audit / and-design-audit | norm：**不通过**——确定性 `check_norms.py` errors 0 / warnings 0，语义确证 5 项 + 待人工确认 3 项（Q3 与 F-37 同项）；design：**适用 · 不通过**——4 项不合规 + 1 项待人工确认归属 + 1 项准入材料口径；code 面由 pytest / tsc 覆盖（确定性绿） | `dev-notes/governance/20261113-145709/content-face/norm-audit.md`、`design-audit.md` |

- 准入时刻按页脚 `**内容面**：mixed` 路由调用两个审计 skill：确定性检查器当场复跑为绿（`check_norms.py` 0/0；`check_docs.py` 0），语义判定以准入时刻复核为准。
- 更正：迭代侧 `test-reports/design-audit.md` 以「docs 为参照系」判 N/A，本轮准入复核为「适用 · 不通过」（项目类型 = 程序项目 · 多项目仓库，docs 落在细化链三个落点）；该 N/A 结论不再作为生效证据，材料口径问题登记 F-42。
- 处置：内容面不合规不阻断收口（判据见 `references/integration-standards.md` §七），已按「发现必带去向」登记 F-40（规范面）/ F-41（design 面）/ F-42（准出材料口径）。

## 实施发现与去向（台账）

| 编号 | 去向 | 说明 |
|------|------|------|
| F-25 | 已关闭 | 迁移残留清零：未跟踪 `.opencode/` 经用户授权删除；`101/115.env` 与 `deploy/project.yaml` 注释已随 define-andops-2x 改指 `.dsh`；`exec-env.local.env` 在位 |
| F-38 | 已登记（P0 · 待修 · `converge-unclean-target-worktree-reclaim`） | 本轮目标机工作树带未跟踪证据，`worktree remove` 退出 128 且无合法清理通道（F-24 复发） |
| F-39 | 已登记（P1 · 待修 · `harden-declaration-face-uniqueness`） | 声明面分裂复发（F-18 复发）：`.opencode/andops.yaml` 于 2026-11-13 12:56 再次出现，`declaration_root.py` 退出 2 |
| F-40 | 已登记（P2 · 待修 · `converge-2x-norm-audit-findings`） | 内容面 norm：business 层未入路由表、`AGENTS-skill.md` 死引用、章号断裂、skill 计数 14≠16 |
| F-41 | 已登记（P2 · 待修 · `converge-2x-docs-audit-findings`） | 内容面 design：环境敏感样例、technical 平铺、架构缺「数据」类与枚举归属、文档地图与实况不一致 |
| F-42 | 已登记（P2 · 待修 · `converge-content-face-design-routing`） | 准出侧 design 内容面误判 N/A 并误用 F-14 先例，准入侧已复核更正 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 声明面分裂（执行入口解析） | `.opencode/andops.yaml` 与 `.dsh/andops.yaml` 并存，`declaration_root.py .` 退出 2（fail-closed）。经用户选择删除未跟踪 `.opencode/` 后解析唯一为 `.dsh`；根因复发登记 F-39 |
| G1 入口门禁 | `worktree_gate.py` 因 DSH 宿主无会话映射拒判（`current_session_directory=""`）；按 `N/A（dsh 不支持 会话映射）` 降级，人工核对：当前目录 = master worktree、`git branch` = master；根因归 F-22 |
| 合并后回收 | 目标机工作树 `~/.andops/worktrees/andops/feature/define-andops-2x` 含未跟踪证据，`git worktree remove` 退出 128；按红线 [禁止] `--force` / 非 git 文件清理，保留并交 `and-feature-discard` 乙档兜底；登记 F-38。ns `andops-feature-define-andops-2x` 经入口 `recycle` 已回收；本地工作树与本地分支已删除；远端分支已删（尖端 `57cf8b33`） |
| 归档后置修正 | `openspec archive` 后 docs 两处决策源链接不可达，改指 archive 路径后 `check_docs.py` rc=0 |
| 内容面审计 | norm / design 均不通过（9 项确证 + 4 项待确认）；按标准不阻断收口，已登记 F-40 / F-41 / F-42 并给出修改方向 |
| 集成验证证据根 | 入口对 `--branch master` 按每次调用新建时间戳目录（submit / collect 各自一个），submit 侧 `.handle` 留在原目录；本轮已把四层证据回传归位到本档案袋，偏差归 F-27 |

## 图例

- 短把手：M = `D:\code\andops`（master worktree；完整路径只在本图例出现一次）。
