# 迭代需求：closeout-gate-consistency

- 分支：feature/closeout-gate-consistency
- 批次：2026.11.25

## 需求清单

- R-1 准出 T2 复跑门禁命令可执行：`check_norms.py` 以仓库根为参数（不是 `norms/`），传错根只报一条用法错误（F-63 / F-163）
- R-2 验证标准门表门号唯一：`C 实例存在` = 12、`副本同步结果` = 13（F-63 附带项）
- R-3 change 清单切分单一权威：门禁与携带集两消费方同文同集；非法分隔符（`/`、`|`）给可执行错误（F-150）
- R-4 计划 `not_needed` 理由与声明面交叉：机械可判的假事实阻断，声明面覆盖仅提示（F-149）
- R-5 迭代三件套缺件时门禁给出起草方式（`/and-iteration-draft` → 人确认表态 → 重跑），准出第 5 门承接（F-77）
- R-6 单会话双入口的会话前置可判：拆两支（未归档 / 会话为执行入口）+ 两会话口径（F-102）
- R-7 门禁判定面 = 当前迭代：第 4 门（迭代↔change）与第 9 门（C 表闭集）只判本轮迭代；历史债记录 / 统一修复，不阻塞后续迭代

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 直接决定 T2 证据门禁可执行性：按标准字面执行必红（实测 23 条误报） |
| R-2 | P2 | 门号可引用性；影响报告引用与审计取数 |
| R-3 | P2 | 声明面解析口径；判别错位会产生孤儿 / 声明未做假阻断 |
| R-4 | P2 | 表态理由可复核性；假事实理由会被机械放行 |
| R-5 | P1 | 每轮准出必经三件套；缺生产者导致临场手写补齐 |
| R-6 | P1 | 每轮单会话收口必现一个预期残留，口径此前未定 |
| R-7 | P1 | 本轮实测：修历史 C 表触发第 4 门假「声明了没做」；历史债会永久阻塞新迭代 |

## 判据摘要

- R-1：`python skills/_shared/tests/check_norms.py .` → rc=0；`... norms` → rc=2 且 findings 恰 1 条（issue 含「根 AGENTS.md」）；`test_check_norms.py` 覆盖两形态
- R-2：`Select-String '^\| 1[23] \|'` 得门号 12 / 13 各一条，无重号
- R-3：`dev_notes_layout.split_change_list` 为唯一实现；三种合法分隔同集、非法分隔返回 error（用例覆盖）
- R-4：理由称「未声明该层」而声明面有义务 → 门禁红；合法豁免 → 放行且 `notes` 含声明面提示
- R-5：三件套缺件时 `docs_triad.reasons` 含 `/and-iteration-draft` 与「人确认分层表态」；齐备时不含
- R-6：`integration-standards.md` §五 两支可检索；`blocked-host` 合法来源在 `norms/core/reclaim-contract.md` §三
- R-7：`iteration_binding.iterations == [当前迭代]`（历史迭代被触碰不判违规）；`check_lifecycle_object_list.py <根> --iteration <迭代>` rc=0，缺省全仓形态仍可检出

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
