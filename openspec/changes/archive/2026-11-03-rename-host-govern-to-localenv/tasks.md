# Tasks

## 1. skill 包改名（四面之一）

- [x] 1.1 用 `git mv skills/and-host-govern skills/and-localenv-govern` 完成目录改名；验证旧目录不存在、新目录文件数为 27（`SKILL.md` 1 + `locations/` 2 + `references/` 2 + `scripts/` 10 + `tests/` 12）
- [x] 1.2 改 `SKILL.md` frontmatter 的 `name` 为 `and-localenv-govern`；验证 frontmatter `name` 与目录名一致（`check_skill_contracts.py` I1 第 1 面）
- [x] 1.3 改标题与正文首段：标题带「（仅本仓 · agent 开发环境 · agent 独跑 · 机制闭集 · 自进化）」，首段明写 `metadata.distribute: false` 与「仅 andops 安装 / 使用」；验证首段含「仅本仓」字样且 `metadata.distribute: false` 保持
- [x] 1.4 替换包内全部旧名字面量：3 个产物 schema（`result/1` / `ledger/1` / `suggestions/1`）、`skills.and-host-govern` 声明路径、`@component: and-host-govern/...` 注释；验证 `skills/` 下 `and-host-govern` 零命中

## 2. 产物 schema 双向兼容

- [x] 2.1 写入侧改新标识（`scripts/lib/report.ps1` 的 ledger / suggestions、`scripts/host-govern.ps1` 的 result）；验证 `tests/artifacts.test.ps1` 断言写入产出 `and-localenv-govern/*` 并通过
- [x] 2.2 读取侧接受旧标识（`Read-HostCleanLedger` 及历史读入点），旧行标注 legacy 且不回写；验证以 `dev-notes/host/LAPTOP-54A5IK37/ledger.jsonl` 的副本喂入时可正常读取全部 16 行
- [x] 2.3 `tests/artifacts.test.ps1` 增「旧 schema 行可读 + 新 schema 行写入」两条用例；验证该文件全绿

## 3. 声明面与装配面

- [x] 3.1 `.opencode/andops.yaml` 的 `skills.and-host-govern` 段改名 `skills.and-localenv-govern`；验证以 `profile=report-only` 跑一次后产物 `warnings` 不含「未声明」
- [x] 3.2 `scripts/lib/config.ps1` 对已退役键 `skills.and-host-govern` 追加显式 warning（不静默忽略、不做双写）；验证 `tests/config.test.ps1` 新增该用例并通过
- [x] 3.3 再生装配面三件（`and update` 在 linked worktree 结构性不可用，改由本地镜像 + 手工再生落地）：`python skills/_shared/local_copy_sync.py` 生成 `.opencode/skills/and-localenv-govern/`（27 文件，旧副本目录随镜像收缩消失）；按 `cli/templates/command.md` 渲染 `.opencode/commands/and-localenv-govern.md` 并删旧命令文件；`.opencode/.andops-manifest.json` 两处数组改名；验证四面齐全（`check_skill_contracts.py` I1 零命中）、`check_skill_copy_sync.py` 零不一致、旧命令文件与旧副本目录已消失。merge 后由主工作树 `and update` 权威再生（见 Workflow follow-up）

## 4. 规范

- [x] 4.1 `norms/AGENTS-skill.md` §二 补复合对象判据（限定词 + 对象、无连字符两段连写、禁止三段以上、禁止以复合对象规避分层设计）；验证 `skills/_shared/tests/check_norms.py` 全绿
- [x] 4.2 `norms/retired-names.yaml` 增加 `old: and-host-govern` → `new: and-localenv-govern`、`since: 2026-11-02`；验证 `check_skill_contracts.py` 的 I2 旧名检查零命中

## 5. 文档

- [x] 5.1 同步四处文档：根 `README.md`、`docs/architecture/business.md` §3、`docs/technical/skill-system/entry-matrix.md`、`docs/user-guide/ops-skills-manual.md`；验证四处均含 `and-localenv-govern` 且不含旧名
- [x] 5.2 更新守卫测试硬断言：`tests/docs-consistency.test.ps1`（D2–D5，另修 D5 旧名两代拼装与 D6 失效 spec 路径）、`tests/integration.test.ps1`（schema 断言）、`tests/_testlib.ps1`（临时目录前缀）；验证 `tests/docs-consistency.test.ps1`（27/0）与 `tests/integration.test.ps1`（95/0）全绿

## 6. 退役误建 spec 目录

- [x] 6.1 逐条核对 `openspec/specs/and-host-govern/spec.md` 的 25 条 requirement 是否已被 `skills/and-localenv-govern/references/cleanup-standards.md` / `migration-standards.md` 承载，缺口先补进 `references/`；验证每条 requirement 都能指到 `references/` 的具体 §锚，无法指认的条目数为 0（映射见 `spec-coverage.md`；补 1 处缺口：`cleanup-standards.md` §一「触发方式」）
- [x] 6.2 删除 `openspec/specs/and-host-govern/`；验证 `openspec list --specs` 返回空清单且 `openspec validate` 全绿

## 7. 集成验证

- [x] 7.1 跑 `skills/and-localenv-govern/tests/` 下 10 份 `*.test.ps1`；验证全绿（80 + 79 + 90 + 61 + 27 + 95 + 61 + 13 + 32 + 82 = 620 断言，失败 0）
- [x] 7.2 跑 `skills/_shared/tests/check_skill_contracts.py` 与 `check_skill_residue.py`；验证零命中（另 `check_skill_copy_sync.py` 0 处不一致）
- [x] 7.3 以 `profile=report-only` 实跑一次 `clean`；验证产物落在 `dev-notes/host/<hostname>/`、ledger 追加行 schema 为 `and-localenv-govern/ledger/1`，且历史 16 行仍可读（实测 18 行 = 16 legacy + 2 新标识）
- [x] 7.4 `openspec validate rename-host-govern-to-localenv --strict`；验证通过

## Workflow follow-up

- merge 与归档之后再跑一次旧名终检（四面 + `retired-names`）：被忽略产物占住的空壳目录只在长期 worktree 出现，干净 feature worktree 结构性地看不见。
- 归档本 change。
