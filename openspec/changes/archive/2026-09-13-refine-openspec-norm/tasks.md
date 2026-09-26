## 1. AGENTS-openspec 去越位

- [x] 1.1 `AGENTS-openspec.md` §一 改为纯指针：删除对 tasks.md 规则的重述，仅指向 `./AGENTS-project.md` §6.1；验证：§一 不再出现「以功能点为单位，按 TDD 循环顺序排列任务」等规则正文复述
- [x] 1.2 `AGENTS-openspec.md` §四 去固化：删除 skill 名表与固定 CLI 命令枚举，改为「以 openspec 自带 skills / `openspec --help` 为准，本仓库不固化」；验证：§四 不再出现 `openspec-*-change` 等 skill 名枚举与命令清单，含「以…自带…为准」

## 2. 平台注就地补全（R4）

- [x] 2.1 为 `AGENTS-feishu.md` §三 与 `AGENTS-project.md` §4.4 的 ```bash 块各补平台注；验证：```bash 块数（9）与平台注数（9）一致
- [x] 2.2 复核既有 7 处样板注措辞与新增 2 处一致；验证：全仓库 `Unix shell（bash）` 注为同一句

## 3. 验收

- [x] 3.1 运行 `bash .githooks/check-spec-consistency.sh` 与 `bash .githooks/test-check-spec-consistency.sh`；验证：脚本 OK、测试全部 PASS
- [x] 3.2 复核无残留：验证：`AGENTS-openspec.md` 无 skill 名枚举、`AGENTS.md` 路由表与加载仍正常
