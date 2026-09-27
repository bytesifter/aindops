# Tasks

## 1. CLI 包骨架

- [x] 1.1 创建 `cli/` 目录：`package.json`（name=`@andops/cli`、bin=`and`、TypeScript 配置）、`tsconfig.json`、`src/index.ts` 入口；验证：`npm run build` 产出可执行入口，`node bin/and.js --help` 输出命令列表
- [x] 1.2 实现命令分发（commander 或手写解析）：`and install <target>`、`and update`、`and --help`；验证：`node bin/and.js install /tmp/x` 能识别参数，缺目标时报错提示

## 2. 部署能力

- [x] 2.1 实现 AGENTS.md 拷贝：`and install <target>` 将仓库根 `AGENTS.md` 拷到 `<target>/AGENTS.md`；目标已有时提示确认覆盖，拒绝则跳过并继续；验证：对含/不含既有 AGENTS.md 的测试目录分别执行，核对拷贝与保留行为
- [x] 2.2 实现 command 生成与部署：内置 skill 注册清单（首项 `and-worktree-manage`），从 `cli/templates/command.md` 生成 `and-worktree-manage.md` 写入 opencode 全局 commands 目录；command 内容含 description 与"加载对应 skill 执行"指令；验证：生成的 command 文件存在、内容含 `and-worktree-manage` 引用、frontmatter 合法
- [x] 2.3 实现 skills 数组配置：读取 `~/.config/opencode/opencode.json(c)`，检查顶层 `skills` 数组含 AndOps 仓库 `skills/` 路径（默认 `D:/code/myagents.md/skills`，`--repo` 可覆盖）；含则跳过、不含则追加写回（保注释，备份原文件）；验证：对含/不含的配置各跑一次，核对无重复追加、注释保留、备份生成

## 3. update 与扩展预留

- [x] 3.1 实现 `and update`：重跑部署逻辑（拷贝最新 AGENTS.md 经确认、重新生成 command、校验 skills 数组），报告变更项；验证：修改模板/AGENTS.md 后执行 update，核对覆盖生效且其余文件不动
- [x] 3.2 实现 target 适配器接口：命令接受 `--target <agent>` 默认 `opencode`；非 opencode 目标报"暂不支持"；验证：`--target claude-code` 输出明确不支持提示，`--target opencode` 正常执行

## 4. 集成验证

- [x] 4.1 端到端：`and install` 到临时目标项目，验证 AGENTS.md 拷贝、command 文件、skills 数组三项全部落地；`/and-worktree-manage` 在新 opencode 会话可触发并加载 skill；验证：临时项目与全局配置状态符合预期
- [x] 4.2 幂等与回滚：连续两次 `and install` 不重复追加 skills 数组；`and update` 后删除 command/恢复 AGENTS.md 备份可还原；验证：配置无重复、还原后状态等于安装前
- [x] 4.3 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/andops-cli/spec.md` 存在且 `openspec validate --all` 通过
