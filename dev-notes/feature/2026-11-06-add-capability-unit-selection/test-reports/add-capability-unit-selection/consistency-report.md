# change↔代码一致性核对报告：add-capability-unit-selection

- 时间：2026-11-06
- 档位（profile）：delivery
- 核对能力：openspec-verify-change（只读，宿主逐 change 喂入；CLI 无 verify 命令，以 skill 形态执行）
- 结论字段：可复核 CRITICAL 数：0

## 总结记分板

| 维度 | 状态 |
|------|------|
| Completeness | 9/9 任务完成（apply progress，state all_done）；spec 依赖检查 Not applicable（skip_specs: true） |
| Correctness | Not applicable（无可读 delta specs——本 change 声明 skip_specs，零 delta） |
| Coherence | design D1-D6 全部遵循；2 项 SUGGESTION（均已处置 / 留痕，见发现区） |

## 判定明细

### Completeness

- 任务完成度 9/9；taskTrackingConfigured = true；无 unavailableTrackingFiles。
- Spec Coverage / Requirement Implementation Mapping / Scenario Coverage：Not applicable——本仓宪法（根 `AGENTS.md` §六.9）不设 specs，change 声明 `skip_specs: true`（有意省略，不计入未核项）。

### Coherence（Design Adherence，逐决策对照）

- D1 选择集 = 指名单元 + `pre` 传递闭包、拓扑序 = 全集序过滤：`skills/and-machine-manage/scripts/provision/provision.sh` L102-114（`SEL` 关联数组 + `sel_queue` BFS 闭包）+ L115-117（对全集序 `order` 过滤后回写，不对新集合重排）；语义注释 L96-99 逐字引 design——遵循。
- D2 闸门输入收窄到选择集：`ENV_UNITS` 构建于收窄后的 `order` 之上（L127-130），取值域注释 L124-126 显式引 design D2 并论证「闭包使环境级单元无法被 `--only` 隐藏，收窄不产生绕闸门的机会」；机主闸门判定 L142-146 消费该取值域——遵循。
- D3 fail-closed：三处 `am_die`（L101 `--only` 空值、L105 未知能力单元、L108 空选择集），无静默回落整集分支——遵循。
- D4 就绪判定口径不收窄：末段 check 调 `checks/check.sh` 整机判定（L211-216，无 SEL 过滤）；执行范围标注双通道——`--plan` 打印「供给范围（--only，含 pre 闭包）」（L135）、执行报告 `am_record "供给范围" SCOPE "${AM_SELECTED}"`（L185）——遵循。
- D5 唯一入口转发：`machine.sh` usage 声明 `--plan` / `--only`（L33-34）并转发给 provision / repair（L56-57）——遵循。
- D6 缺省语义零变更：`AM_ONLY_SET` 守卫的 else 分支置 `AM_SELECTED="(整集)"`（L120-122），缺省路径一行不改；owner-gate 整集用例保持全绿（tasks 4.x 验证栏留痕）——遵循。
- 契约面同步：`references/machine-standards.md` §4.1「供给选择粒度（选择型供给）」（L51-56）与实现面五要素一致（闭包 / 全集序过滤 / 闸门取值域 / fail-closed / 缺省零变更）。

### 发现

- CRITICAL：无。
- WARNING：无。
- SUGGESTION 1（`openspec/changes/add-capability-unit-selection/tasks.md:3`）：顶部映射行曾误推「无 `dev-notes/requirements/` 产物」——`AGENTS-docs.md` §三「契约影响下游项目」行仅豁免下游承接项，迭代三方案义务（§1.8）逐迭代无条件。处置：已在本轮消解——追加「更正」注记 + 三方案补齐（commit 1ffbdd0，qualify 门禁 prescribed 补课路径）。
- SUGGESTION 2（`skills/and-feature-qualify/SKILL.md:51`，合并 master 前）：master（8e1e8eb）携带的同行双引用触发验证流水线检查器按行配对误判（unit 层 2 失败根因），检查器缺陷本身未修。处置：用户裁决捎带拆行修复（触发面缓解，commit 24fcb81，change 范围外独立留痕）；检查器按行配对的真实修复归新迭代（2026-11-05 master 收口报告裁定不变）。

## 三态判定

仅带 `<file>:<lines>` 证据的 CRITICAL 判停下——本轮 CRITICAL 数为 0，判定「记账 2 项建议后继续闭环」。
