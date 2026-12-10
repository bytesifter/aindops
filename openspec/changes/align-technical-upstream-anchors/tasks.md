# Tasks

## 1. shared-engine 上游锚（F-194 ①）

- [x] 1.1 核对：`system-model.md` §7 现行标题 = 「mode / contract / 承载形态」，§3 明定「载体」不含引擎脚本 / 声明面 / 规范 / 契约
- [x] 1.2 实现：`docs/technical/shared-engine/README.md` 上游锚改为「§7「mode / contract / 承载形态」（引擎属「机制部分」的承载形态，[禁止] 称其为「载体」）、§5「对象登记」」

## 2. norm-ownership 上游锚（F-194 ②）

- [x] 2.1 实现：`docs/technical/norm-ownership/README.md` 上游锚改为「§2「坐标系」；四层演化见 `compatibility.md` §7「版本策略」（规范层模型 3.x 迁移）」

## 3. 页脚与回归

- [x] 3.1 实现：两文件页脚「最后更新」刷至 2026-12-10（版本保持 1.3.0）
- [x] 3.2 回归：`check_docs.py .` → OK；`check_bom_free` 0 处
- [x] 3.3 文档影响分析：改动全在 `docs/technical/`，无代码 / skill / norms 改动；无下游迁移
