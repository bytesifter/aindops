# 迭代需求：checker-consistency

- 分支：feature/checker-consistency
- 批次：2026.12.09

## 需求清单

- R-1 版本声明单一锚：规范正文 / 标准 / `docs/` 保留结尾「最后更新 + 版本」；`skills/**/SKILL.md` 的版本唯一锚 = frontmatter `version`，不再保留结尾版本 / 更新字段
- R-2 计数声明与断言去脆性：skill 计数只维护在 `docs/reference/mode-matrix.md`；断言在声明位缺失时降级 `note`、声明与目录数不符时报 `error`
- R-3 规范事实守卫：规范正文反引号内的仓内产物路径必须存在；外置层 / 示例 / 退役层名分档处置，退役层名仅允许出现在迁移记录中并记 `note`
- R-4 治理报告结构契约稳定：schema 只声明交接契约（必填 6 节 + 三张交接表列），人读长尾节转可选；正文骨架具备 `## 结果` 节
- R-5 审计面适用性三态：设计审计报告必须给出 `适用` / `不适用`（仅层缺位）/ `未命中`（diff 未触碰）结论及依据；豁免依据必须落本面判据，禁止跨条援引先例
- R-6 机器取值口径覆盖持久条目：`openspec/specs/**` 纳入信号面；豁免改由 change `.openspec.yaml` 的 `machine_scope: pointer` 声明优先，名字正则降为兜底并记 `via`

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 版本锚影响 29 份 `SKILL.md` 与全部分发副本；双锚会让下游出现两种「契约版本」真值 |
| R-2 | P1 | 计数断言每轮准出 / 收口都会跑；写死声明位或措辞即红，假红需人工解释 |
| R-3 | P1 | 新守卫一旦转 `error` 即成为常驻闸门；防「规范正文写死不存在路径 / 退役层名」复发 |
| R-4 | P1 | 治理报告每轮 tidy 产出；schema 与骨架双权威已经造成 11 条恒红 |
| R-5 | P2 | 审计面适用性属低频（每迭代一次），但误判会让审计义务静默豁免 |
| R-6 | P2 | 本仓无 specs，价值全在下游；信号为 advisory，不阻断 |

## 判据摘要

- R-1：29 份 `SKILL.md` 结尾 `**最后更新**` 命中 0、frontmatter `version` 命中 29；`check_norms.py .` `rc=0`
- R-2：无声明位的临时规范根上 `check_skill_count_consistency` 产出 `note` 不报 `error`；声明 3 / 目录 2 时产出 `error`（`skills/_shared/tests/test_check_norms_fact_claims.py`）
- R-3：`check_norms.py .` 的 `norm-path-existence` errors = 0；白名单外不存在路径 0 条；退役层名 2 条均为 `note`
- R-4：`python skills/_shared/tests/check_report_schema.py --type governance` `rc=0`；骨架含 `## 结果` 且位于「动作结果」之后、「图例」之前
- R-5：`aind-design-audit` 报告出现三态结论行；`audit-standards.md` grep 命中三态与「跨条援引」禁令；样例见 `test-reports/design-audit-applicability.md`
- R-6：`test_worktree_merge_check.py` 新增 fixture 覆盖 specs 命中 / 声明豁免 / 名字兜底 `via`；无 specs 时既有行为不变

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 所有已接入项目 | `aind update` 刷新技能副本与规范指针（`skills/_shared/tests`、`templates`、`SKILL.md` 口径随包） | 是（R-1：`SKILL.md` 结尾双锚形态不再合规；R-3 新守卫对下游自建规范体系生效，声明位缺失记 `note` 不阻断） | 无（随包分发，不另立 change） |

## 非目标

- 不统一规范正文链接基址（`F-178` 另议）
- 不扩内容面审计路由闭集（`aind-implementation-audit` / `aind-upstream-audit` 纳入路由归另一迭代）
- 不建通用「工件自声明」框架（只落 `machine_scope` 单键）
- 不做治理报告与 integration 报告的类型 / 落点分离
