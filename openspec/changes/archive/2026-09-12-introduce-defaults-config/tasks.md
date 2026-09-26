## 1. 新增默认值配置

- [x] 1.1 创建 `agents-defaults.yaml`（仓库根）：`toolchain` 取各语言最新稳定版（go/java/typescript/python/bun/node，apply 时核实官方发布），`layout` 给各类型默认目录结构，验证：YAML 可解析且含 `toolchain`、`layout`
- [x] 1.2 在 `AGENTS.md` 登记默认值配置（说明「默认值见 `./agents-defaults.yaml`」的引用位置），验证：`AGENTS.md` 含该引用

## 2. 规范去内联工具版本号

- [x] 2.1 `AGENTS-go.md:99-100` 删除「必须 Go 1.21 及以上」「go 指令 >=1.21」，改为「语言版本见 `./agents-defaults.yaml`，以项目 `go.mod` 为准」，验证：`AGENTS-go.md` 不再内联具体 Go 版本
- [x] 2.2 `AGENTS-java.md:182` 删除「使用 Java 11+ 语法」，改为版本引用配置，验证：与 `record`（Java 16+）不再矛盾
- [x] 2.3 `AGENTS-ts.md:57-58` 删除「必须 TypeScript 5.0 及以上 / devDependencies >=5.0」，改为引用配置，验证：不再内联 TS 版本
- [x] 2.4 `AGENTS-python.md:68-69` 删除「必须 Python 3.10 及以上 / requires-python >=3.10」，改为引用配置，验证：不再内联 Python 版本

## 3. 目录结构默认化 + 修 ts 内部矛盾

- [x] 3.1 `AGENTS-ts.md:11` 与 `:27` 统一为「默认结构见 `./agents-defaults.yaml`；可按功能组织子目录」，验证：同文件不再一处说扁平、一处说可嵌套
- [x] 3.2 `AGENTS-ts-vue.md §2.1` 改为「Vue 在默认结构基础上按框架特征组织（功能自治）」，验证：父说扁平、子说嵌套的冲突消失
- [x] 3.3 `AGENTS-python.md:11`「强制 src-layout，禁止 flat-layout」改为「默认 src-layout（见配置）」，验证：结构为默认而非唯一
- [x] 3.4 `AGENTS-go.md`/`AGENTS-java.md` 的「标准项目结构」标注为默认、项目可调整，验证：不再表述为「所有项目统一」

## 4. 仓库白名单放行

- [x] 4.1 `.gitignore` 增加放行 `agents-defaults.yaml`，验证：`git check-ignore agents-defaults.yaml` 不再忽略
- [x] 4.2 `.githooks/pre-commit` 的 `ALLOWED_PATTERNS` 增加 `agents-defaults.yaml`，验证：预提交白名单校验放行该文件

## 5. 校验与收尾

- [x] 5.1 运行 `openspec validate introduce-defaults-config --strict`，验证：无 ERROR
- [x] 5.2 运行 `.githooks/check-spec-consistency.sh` 与 `test-check-spec-consistency.sh`，验证：分别输出 `OK` 与 `3 通过`
- [x] 5.3 扫描术语，验证：`AGENTS-go.md`/`AGENTS-java.md`/`AGENTS-ts.md`/`AGENTS-python.md` 正文不再出现内联工具版本号（Go 1.x / Java 1x / TS 5.x / Python 3.x）
