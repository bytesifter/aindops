# Tasks

## 1. F-148 复核与页脚校正

- [x] 1.1 复核：`norms/core/AGENTS-skill.md` 的「14 / 16 / 17」计数示例已由后续 change 删除，`docs/reference/mode-matrix.md:5` 的 29 是唯一投影——示例子项已消解，不改正文
- [x] 1.2 实现：`docs/reference/mode-matrix.md` / `docs/reference/skill-map.md` 页脚「最后更新」校正为最后内容变更日 2026-12-09

## 2. F-198 页脚版本与日期

- [x] 2.1 实现：`docs/reference/contracts/norm-ownership.md` / `contracts/README.md` / `docs/technical/norm-ownership/README.md` / `docs/user-guide/project-owner.md` / `docs/getting-started/installation.md` / `docs/reference/norm-map.md` 页脚「版本」统一为产品版本 1.3.0
- [x] 2.2 实现：上述 6 文件页脚「最后更新」校正为最后内容变更日（2026-11-30 / 2026-12-09）

## 3. 示例路径与回归

- [x] 3.1 实现：`docs/getting-started/installation.md` 2 处、`quick-start.md` 1 处个人绝对路径 `D:/code/andops` 改 `<AINDops 仓库路径>`
- [x] 3.2 回归：`docs/**` 检索 `D:/code/andops` 0 命中；`check_bom_free` 0 处
- [x] 3.3 文档影响分析：改动全在 `docs/` 内，不触发其他文档映射；无代码 / skill / norms 改动
