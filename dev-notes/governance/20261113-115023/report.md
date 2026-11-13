# 集成收口报告 20261113-115023

- 时间：2026-11-13 11:50:23
- 应用：andops
- 执行入口：D:/code/andops（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：references/integration-standards.md v2.9
- 关联轮次：上一轮报告 `20261113-084353`（wire-priority-contract-consumers 收口；两分支被拦后本轮补验回归）

## 要点（先看这里）

- 本轮合并：2 个分支（add-demand-backlog / add-test-parallelism-and-stage-metering，上一轮证据补齐后回归）；未合并：1 个（fix-contract-test-ns-leak，证据缺失 + 1 任务未完成）
- 归档：2 个 change；收口提交 / 发布：已提交 / 已推送
- 需要你处理 / 异常：fix-contract-test-ns-leak 需回 and-feature-qualify 补齐证据与收尾任务；`.dsh/.andops-manifest.json` 滞留改动延续（上轮异常，仍未处置）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-demand-backlog | 2026.11.13-add-demand-backlog | add-demand-backlog | unit needed（andops/cli）；systest / e2e not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, 9c0d7d7e，形态 ok) | 成功 |
| feature/add-test-parallelism-and-stage-metering | 2026.11.12-add-test-parallelism-and-stage-metering | add-test-parallelism-and-stage-metering | unit + systest + e2e 全 needed（andops/cli/systest=andops） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（unit+systest+e2e 证据全 pass，指纹 9d5206b 一致） | 已合并(--no-ff, 079f4dc7，形态 ok) | 成功 |

- 分支 1 合并前形态 `pending`（before=58303c1c，feature=5365a747）→ 后 `ok`；分支 2 合并前 `pending`（before=9c0d7d7e，feature=85c5f896）→ 后 `ok`。
- 两远端分支已删除（尖端 SHA：add-demand-backlog=5365a747、add-test-parallelism=85c5f896，还原线索）。
- 分支 2 上一轮因准出后代码再改导致证据过期被拦；本轮 qualify 补跑四层（新指纹 9d5206b）后回归，门禁全绿——重验闭环按 reverify 指引块完成。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-add-demand-backlog | 全覆盖：R-1→D1/D2/D5→unit（check_demand_backlog rc=0 + pytest 12 项）；R-2/R-3→D4→unit（git mv 同提交改指 + git grep 白名单守卫）；R-4→change design D9（wire c8fdeaef 裁决承接）→unit（check_norms rc=0）；R-5→retired-names 登记→unit（check_skill_contracts） | 对齐 | 准入时刻重判；systest/e2e `not_needed` 理由非空且成立（零入口、零部署脚本、零运行时改动） |
| 2026.11.12-add-test-parallelism-and-stage-metering | 全覆盖：R-1→D1/D2→systest（28 套件 worker 池真实跑）+ e2e 契约回归；R-2→D4/D5→static（shell-syntax）+ e2e（NotFound 三分类）；R-3→D3→systest（derive_verdict 层感知）；R-4→D6/D7/D8→systest 计量字段留痕 | 对齐 | 四层全 needed 与「deploy.sh 大改最强回归面」取舍一致；e2e 不可豁免的论证成立（test-plan §覆盖取舍） |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-demand-backlog | 过(unit needed) | 已归档（archive/2026-11-13-add-demand-backlog） | 不适用（skip_specs 声明；归档前历史形态判定 already_merged，merge_sha=9c0d7d7e） | 是 |
| add-test-parallelism-and-stage-metering | 过(全层 needed) | 已归档（archive/2026-11-13-add-test-parallelism-and-stage-metering） | 不适用（skip_specs 声明；历史形态判定 already_merged，merge_sha=079f4dc7） | 是 |

- 归档资格合并后复判通过；`openspec validate` 双过；台账复核：两 change 无派发 F 项关联（grep 零命中），无关闭动作；本轮实施发现见「异常」与台账（无新增缺陷行——回收与审计均无新缺陷）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-demand-backlog + add-test-parallelism master 收口（需求台账落地 + 测试并行化）` | 成功 / 失败(原因) | T1 结构提交：两归档产物随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261113-115023` | 成功 / 失败(原因) | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限本次运行产物（显式路径：`openspec/changes/` 归档移动 + 本报告 + runs 归档件）；`.dsh/.andops-manifest.json` 超出改动延续上轮异常，不纳入。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 目标机 master worktree ff 至 7937490；G0 `overall=pass`；`warm` 未暴露记不适用；build 幂等零镜像；up 确保 ns `andops-master` |
| unit | 已执行 | andops 381/381 pass（含本轮新增 check_demand_backlog 守卫 13 项）；cli 112 passed + 2 skipped（合法）+ 0 failed；指纹 `5ced6b39` = master 推送树；worker 池并行 4 留痕（本轮交付自证） |
| integration（系统内） | 已执行 | systest/andops 28/28 pass，workers=4（层内并行化生效：上轮串行约 23 分钟 → 本轮 Job 约 1 分钟）；指纹一致 |
| e2e | 已执行 | pass（check → smoke → recycle ×2 → entry-contract 全动词链） |

- 证据落点：目标机 `dev-notes/governance/20261113-115{351,501,503,512,544,546}/evidence/`（四层 + runs 原始件）整批回传入库至本档案袋 `evidence-master-integration/`（22 文件），目标机已清；义务单位齐全性 4/4。
- AI 复核（integration-standards §八）：证据由入口 collect 派生；carrier / 指纹 / timestamp 一致；systest 证据含 timing / parallelism 字段（R-4 计量交付自证），无形状矛盾。

## 回收（生命终点 6 件套 · 两分支）

| 对象 | add-demand-backlog | add-test-parallelism-and-stage-metering |
|------|--------------------|------------------------------------------|
| 远端分支 | 已回收（SHA 5365a747） | 已回收（SHA 85c5f896） |
| 目标机工作树（101） | 已回收（latest 7 文件与入库 blob 一致；runs 3 目录 9 文件回传归档后清理；注册/目录双零） | 已回收（全部非干净文件内容已入库——runs 随准出提交入库、suites.log 为 F-32 已知 gitignored 零消费件；注册/目录双零） |
| ns | 已回收（`andops-feature-add-demand-backlog` 删除并复核消失） | 已不存在（幂等重入命中，qualify 侧已回收） |
| 镜像 tag | 无删除项（运行态候选空集免采快照） | 同左 |
| Job / pod / 一次性域 | 随 ns 连带 GC | 同左 |
| 本地工作树 | 已回收（干净删除） | 已回收（干净删除） |
| 本地分支 | 已回收（-d 把关通过，was 5365a747） | 已回收（-d 把关通过，was 85c5f896） |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/fix-contract-test-ns-leak | 2026.11.13-fix-contract-test-ns-leak | fix-contract-test-ns-leak | unit needed（andops/cli）+ systest needed（andops）+ e2e needed | unit/andops、systest/andops、e2e 证据缺失（计划承诺未兑现）：未找到代码指纹前 7 位为 ef6579b 的证据（已扫描 2 个证据根目录）；checks/shell-syntax：证据指纹与当前代码不一致，视同未执行；change 任务 9/10（1 项未完成，交人判） |

**reverify 重验指引块**（机械判定输出原样透传，交 `and-feature-qualify`；字段语义权威 = `worktree_merge_check.py` docstring「输出」段）：

```json
{
  "feature/fix-contract-test-ns-leak": {
    "reverify": {
      "expected_fingerprint": "ef6579bb3b7ffe0e24f623eab05aacf850c4b8b9cae86b2910487b8af3dcd94d",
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
| 2026.11.13-add-demand-backlog | norm | and-norm-audit | 确定性 errors=0 / warnings=0；语义复核：AGENTS-priority v0.3 三域适用对象与三种档位语义并立清晰、F-34 裁决行保留，AGENTS-docs §1.8 台账例外白名单两处（位置/类型规则 + 单写者指针，schema 不复述）——整体合规，不阻断准入 | 本报告（准入时刻独立重判） |
| 2026.11.12-add-test-parallelism-and-stage-metering | （页脚未声明，缺省 code） | 无（code 面无专属审计 skill，F-14 已知缺口） | 不适用（缺省 code） | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 门禁（1 分支） | fix-contract-test-ns-leak 证据缺失（指纹 ef6579b 无证据）+ 任务 9/10 → 不合并，reverify 块已透传，交回 and-feature-qualify |
| 收口提交（范围外改动） | `.dsh/.andops-manifest.json` 非本轮产物实际改动延续（上轮报告已记，andops-cli 工具生成物，归属处置仍未发生）——本轮继续不纳入，提请归属能力 / 人工处置 |
| 跨缝执行 | ssh 手拼引号两次被 PowerShell/远端 bash 解析层破坏（F-12 已知），改走脚本文件通道（scp + bash）规避——机制噪声，不影响结果 |

## 图例

- 短把手：M = D:/code/andops（master worktree）。
