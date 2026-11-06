# 迭代技术方案：complete-stacked-change-triads

> 决策全文唯一权威：`../../openspec/changes/complete-stacked-change-triads/design.md`（D1~D5、被否方案、Risks / Trade-offs）；需求见 `../requirements/complete-stacked-change-triads/README.md`（R-1 / R-2）
> 本页为迭代层方案总览（决策摘要），体例依据 `norms/AGENTS-docs.md` §1.8
> 最后更新：2026-11-06

## 决策摘要

| 决策 | 内容 | 需求锚 |
|------|------|--------|
| D1 | ①③④ per-change 三方案 = 迭代三方案母本（`dev-notes/*/add-runner-go-image/`）的 scope 提取视图，母本仍是唯一权威；[禁止] 引入母本之外的新需求 / 新决策，视图与母本漂移时改母本、再重提取（单源约束，防双权威漂移） | R-1 |
| D2 | 表态分档：① 真实表态 unit=needed / systest=needed / e2e=not_needed（只改机器域供给选择表达面，无 ns 消费面）；③④ 走 `norms/AGENTS-test.md` §3.1 文档 / 规范型等价捷径，三层 not_needed 各带非空理由（纯文档变更运行时行为零增量） | R-2 |
| D3 | 边界收口：本 change 交付 = 簿记文件 + 机械自检通过；master 锚修复、merge master、目标机重验证、admit 重评、① 分支删除全留既有闭环——在本分支顺手做任何一件都会构成新的堆叠，重演本次拦截 | R-1 |
| D4 | 指纹后果接受：补簿记必变树指纹，既有证据（`c5293a1`）作废；重验证与 master 同步、master 锚修复同批一轮完成。备选「dev-notes 簿记加入指纹排除清单」：改机制面超权限且稀释指纹问责，弃 | R-1 |
| D5 | ⑤ 自身纳入 per-change 簿记（范围扩展）：per-change 键门禁对簿记 change 自身同样生效（递归，admit 第三轮拦截实证）；⑤ 无堆叠母本，体例取**独立迭代视图**——上游指针指向本 change 的 proposal / design 全文，与 master 侧 `audit-qualify-admit-materials` 为①补簿记的体例同款。备选「照①③④提取视图」：⑤ 无母本可提取，硬造母本即制造双重权威，弃 | R-1 / R-2 |

## 范围排除（另案，本 change 不做）

- master 锚解析缺陷修复——已另案落地（master `24fcb81`，本分支随 merge `4f913fa` 带入）；
- 堆叠模型立法（分支多 change 合法性、门禁键口径统一、per-change 问责强化）——norms 另案慢议；
- ① 分支（`feature/add-capability-unit-selection`）ref 与工作树删除——归 admit / tidy 闭环；
- merge master 与重验证——归 qualify / admit 闭环（见 proposal「Impact」）。
