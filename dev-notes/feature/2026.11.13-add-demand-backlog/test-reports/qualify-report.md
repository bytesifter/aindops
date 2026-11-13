# 验证报告 add-demand-backlog

- 时间：2026-11-13 10:50:00（D9 融合后重验版）
- 分支：feature/add-demand-backlog
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.7（2026-11-11）
- 代码指纹：`3f76c8b9d3f17146854301b728750c65d924d21bbdf72bff15e4b1df37350add`（定稿树尖 `1295be1f`，unit 双单位证据同指纹）
- 迭代：`dev-notes/feature/2026.11.13-add-demand-backlog/`（`**change 清单**：add-demand-backlog`）

## 要点（先看这里）

- 本轮验证：**D9 融合后全链绿**——吸收 master（wire 评分列化裁决）→ AGENTS-priority 三语义 ∪ F-34 裁决 ∪ 台账行列化（v0.3）→ backlog 8 列 + checker 13 项 → 定稿树尖重取证：unit 双单位 pass（andops 377/377、cli 112/114+2skipped）同指纹 `3f76c8b9`，static rc=0；systest / e2e 表态豁免不变。
- 证据：unit 2 份 + checks 1 份，同指纹 `3f76c8b9`；豁免通道 2 层（`not_needed` + 非空理由）。
- 需要你处理 / 异常：无阻断。3 条实施发现待台账登记（入口 `--json` 参数序缺陷、引擎迭代解析过渡期偏差、目标机分支 ref 不随 push 自动对齐），去向见实施发现节。
- **终态复验（2026-11-13 10:58）**：master 无前进（`58303c1c` 为分支祖先）、工作树干净、`worktree_ops_gate` allowed=true、携带集完成度重取 **16/16 complete**（组 4 并入）、合并门禁 `allowed=true`（unit pass / static pass / systest·e2e 表态豁免）——本轮 qualify 无新增验证动作，终态确认：分支可合并，交 `and-feature-admit`。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | `worktree_branch_changes.py`（重取）携带集 {add-demand-backlog}；`--completeness-only`：total 10 / done 10 / incomplete 0 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok；R=ok / D=ok / T=ok；互引=ok | `worktree_merge_check.py` `docs_triad` 机械值；`plan_source=2026.11.13-add-demand-backlog`（表态段读到，systest/e2e 判 `skipped`）；AI 语义结论见下节 |
| 形态声明 / 复核结果 | 未声明（非纯文档） | 引擎 `pure_doc.declared=null`、`review=not_declared`；本轮触及 norms/ skills/，豁免不适用 |
| 本地镜像同步 | 已同步 | `local_copy_sync.py`：`mirrored 2`（check_demand_backlog.py + test 文件 → `.dsh/skills`） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | apply 期 4 提交（`7093eef9` 工件 → `dc8ead76` 台账 → `716e1d25` 改名+引用面 → `14b0aad0` 收口）+ 本轮 3 提交（三件套 `7b92ca9f`、页脚 `1dae8eaf`、核对报告 `f27191e6`） |
| 2. 同步主干 | 执行 | 第一轮：Already up to date（master 34f9061c）；D9 融合轮：`git merge master` 两文件冲突（AGENTS-priority 三处 / issues.md 元数据）按 design D9 融合表人工解决（`bf06dbf9`） |
| 3. 冲突解决 | 不适用 | 无冲突（无合并内容） |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数 **0**；1 条 SUGGESTION 记账；明细见 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/add-demand-backlog`（new branch）；末次推送随证据提交 |
| 6. 检出 | 执行 | 目标机 101 `~/.andops/worktrees/andops/feature/add-demand-backlog`（base fetch + worktree add，HEAD `f27191e`） |
| 7. 单元测试 | 执行 | ensure-ready `check --json` = `{"overall":"pass"}`；定稿树尖 `1295be1f` 重取证：`test --layer unit --async` 双单位（句柄 `*-3f76c8b9`）→ wait → collect：andops **pass**（377/377）、cli **pass**（112/114，2 skipped），同指纹 `3f76c8b9` |
| 8. 构建/部署 | 执行 | `build` rc=0（零工作负载幂等零产出）；`up --env test` rc=0（ns `andops-feature-add-demand-backlog` 幂等确保） |
| 9. 系统内 / 端到端 | 不适用 | 计划表态 `not_needed`（理由非空）：零入口 / 零部署脚本 / 零运行时改动，契约矩阵与全动词链被测对象未变（`AGENTS-test.md` §1.3 豁免通道，不产证据义务） |
| 10. 证据 | 执行 | 目标机收证后 scp 回传入库：`test-reports/latest/{unit/andops, unit/cli, checks/shell-syntax.json}`；静态检查 `test --layer static` rc=0 |
| 11. 提交并推送 | 执行 | 证据 + 本报告随分支提交并推送（树指纹不受证据提交影响：test-reports 在 `FINGERPRINT_EXCLUDES` 内） |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 7 探针 | `check --env test --json` 空输出：入口公共段 `AM_JSON=0`（deploy.sh:1394）重置外部前缀赋值，verb 层只认首参 `--json`（deploy.sh:481）——改用 `check --json --env test` 拿到 `{"overall":"pass"}` | verify-standards §七「记账 + 继续」；入口参数解析缺陷属实施发现（去向见下），非本轮 change 交付范围 |
| 设计清单 | design D8 引用面清单漏列 `docs/architecture/application.md:32`，grep 校验发现后补改；`.dsh/` 副本 `lint.py` 随源机械同步 | 同一意图的超集完成（consistency-report §四 D7 行）；设计清单型任务的验证列 [推荐] 用全仓 grep |
| 迭代页脚 | `**分支**` 兼容注记初版缺失 → 引擎 `plan_source=null`（表态段未读，systest/e2e 曾误视同 needed）；补「兼容注记」行（`1dae8eaf`）后判定正确 | verify-standards §二「停下补齐后重跑」路径已走完；根因（engine `resolve_iteration` 与 §1.8 声明制过渡期偏差）为既有债，见实施发现 |
| 证据指纹 | 第一轮证据指纹 `5e0cec3e` ≠ 树尖 `bb8e82df` 期望 `260b9ac`：`local_copy_sync` 的 `.dsh/` 镜像混入证据批提交，树指纹漂移 | verify-standards §二 时序纪律（镜像先于取证提交定稿）——D9 已固化该教训；机制债（`FINGERPRINT_EXCLUDES` 不含 `.dsh`）归 F-27 家族，本 change 以时序闭环 |
| 目标机 ref | push 后目标机分支 ref 未自动对齐（ff 效果未留存于 ref），Job 从 base repo 取码跑旧树 → 证据指纹 `5e0cec3e` 误报 | `checkout -B` 强制对齐 + HEAD/base ref 双验证后重取证（新句柄 `*-3f76c8b9`）——见实施发现第 3 条 |
| wait 句柄 | 第一轮重取证时 wait/collect 误用旧句柄 `*-5e0cec3e`（旧 Job 已清，collect 报「查无此 Job」，无副作用）→ 发现后对新句柄 `*-3f76c8b9` 补 wait + collect | 操作自查自纠，无状态污染；句柄含树指纹的设计使错配可自证 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.13-add-demand-backlog | 全覆盖 | 对齐 | R-1 台账（D1/D5/D9 + unit pytest 13 项与 checker rc=0 判据，评分列口径）、R-2 改名（D4 + git grep 零残留判据）、R-3 引用面（D4/D5 + grep 与守卫 rc=0）、R-4 priority 扩展（D6/D9 + check_norms 判据，v0.3 三语义 ∪ F-34 裁决）、R-5 旧名防回流（D8 + check_skill_contracts 判据）；needed 层 = unit（双单位 + static），豁免层有表态有理由；无 R 项缺层、无 needed 层无断言 |

## 内容面审计（页脚 `**内容面**：norm`）

按内容面路由调 `and-norm-audit`（八维度：确定性五维复用 `check_norms.py` errors 0 / warnings 0；语义四维 AI 判定全通过）；判定板与三分区明细见 `test-reports/norm-audit.md`——确证问题 0、待人工确认 0、信息项 2（单写者无机械强制为同构先例；引擎解析过渡期偏差为既有债）。code 面无专属审计（F-14 已知缺口，pytest 12 项 + 守卫套件确定性覆盖）；docs 面为引用面机械改指，design 审计不适用。

## 实施发现 + 去向 / 待登记清单

| 发现 | 去向 |
|---|---|
| 入口 `check` 的 `--json` 开关失效（公共段 `AM_JSON=0` 重置 + verb 层只认首参；标准命令形态 `check --env test --json` 拿不到 JSON） | **待登记新 F 项**（admit 轮写入 `dev-notes/issues.md`）；承接 change 拟立 `fix-entry-json-flag`（判据 = `--json` 任意位置生效或 AM_JSON 不被重置 + systest 契约用例覆盖） |
| 引擎 `resolve_iteration`（`worktree_merge_check.py:460`）仍依赖页脚 `**分支**` 行定位迭代与计划读取，`AGENTS-docs.md` §1.8 声明制已删该锚——新迭代缺行即 `plan_source=null`（表态段失效、全层误视同 needed） | **待登记新 F 项**（与 F-31 同族、独立于本 change）；承接 change 拟立 `align-engine-iteration-declaration`（判据 = 声明制路径（binding.iterations）直接定位计划与证据，页脚 `**分支**` 仅作兼容注记）；本轮以兼容注记绕行 |
| 目标机分支 ref 不随 push 自动对齐：worktree 内 ff 成功但 ref 效果未留存（deploy.sh 取证链内部含防御性 `reset` / 同名 checkout，reflog 仅 2 条），Job 从 base repo 取码跑旧树 → 证据指纹失配误报 | **待登记新 F 项**（承接 change 拟立 `align-target-ref-sync`：检出与取证前 [必须] 断言 `HEAD = origin/<分支>`，失配 fail-fast 而非静默跑旧码）；本轮 `checkout -B` + HEAD/base ref 双验证绕行 |
| `FINGERPRINT_EXCLUDES` 不含 `.dsh/`（装配面镜像参与代码指纹）与不含 `docs/`（F-27 原登记项） | 已有 F-27 登记在案（P0 待修，去向 `fix-integration-evidence-integrity`）；本轮时序纪律绕行，不新增条目 |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.13-add-demand-backlog/`；<change> = `add-demand-backlog`。
- `missing`/`stale` = 证据缺失或指纹不符；`pass` = 证据齐全且指纹匹配；`skipped` = 计划表态显式豁免（`not_needed` + 非空理由）；`not_applicable` = 义务不适用。

**最后更新**：2026-11-13
**版本**：1.0
