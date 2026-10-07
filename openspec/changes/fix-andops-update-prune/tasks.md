# Tasks

## 1. CLI 清理逻辑递归化

- [x] 1.1 改 `cli/src/opencode.ts` 的 `pruneStale`：对受管顶层名（`and-*/` 与 `_shared/`）做**递归**比对，把目标侧独有的文件与目录收集为 stale；收集后统一确认、删除，并自底向上清理清空后的父目录。验证：源码含递归比对函数，且受管顶层名之外的条目不被收集。
- [x] 1.2 同文件 `copyDir` 与递归清理均跳过 `__pycache__` 目录与 `*.pyc`。验证：源码可见两处排除判据。
- [x] 1.3 保留确认门禁：无 `--yes` 时先列出将删项请求确认，未确认不删。验证：删除分支仍由 `confirm(...)` 包裹。

## 2. 模板与源仓声明面去悬空指针

- [x] 2.1 删 `cli/templates/andops.yaml.template` 中"契约见 …deploy-contract.md"整句。验证：`grep -r deploy-contract cli/templates/` 无命中。
- [x] 2.2 删源仓 `.opencode/andops.yaml` 中同一句注释。验证：`grep deploy-contract .opencode/andops.yaml` 无命中。

## 3. 重编与入库

- [x] 3.1 在 `cli/` 执行 `npm run build` 重编，提交 `cli/dist/*`。验证：`git status` 显示 dist 随 src 变更；`node cli/bin/and.js --help` 正常输出版本 / 用法。

## 4. 端到端验证（E2E 夹具）

- [x] 4.1 造临时假 repo（含 `cli/templates/AGENTS.md.template` + `skills/_shared/...` + `skills/and-x/SKILL.md`），`and init` 部署到临时目标。验证：目标 `.opencode/skills/` 出现全部副本。
- [x] 4.2 删源侧 `_shared/` 内一个文件后执行 `and update --yes`。验证：目标副本中该文件消失（对应 Scenario「清理 _shared 内已退役文件」）。
- [x] 4.3 在目标预置 `openspec-*` 兄弟目录后 update。验证：这些命名空间外目录无损（对应 Scenario「不触碰命名空间外文件」）。

## 5. 集成检查

- [x] 5.1 `openspec validate fix-andops-update-prune` 通过（退出码 0）。验证：命令输出无 error。
