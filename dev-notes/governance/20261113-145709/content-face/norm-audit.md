# 内容面审计 —— 规范体系（and-norm-audit）

- 审计时刻：2026-11-13（准入收口 20261113-145709）
- 对象：`D:\code\andops`（master，含已合并的 define-andops-2x）
- 执行：子代理按 `and-norm-audit` skill 只读执行（确定性检查器 + 八维语义判定）；本文件为结论存档，正文由审计执行者返回
- 确定性检查：`check_norms.py` exit 0，summary errors=0 / warnings=0 / findings=[]

## 总结论

不通过：errors=0 / warnings=0（checker）/ 确证问题 5 项（另 3 项待人工确认）。

## 八维度判定板

| 维度 | 判定 | 依据/证据 |
|---|---|---|
| ① 归属与加载 | 不通过 | Q1：`norms/business/` 构成第 5 层，根 `AGENTS.md` §二 未录、仍声明 4 层模型 |
| ② 交叉引用 | 不通过 | Q2：`AGENTS-skill.md:5` / `:84` 引用已删除的 `docs/user-guide/ops-skills-manual.md` |
| ③ 边界与重复 | 通过 | 抽查 8 主题均单权威 + 指针 |
| ④ 内部一致性 | 不通过 | Q3：`AGENTS-priority.md:111` 与 `:135` 自相矛盾（已有 F-37 跟踪）；Q4：章号断裂（AGENTS-skill §六 后无编号 H2；openspec / notebook 子节无编号） |
| ⑤ 可执行性/正确性 | 不通过 | Q5：`AGENTS-skill.md:80` 称 14 个 `and-*`，实际 16 个（漏 and-feature-assess / and-workitem-ledger） |
| ⑥ 元数据 | 通过 | 确定性 0：13 个 AGENTS-* + 根 AGENTS.md 元数据齐全无重复 |
| ⑦ 语言政策 | 通过 | 确定性 0：无加粗模态、无 SHALL/MUST、无中英夹杂 |
| ⑧ 时效性 | 待确认 | D1（校准样例「本 change」无指代）、D2（12 分钟 / 2–4 Job 断言无出处）、D3（glossary 发布权威指向未实现 skill） |

## 确证问题

- Q1：`norms/business/README.md:8-14` 与根 `AGENTS.md:21` / §二 / §四 不一致（依据 §六.1）。
- Q2：`norms/AGENTS-skill.md:5`、`:84` 死引用（依据 §六.4）。
- Q3：`norms/AGENTS-priority.md:111` vs `:135`（与 F-37 同项）。
- Q4：`norms/AGENTS-skill.md:68`；`norms/AGENTS-openspec.md:42/54/63/69`、`:118/:134`；`norms/AGENTS-notebook.md:9` 章号不连续。
- Q5：`norms/AGENTS-skill.md:80` 计数失真（依据 §六.6）。

## 待人工确认

- D1：`norms/AGENTS-priority.md:134`「本 change」指代（归档后路径）。
- D2：`norms/AGENTS-priority.md:118` 未标注出处的经验事实。
- D3：`norms/AGENTS-glossary.md:34` 指针指向未实现的 `and-version-release`。
