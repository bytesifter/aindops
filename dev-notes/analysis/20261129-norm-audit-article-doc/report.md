# 规范审计（点名）：AGENTS-article.md 改动面（2026-11-29）

## 入口指纹

- branch：`feature/converge-article-docs`
- worktree：`D:\code\andops\.agents\worktrees\converge-article-docs`
- host：`LAPTOP-54A5IK37`
- session：`session-de986dfc-1ff6-47b9-9df5-5b62b61dbbce`

## 作用范围

- 点名审计 `norms/team/AGENTS-article.md` 本轮改动面：§2.2 / §3.9 / §3.10 / §4.2 / 页脚。
- 非全量八维：其余规范文件不在本 skill 的准出内容面范围；全量审计记 `not_executed`（原因见末节）。

## 确定性检查（脚本）

- `python skills/_shared/tests/check_norms.py .`：**errors=0**；warnings=11。
- 11 条 warning 全为既有 `norm-ref-direction` advisory（`norms/core/` 与 `norms/flow/` 的跨层承载引用清单），与本轮改动无关；本轮未新增 error / warning。
- 章节锚、元数据、模态、中英夹杂：0 违规。

## 语义检查（逐维度，改动面）

| 维度 | 判定 | 依据 |
|---|---|---|
| ① 归属与加载 | 通过 | 团队层单源；加载条件仍为「存在 `articles/` 或撰写 / 校验 articles」，未改触发面 |
| ② 交叉引用 | 通过 | 新增条款只引同文件 §2.1 / §3.1 / §3.4 / §4.2；check_norms 锚 0 error |
| ③ 边界与重复 | 通过 | §2.2 与 §3.9 共用「系列索引」但不复述；§3.10 与 §3.4 显式分工（可定位 vs 可核实）；§4.2 三行均指向对应节 |
| ④ 内部一致性 | 通过 | §2 表头「文章清单（系列索引）」五项 = §2.2 索引义务五项；§3.9 两形态 + 索引反查自洽；版本 4.7 |
| ⑤ 可执行性 | 通过 | 三套规则集样本验证（产物形态 / 系列引用 / 代码引用）；机械只出候选 / 裸 §，语义落 llm，`coverage_gaps` 如实记录 |
| ⑥ 元数据 | 通过 | 页脚 `最后更新 2026-11-29` / `版本 4.7`；无重复行 |
| ⑦ 语言政策 | 通过 | 简体中文正文；技术术语（`kebab` / `llm` / `regex_line_scan`）保留英文；未触发中英夹杂强调词 |
| ⑧ 时效性 | 通过 | 改动当日更新；无引用过期计数 / 示例 |

## 结论

- **pass（scoped）**：改动面 0 个新增 finding；0 个 CRITICAL。
- 覆盖缺口：全量八维（全部 `AGENTS-*.md`）未跑，记 `not_executed`——本轮内容面只点名到被改规范文件；全量由 `and-norm-audit` 独立轮次执行。
- 两条 planning 文本残留（proposal Impact 措辞 / design Risks 措辞）不属规范正文，已在 `test-reports/consistency-report.md` 记 WARNING。

**最后更新**：2026-11-29
**版本**：0.1
