# Tasks

> **状态：已关闭（2026-10-05）。**
> 本 change 实质内容（`norms/AGENTS-openspec.md` §一 边界总纲 + 旧小节顺延）已随 commit `453d2e0` 落地；
> 另 2 项（2.1 §六.9 指针、3.3 孤儿核验）判定不再执行，按「已关闭·废弃」记录——checkbox 语义为**关闭**，不代表已做完。
> 本条已无继续价值，保留作历史记录。

## 1. AGENTS-openspec.md 新增边界总纲 §一

- [x] 1.1 在 `norms/AGENTS-openspec.md` 开头插入「openspec 与规范体系的边界」作为新的 §一，五条正文（引擎 vs 规则层 / 成果物 vs 加工工具 / skip_specs 边界 / 关系继承 / 自指闭环），模态对齐 §六.3；验证文件首节为 §一 边界总纲且五条齐全（grep 可命中五条关键词）
- [x] 1.2 原 §一 tasks 组织规则顺延为 §二、§二 钩子→§三、§三 配置→§四、§四 工具用法→§五、§五 worktree→§六，并同步更新文件内交叉引用（原 §3.1/§3.2/§3.3 → 新 §4.1/§4.2/§4.3，原 §五 → 新 §六）；验证 grep 无残留旧小节号引用
- [x] 1.3 校验 `AGENTS.md` §二 触发层对 `AGENTS-openspec.md` 的引用为文件级（不受小节号影响），确认无需修改

## 2. AGENTS.md §六.9 补指针

- [x] ~~2.1 `AGENTS.md` §六.9 末尾补一句：openspec 与规范体系的完整边界（引擎 vs 规则层 / 成果物 vs 加工工具 / 关系继承 / 自指闭环）见 `./norms/AGENTS-openspec.md` §一；验证 §六.9 含该指针且未扩写正文（保持指针式）~~ **（废弃·未执行）** 本 change 无价值收尾，§六.9 维持现状。

## 3. 元数据与整体校验

- [x] 3.1 更新 `norms/AGENTS-openspec.md` 尾部元数据：「最后更新」2026-09-30、「版本」2.7→2.8；`AGENTS.md` 尾部「版本」4.4→4.5（对齐 §六.2），验证两文件字段已更新且无重复行
- [x] 3.2 运行 `openspec validate add-openspec-boundary-norms --strict`，验证：无 ERROR（skip_specs 声明生效，不要求 spec delta）
- [x] ~~3.3 全局 grep 确认边界表述无「孤儿」：`AGENTS-openspec.md` §一 有正文、`AGENTS.md` §六.9 有指针、无其他文件复述同一主题正文（§六.7），验证 grep 命中预期位置~~ **（废弃·未执行，依赖 2.1）**
