## 1. 结构进配置

- [x] 1.1 `agents-defaults.yaml` 增 `layout.docs`（docs/ 与 articles/ 结构）、`layout.notebook`、`layout.monorepo`，验证：YAML 可解析且三个 layout 存在
- [x] 1.2 `AGENTS-docs.md` §1.2 删除目录树，改指针 `./agents-defaults.yaml` 的 `layout.docs`；保留「docs/ 与 getting-started/ 无条件必建、其余按有无决定」的模态与架构类型枚举，验证：文件内无目录树、模态规则仍在
- [x] 1.3 `AGENTS-notebook.md` §2.1 删除目录树，改指针 `layout.notebook`；保留根目录 / 主题一层 / `articles/` / `temp/` 等规则，验证：文件内无目录树、规则仍在
- [x] 1.4 `AGENTS-project.md` §4.3 删除 monorepo 目录树，改指针 `layout.monorepo`；保留 services/apps/workers/packages 的说明，验证：文件内无 monorepo 树、说明仍在

## 2. ts 命令表合并

- [x] 2.1 `AGENTS-ts.md` 将 §4.2「命令规范」与 §4.6「命令对比表」合并为一张命令表（取并集、保留"正确/错误命令"列），验证：文件内仅剩一张命令表

## 3. notebook 与 go 小修

- [x] 3.1 `AGENTS-notebook.md` 根目录规则加例外「（`README.md` 目录索引除外）」，验证：树与规则不再矛盾
- [x] 3.2 `AGENTS-go.md` §一 改为「禁止使用第三方**构建**工具；**静态检查**可用 `golangci-lint`」，验证：与 §4.2 推荐不冲突、语义清楚

## 4. 校验与收尾

- [x] 4.1 运行 `openspec validate close-norm-residuals --strict`，验证：无 ERROR
- [x] 4.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别 `OK` 与全部通过
- [x] 4.3 用 `audit-norms` 复跑，验证：③ 的 3 项、④ 的 1 项、⑤ 的 1 项均已消除（③c 除外，已记录为层叠不动）
