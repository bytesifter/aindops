# Tasks

## 1. 参数与校验改造

- [x] 1.1 修改 `cli/src/index.ts`：删除硬编码 `REPO_DEFAULT`，`--repo` 缺省时读 `process.env.ANDOPS_REPO`，两者皆缺则报错要求提供；验证：不传 `--repo` 且无 `ANDOPS_REPO` 时报错，设 `ANDOPS_REPO` 后可用
- [x] 1.2 增加源仓库防护：install/update 部署前比较 `path.resolve(targetDir)` 与 `path.resolve(repoRoot)`，相等则报错"这是 AndOps 源仓库，无需 install"并停止；验证：在 AndOps 源仓库内跑 install 被拒绝、不写任何文件
- [x] 1.3 增加目标目录有效性校验：当前目录不存在/非目录/不可写时报错停止；验证：对不存在或只读目录跑 install 报错
- [x] 1.4 增加 repo 可信度校验：repoRoot 须含 `cli/templates/AGENTS.md.template`，否则报错"不是有效的 AndOps 仓库"；验证：对无模板的路径跑 install 被拒绝

## 2. 写操作安全

- [x] 2.1 增加写操作确认门禁：无 `--yes` 时 AGENTS.md 生成、skills 配置改写前请求确认，未确认不执行；`--yes` 跳过；验证：无 `--yes` 时写前停等确认，`--yes` 时直接执行
- [x] 2.2 增加 skills 写后验证：skills 写入后解析配置验证合法，失败则从备份回滚并报错；验证：构造损坏写入场景核对回滚与报错

## 3. 文档与验证

- [x] 3.1 更新 `cli/README.md`：`ANDOPS_REPO` 环境变量说明、源仓库防护、确认门禁、`--yes` 用法；验证：README 覆盖新行为
- [x] 3.2 回归验证 C1-C7（已有中断/生成指针/command/skills 幂等/update/target/help）在新安全校验下仍通过；验证：全部 case 通过，无回归
- [x] 3.3 `openspec validate --all` 通过；验证：validate 全绿
- [x] 3.4 归档本 change 并同步主 spec：`openspec archive` 后确认 `openspec/specs/andops-cli/spec.md` 含安全需求且 `openspec validate --all` 通过；验证：主 spec 更新、validate 全绿
