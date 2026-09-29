# Tasks

## 1. AGENTS.md §六.8 扩写：规范准入三问

- [x] 1.1 扩写 `AGENTS.md` §六.8，在「规范准入」原则下新增三问判据（Q1 归属 / Q2 注入 / Q3 引用），并验证：`grep "规范准入三问" AGENTS.md` 命中，且 §六 编号（1-10）未被破坏
- [x] 1.2 更新 `AGENTS.md` 版本号 4.1 → 4.2 与「最后更新」为当日，并验证文件尾部元数据字段存在且无重复行

## 2. AGENTS-language.md §7 边界修正

- [x] 2.1 修正 `AGENTS-language.md` §7 引言「项目可在其 spec 中扩展项目特有的对照表」为「项目特有对照表由项目在 `openspec/config.yaml` context 中定义」，并验证：grep 确认原句消失、新句存在
- [x] 2.2 更新 `AGENTS-language.md` 版本号 1.2 → 1.3 与「最后更新」，并验证尾部元数据字段存在

## 3. AGENTS-project.md §5.3 分支管理引用化

- [x] 3.1 按 Q3 拆分 §5.3：GitHub Flow / semver 正文替换为一行引用 + 链接，保留全部团队增量（kebab-case 动词短语、worktree 承载、合并即回收、禁直接提交 master、禁旧版本线、一 feature 一 merge 节点、失败快速恢复），并验证：grep §5.3 段内无「时刻保持可部署」「semver」官方正文残留，团队增量 5 条全部保留
- [x] 3.2 更新 `AGENTS-project.md` 版本号 4.2 → 4.3 与「最后更新」，并验证尾部元数据字段存在

## 4. AndOps 自身 context 补填

- [x] 4.1 补填 `openspec/config.yaml` context（目录结构 / 放置规则 / 禁止区，按 design D5 内容），并验证：`openspec context --json` 输出含 norms/skills/cli/docs/articles 等顶层目录描述
- [x] 4.2 验证 context 字段为合法 YAML 字符串且不超过 51200 字节（`openspec context --json` 无解析错误）

## 5. 集成验证

- [x] 5.1 运行 `openspec validate --all` 确认全绿（无 spec 缺口、无格式错误）
- [x] 5.2 全量 grep 确认 `norms/` 内无指向被删除/改写内容的失效引用（旧 §5.3 复述正文、语言 §7 原句）
- [x] 5.3 运行 `and-norm-audit` 对改动后规范体系抽查通过（八维度，重点关注「边界与重复」「内部一致性」「可执行性」「元数据」）
