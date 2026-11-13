# 集成收口报告 20261113-084353

- 时间：2026-11-13 08:43:53
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.9

## 要点（先看这里）

- 本轮合并：1 个分支（wire-priority-contract-consumers）；未合并：2 个（add-demand-backlog / add-test-parallelism-and-stage-metering，证据指纹过期，已透传 reverify 交回 and-feature-qualify）
- 归档：1 个 change（wire-priority-contract-consumers）；收口提交 / 发布：已提交 / 已推送
- 需要你处理 / 异常：wire 本地工作树空壳残留（目录节点被进程占用）交 and-feature-discard 兜底；`.dsh/.andops-manifest.json` 非本轮产物滞留改动未纳入；2 分支需回 feature 侧重验

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/wire-priority-contract-consumers | 2026.11.12-wire-priority-contract-consumers | wire-priority-contract-consumers | unit needed（andops/cli）；systest / e2e not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, c8fdeaef，形态 ok) | 成功 |

- 门禁由 `worktree_merge_check.py --profile delivery` 确定性输出：`allowed=true`，unit 层证据（andops / cli，指纹 bae2fc3）pass，`checks/shell-syntax` pass，`iteration_binding` ok，`task_completeness` 10/10。
- 合并前形态 `pending`（before=34f9061c，feature=8879277b）；合并后形态 `ok`，merge_sha=c8fdeaef。
- 合并后已删除本次远端分支 `origin/feature/wire-priority-contract-consumers`（尖端 SHA 8879277b，还原线索）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.12-wire-priority-contract-consumers | 全覆盖：R-1→D1/D4→静态守卫（grep + check_norms）；R-2→D2→unit 真实台账系统态输入；R-3→D3→unit 坏样例逐条命中；R-4→D5→静态一致性（grep + 八文件 diff） | 对齐 | 准入时刻重判（requirements.md / design.md / test-plan.md 三件套读面），无「准出后删文档」窗口；systest / e2e `not_needed` 理由非空且成立（纯本地守卫脚本、零工作负载仓） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| wire-priority-contract-consumers | 过(unit needed) | 已归档（archive/2026-11-13-wire-priority-contract-consumers） | 不适用（`.openspec.yaml` skip_specs 声明，零 delta；归档前历史形态判定 already_merged，merge_sha=c8fdeaef） | 是 |

- 归档资格合并后复判：关联分支已合并（本轮 c8fdeaef）+ 任务 10/10；`openspec validate` 第二道防线通过；台账复核：F-34 由本 change 交付关闭（移入已关闭索引），本轮新登 F-37。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: wire-priority-contract-consumers master 收口（台账关 F-34、新登 F-37）` | 成功 / 失败(原因) | T1 结构提交：归档产物 + 台账随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261113-084353` | 成功 / 失败(原因) | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限本次运行产物（显式路径：`dev-notes/issues.md` + `openspec/changes/` 归档移动 + 本报告）；`.dsh/.andops-manifest.json` 超出改动（非本轮产物）未纳入，见「异常」。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | G0 就绪读面 `overall=pass`；`warm` 未暴露记不适用；`build` 幂等成功（零工作负载零镜像产出）；`up` 幂等确保 ns `andops-master` |
| unit | 已执行 | andops 368/368 pass；cli 112 passed + 2 skipped（合法，`invalid_skips`=0）+ 0 failed；指纹 `25c16ac8` = master 推送树（39566b7）；carrier=shared-runner 与声明一致；两 Job 收证即清 |
| integration（系统内） | 已执行 | systest/andops 28/28 pass；指纹与 carrier 同上；Job 收证即清 |
| e2e | 已执行 | pass（smoke → recycle → entry-contract 全链）；指纹一致 |

- 证据落点：入口对 `--branch master` 平铺输出，目标机 `dev-notes/governance/20261113-08{4927,5027,5028,5041,5136,5137}/evidence/`（unit/andops、unit/cli、systest/andops、e2e 四目录 + runs 原始件），已整批回传入库至本档案袋 `evidence-master-integration/`（23 文件）；义务单位齐全性 4/4（unit：andops+cli、systest：andops、e2e：项目一份）。
- AI 复核（integration-standards §八）：证据由入口 collect 派生（非手写）；carrier / 指纹 / timestamp 与 Job 时间线一致，无形状矛盾。
- 追加记录：目标机 `20261113-084927` / `20261113-085041` 两目录残留 collect 认领锚 `.handle`（提交时刻目录，collect 落新时刻目录后未回收空锚），随证据一并回传留档；无 Job / pod 残留对账项。

## 回收（生命终点 6 件套 · feature/wire-priority-contract-consumers）

| 对象 | 结果 | 备注 |
|------|------|------|
| 远端分支 origin/feature/wire-priority-contract-consumers | 已回收 | 尖端 SHA 8879277b 记录在案（本报告 + 合并提交） |
| 目标机工作树（101） | 已回收 | 未跟踪证据先归档后清理；`git worktree remove` 成功；注册与目录核查双零 |
| ns + 镜像 tag | 已回收 | 入口 `recycle --env test --branch feature/wire-priority-contract-consumers`：已回收=1（ns `andops-feature-wire-priority-contract-consumers` 删除并复核消失），镜像候选空集免采快照；一次性域随 ns 连带 GC |
| 测试过程产物（Job / pod） | 已不存在 | 随 ns 删除连带；无残留对账项 |
| 本地分支 | 已回收 | upstream 已摘（origin 分支已删）→ `branch -d` 把关通过（was 8879277b） |
| 本地工作树 | 空壳残留 | git 注册已移除、内容已空，目录节点被其他进程占用删除未生效 → 交 and-feature-discard 兜底 |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/add-demand-backlog | 2026.11.13-add-demand-backlog | add-demand-backlog | unit needed（andops/cli） | unit/andops 证据缺失（计划承诺未兑现）：未在迭代 test-reports 与根 dev-notes/test-reports 的latest/ 内找到代码指纹前 7 位为 260b9ac 的证据（已扫描 2 个证据根目录）；checks/shell-syntax：证据代码指纹与当前代码不一致（已扫描 2 个证据根目录），视同未执行（重跑即愈） |
| feature/add-test-parallelism-and-stage-metering | 2026.11.12-add-test-parallelism-and-stage-metering | add-test-parallelism-and-stage-metering | unit needed（andops/cli）+ systest needed（andops）+ e2e needed | unit/andops、systest/andops、e2e 证据缺失（计划承诺未兑现）：未找到代码指纹前 7 位为 9c954bd 的证据；checks/shell-syntax：证据代码指纹与当前代码不一致，视同未执行（分支留证指纹 0361e271，准出后代码又改 → 证据过期） |

**reverify 重验指引块**（机械判定输出原样透传，交 `and-feature-qualify` 作为重验事实基座；字段语义权威 = `worktree_merge_check.py` docstring「输出」段）：

```json
{
  "feature/add-demand-backlog": {
    "reverify": {
      "expected_fingerprint": "260b9ac89616d4bdd549d54245b6aabe97b2c006644241652b88ce6cccc063d0",
      "needed_layers": { "unit": ["andops", "cli"] },
      "machine_pointer": "101",
      "master_ahead_commits": 0
    }
  },
  "feature/add-test-parallelism-and-stage-metering": {
    "reverify": {
      "expected_fingerprint": "9c954bd7e07012c5cfadde8eaa5783906fcd4e12e6e8df3ad71dbd64942b7cf7",
      "needed_layers": { "unit": ["andops", "cli"], "systest": ["andops"], "e2e": null },
      "machine_pointer": "101",
      "master_ahead_commits": 0
    }
  }
}
```

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.12-wire-priority-contract-consumers | norm | and-norm-audit | 确定性 errors=0 / warnings=0（①②④⑥⑦ 全过）；语义维度 ①②③④⑧ 通过、⑤ 待确认（1 项语义·存疑：`norms/AGENTS-priority.md:110` 纪律四与 `:133` checker 断言的字面张力，已登记 F-37 暂缓跟踪）；整体合规，不阻断准入 | 本报告（准入时刻独立重判，非复用 qualify 期 norm-audit-report.md） |

## 异常

| 停止点 | 原因 |
|--------|------|
| 回收（本地工作树） | wire 本地工作树空壳残留：git 注册已移除、目录内容已空，目录节点被其他进程占用（Permission denied / being used by another process），空目录删除未生效 → 交 and-feature-discard 兜底（宿主重启后可随记录回收） |
| 收口提交（范围外改动） | `.dsh/.andops-manifest.json` 存在非本轮产物实际改动（targets/faces 结构变化，andops-cli 工具生成物，54 行）：不属本轮运行产物、非证据类 → 按 integration-standards §六 停下报告、不擅自纳入；留待归属能力（and-env-ready / and init/update 链）或人工处置 |
| 门禁（2 分支） | add-demand-backlog / add-test-parallelism-and-stage-metering 证据指纹过期（准出后代码再改），不合并，原因与 reverify 块已透传（见「未合并（原因）」区），交回 and-feature-qualify 重验 |

## 图例

- 短把手：M = D:/code/andops（master worktree）。
