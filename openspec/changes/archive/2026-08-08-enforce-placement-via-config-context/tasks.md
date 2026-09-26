## 1. 规范文档迁移（文档更新）

- [x] 1.1 文档更新：AGENTS-openspec.md §二 archive 阶段检查对象由 `openspec/project.md` 改为 `openspec/config.yaml` 的 `context` 字段
- [x] 1.2 文档更新：AGENTS-openspec.md §二 propose 阶段新增存在性门禁行--`context` 缺目录结构描述则阻止 propose 完成
- [x] 1.3 文档更新：AGENTS-openspec.md 新增「项目配置要求与模板」节，提供 config.yaml 模板（含 `context` 目录结构占位符 + 可选 `operations.apply.guidance`，不含任何具体目录名）
- [x] 1.4 文档更新：AGENTS-project.md §6.2 归档一致性检查行对象同步改为 `openspec/config.yaml` 的 `context`
- [x] 1.5 文档更新：删除规范中所有 `openspec/project.md` 模板与作为权威源的引用（含 §6.2 既有 project.md 一致性行）
- [x] 1.6 文档更新：新增迁移说明--已有 `openspec/project.md` 的项目将有用内容迁至 `config.yaml` 的 `context` 后删除该文件

## 2. 规范自一致性校验（TDD：测试先行）

- [x] 2.1 编写测试：定义校验脚本须捕获的违规--`AGENTS-*.md` 以 `openspec/project.md` 为权威源、config.yaml 模板节缺失；测试断言脚本对违规样本非零退出、对当前规范零退出，测试直接写入 `tests/`
  > 实施注记：`tests/` 被 `.gitignore` 与 pre-commit 白名单拒绝，测试改放 `.githooks/test-check-spec-consistency.sh`
- [x] 2.2 实现代码：实现规范自一致性校验脚本，扫描 `AGENTS-*.md` 确认不以 `openspec/project.md` 为权威源、config.yaml 模板节存在
  > 脚本位于 `.githooks/check-spec-consistency.sh`
- [x] 2.3 运行测试：执行 2.1 测试，确认脚本对当前规范文件通过（exit 0）

## 3. 验证与收尾

- [x] 3.1 测试：运行 `openspec validate enforce-placement-via-config-context --strict` 确认变更产物合法
- [x] 3.2 文档更新：检查 AGENTS.md 路由表及相关文件是否残留 `openspec/project.md` 引用并清理
  > 复查结果：仅剩 2 处合法引用（AGENTS-openspec.md §三引言「取代已废弃的 project.md」、§3.3 迁移说明），均为遗留/迁移语境，非权威源
