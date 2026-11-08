# 集成收口报告 20261108-224402

- 时间：2026-11-08 22:44:02
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0（andops）
- 执行入口：D:\code\andops（master worktree，会话 ses_e446f0b28ffeqaabWP5L0dPvzl）
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.7

## 要点（先看这里）

- 本轮合并：1 个分支（rebind-andops-machine-101-temp）；未合并：0 个
- 归档：1 个 change（rebind-andops-machine-101-temp → archive/2026-11-08-rebind-andops-machine-101-temp，skip_specs）；收口提交 / 发布：T1 已提交、T2 待集成验证后
- **T2 追加**：master 集成验证三层全 pass（指纹 14c76f51，证据已回传入库）；T2 证据提交与推送见「master 收口提交与发布」表追加行；最终收口状态：T1+T2 共 3 个提交，均已推送 origin/master
- 需要你处理 / 异常：无阻断。目标机分支工作树删除被拒（含未跟踪证据，[禁止] --force，保留交 and-env-tidy）；本地工作树空壳目录被进程占用未删成（OpenCode 记录待回收）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/rebind-andops-machine-101-temp | 2026.11.08-rebind-andops-machine-101-temp | rebind-andops-machine-101-temp | needed：unit / systest / e2e | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（G3 三层证据 pass，指纹 bc643f8；task_completeness 8/8） | 已合并(--no-ff，6070a33) | 成功（T1） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出）+ G3 测试完整性，由 `worktree_merge_check.py` 确定性输出（allowed=true，reasons=[]，per_layer unit/systest/e2e 全 pass）+ AI 层语义判定；无计划即阻断。
- 证据寻址：按 `summary.json` 的 `code_fingerprint`（bc643f8cfa14fadffe7b1565e0a01faf12baead3fde422067651bd6bbe0a63bf）在迭代内 `test-reports/latest/**` 定位，`evidence_source` 采信迭代目录（unit/andops、unit/cli、systest/andops、e2e 四份与声明面 `test_units` 义务 4 份逐一对账，carrier=shared-runner 与声明一致）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.08-rebind-andops-machine-101-temp | 全覆盖 | 对齐 | R-1（指针翻转 + 声明面自洽）→ unit+systest+e2e（声明面消费路径全链实证，三层证据 pass）；R-2（临时说明四要素成文）→ 不产测试义务，归一致性核对步留痕（consistency-report.md 已入库，CRITICAL 0）；R-3（硬编码检索 + 套件全绿）→ unit+systest+e2e（套件全绿即验收判据本体）。needed 层逐 R 项有通过标准（test-plan §通过标准），D1-D4 决策与 R 项互引成立，无缺口 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| rebind-andops-machine-101-temp | 过(needed：unit/systest/e2e) | 已归档（archive/2026-11-08-rebind-andops-machine-101-temp，openspec 原生 validate 过） | 不适用（change 声明 skip_specs: true，specsUpdated=false） | 是（T1 结构提交） |

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: rebind-andops-machine-101-temp（临时改绑回 101）master 收口` | 见下方状态 | T1 结构提交：归档产物随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261108-224402` | 见下方状态 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- T1 提交与推送：已提交（2 个结构提交）；已推送 origin/master（收口时 HEAD 领先，发布成立）。
- T2 追加：证据提交（master 集成验证三层证据 + 执行留档回传 + 本报告填实）见下追加行；已推送 origin/master。
- 收口判定：提交仅限**本次运行产物**（归档产物 + 报告骨架 + 验证证据）；HEAD 领先 `origin/master` → 发布；两者解耦。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 入口 up：ns `andops-master` 幂等确保（零工作负载）；e2e 内含全动词演练（build → up → check → smoke → recycle ×2 → entry-contract）七步全过；G0 `check --json` overall=pass；入口未暴露 warm → 预热记「不适用」 |
| unit | 已执行 | andops：314 passed / 0 failed；cli：100 cases（98 passed / 2 skipped / 0 failed）；carrier=shared-runner 与声明一致 |
| integration（系统内） | 已执行 | systest/andops：28 passed / 0 failed |
| e2e | 已执行 | 全动词演练七步 pass（RC=0），含 recycle ×2 幂等重入 |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑（delivery 档）；失败不阻断收口。T2 验证后填空。
- **证据（T2 填实）**：四份 summary 同代码指纹 `14c76f51…`（master a87f952 部署树），时间线 22:48:24 → 22:55:08 递进；证据落 `dev-notes/test-reports/master/latest/<层>/<被测单位>/`（summary.json + report.md），执行留档 `runs/20261108-224747-14c76f5/`、`runs/20261108-224958-14c76f5/`、`runs/20261108-225507-14c76f5/` 原始件已回传入库（T2 证据提交）。
- **追加说明（T2）**：unit / systest / e2e 执行时入口提示「缺迭代目录：未找到 dev-notes/feature/<YYYY.MM.DD>-master/」——master 非迭代执行单元，证据按声明回落根路径 `dev-notes/test-reports/master/`（集成标准 §九 布局），非缺陷。

## 分支派生对象回收（合并后）

| 对象 | 结果 | 备注 |
|------|------|------|
| 目标机工作树（101：~/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp） | 保留（记原因） | `git worktree remove` 被拒：含 4 个修改文件（工作区内容经核对 = ref 070ab35 可达 blob，SAME_AS_REF ×4）+ 3 处未跟踪（其中 runs/20261108-204512-26227f9/ 指纹 26227f9 不在任何 ref，系本地一次运行的证据，从未入库）；判据①（无未跟踪文件）不满足 → [禁止] --force，保留 + 记原因，交 and-env-tidy 兜底 |
| ns + 镜像 tag（recycle --env test --branch rebind-andops-machine-101-temp） | 已回收（T2 填实） | 经目标机 master worktree（a87f952 最新入口）执行：`已回收=0 已不存在=1 仍被引用=0 删除失败=0`，RC=0——ns `andops-rebind-andops-machine-101-temp` 幂等重入命中（qualify 阶段 e2e recycle ×2 已回收），零工作负载项目无镜像 tag 候选 |
| 本地工作树（OpenCode 管理） | 空壳残留（记原因） | DELETE /api/worktree(force:false) 后 git 注册已移除、目录为空但被进程占用（旧会话 pty 句柄）→ 空目录删除未生效；OpenCode 记录仍含该目录（目录删除后由 OpenCode 重启回收，未重启记「记录待回收」）；交 and-env-tidy 兜底 |
| 本地分支 feature/rebind-andops-machine-101-temp | 已删除 | 先摘 upstream（origin/feature/rebind-andops-machine-101-temp）再 `git branch -d`（把过：070ab35 已并入 master）；全程未用 -D/--force |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止；记账项见「分支派生对象回收」表） | — |

## 图例

- 短把手：M = D:\code\andops（master worktree）
