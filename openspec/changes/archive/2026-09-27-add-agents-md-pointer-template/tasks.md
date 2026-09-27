# Tasks

## 1. 模板与代码改造

- [x] 1.1 新增 `cli/templates/AGENTS.md.template`：含 `{{PROJECT_NAME}}`、`{{ANDOPS_REPO}}` 占位符（参照 myagent 指针形态）；验证：模板文件存在、占位符清晰
- [x] 1.2 重写 `cli/src/opencode.ts` 的 `copyAgentsMd`：读模板 → 替换 `{{PROJECT_NAME}}`（targetDir basename）与 `{{ANDOPS_REPO}}`（repoRoot）→ 写目标 AGENTS.md；模板缺失报错停止；验证：对测试目录执行生成指针、无残留占位符
- [x] 1.3 在 `copyAgentsMd` 增加"目标已有 AGENTS.md 中断"：存在则报错提示人工处理，不覆盖不询问；验证：目标已有 AGENTS.md 时该步骤中断且文件未变
- [x] 1.4 修改 `cli/src/index.ts`：install 移除 `<target>` 位置参数，目标取 `process.cwd()`；`--repo` 保留；验证：`cd 测试目录 && and install --repo ...` 作用于当前目录，旧用法报参数错误

## 2. 文档

- [x] 2.1 新增 `cli/README.md`：安装（npm link / npm i -g）、使用（cd 目标 + and install --repo、and update）、AGENTS.md 指针说明、模板自定义、已有 AGENTS.md 中断提示；验证：文档覆盖安装/使用/注意三节且命令可照抄执行
- [x] 2.2 根 `README.md` 补"快速开始"节（可选）：指向 cli/README.md 的安装与使用；验证：根 README 含快速开始指针

## 3. 验证与归档

- [x] 3.1 端到端：`cd 空项目 && and install --repo D:/code/myagents.md` 生成指针 AGENTS.md（含实际路径、无占位符残留）；已有 AGENTS.md 时中断；验证：两场景行为符合预期
- [x] 3.2 `openspec validate --all` 通过（spec delta 合法）；验证：validate 全绿
- [x] 3.3 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/andops-cli/spec.md` 含新需求且 `openspec validate --all` 通过；验证：主 spec 更新、validate 全绿
