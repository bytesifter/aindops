# 内容面审计：relocate-workbench-norm（2026.12.01）

- 迭代：`2026.12.01-relocate-workbench-norm`
- 内容面：`mixed`（norm + article）
- 审计时间：2026-12-01 14:39（Asia/Shanghai）
- 判定档位：`delivery`

## norm 面（aind-norm-audit 八维度口径）

| 维度 | 结论 | 依据 |
|---|---|---|
| 归属与加载 | 通过 | 文件仍在流程层；加载条件改为「变更工作台作业」，与准出 / 准入的指针消费一致 |
| 交叉引用 | 通过 | 活跃面旧名 0；`§4.1` 锚保留（钩子表引用）；快照 2 件已重生成 |
| 边界与重复 | 通过 | §四 工具复述删除（YAML / `project_context` / `project.md`）；与 `AGENTS.md` §六.10 口径一致 |
| 内部一致性 | 通过 | §二 死机制删除后，任务边界改写为「实现 / 测试 / 文档任务」，与钩子表不冲突 |
| 可执行性 | 通过（1 建议） | 钩子表加「阶段清单随工具版本演进」；建议后续把 §七 的机械面交给 D-44 计量 |
| 元数据 | 通过 | 最后更新 2026-12-01 / 版本 2.22；`check_norms` 元数据断言 rc=0 |
| 语言政策 | 通过 | 简体中文；模态三档；无 `SHALL` / `MUST` |
| 时效性 | 通过 | 工具侧 openspec 1.14.3；复述删除后不再随工具 schema 漂移 |

- 阻断项：0；建议项：1。
- 机械检查：`check_norms.py .` errors=0（11 条既存 warning）；`check_norm_map.py` / `check_core_snapshot.py` / `check_skill_copy_sync.py` / `check_skill_contracts.py` / `check_docs.py` / `check_bom_free.py` 全 rc=0。

## article 面（aind-article-validate 本地规范口径）

- 机械规则（9 条）：**0 错误 0 警告**；3 个 `coverage_gaps`（系列跨篇引用、指纹密度、事实归属）经人工判定通过。
- 结构：H2 一至六连续编号；标题内容化；无独立非正文块。
- 事实纪律：首轮全价 / 86% 重读 / 用户占 0.13% 均标样本与时点；无出处群体断言 0 处。
- 指纹：`——` 每千字 1.22（参考线 8）；「不是…而是」1 处（参考线 10）；招呼套式 0。
- 阻断：0。

## 结论

| 面 | 结论 | 编号 |
|---|---|---|
| norm | pass（0 阻断 / 1 建议） | 本报告 |
| article | pass（机械 0 错，3 缺口人工通过） | 本报告 |

**最后更新**：2026-12-01
**版本**：0.1
