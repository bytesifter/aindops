# Tasks

## 1. 源与台账（28 skill）

- [x] 1.1 `git mv` 28 个 `skills/and-*` → `skills/aind-*`；同步 `SKILL.md` frontmatter `name` 与 description；逐 skill 提升 `version`（x.y 修订号）。验证：`skills/` 下 28 个 `aind-*` 目录、0 个 `and-*` 目录；`check_skill_contracts.py` 0 命中
- [x] 1.2 `retired-names.yaml` 新增 28 条 `and-* → aind-*`（`since: 2026-11-30`），兼容测试夹具 / 旧前缀兼容代码进 `allow` 并带 reason。验证：台账 28 条可解析；`check_skill_contracts.py` 的 retired 扫描对活跃面旧名报红、对 allow 不报
- [x] 1.3 活跃面引用 sweep：docs / norms / skills（SKILL + references + templates）/ cli / deploy / 根 AGENTS.md 中 `and-*` → `aind-*`；只替换技能名与命令语境，不扫普通英文 `and`。验证：`rg 'and-[a-z]'` 在活跃面（排除 `.dsh` / 历史面 / 测试夹具）零命中；`check_docs.py` 绿
- [x] 1.4 `norms/core/AGENTS-skill.md` 命名规则改为 `aind-<对象>-<动作>`，并更新示例 / 分发 / 空壳守卫 / mode 表的 `and-*` 措辞；`norms/core/retired-names.yaml` 扫描范围注释改 `aindops.yaml`。验证：`check_norms.py` errors=0；`check_skill_contracts.py` 0 命中
- [x] 1.5 `docs/reference/skill-map.md` / `mode-matrix.md` / `docs/architecture/system-model.md` §9 / `AGENTS.md` §2.3 / `openspec/config.yaml` context 的「28 个 and-*」名单与计数改 `aind-*`。验证：`check_norms.py` 的 skill 计数断言绿（声明计数 = 28）；`check_docs.py` 绿

## 2. CLI 命令与文件面

- [x] 2.1 CLI bin `and` → `aind`：`cli/package.json` bin、`bin/and.js` → `bin/aind.js`、`cli/test/helpers.mjs` `BIN`、help / usage / 示例中的 `and <verb>` 改 `aind`。验证：`npm run build` 成功；`node bin/aind.js --version` 输出；`cli npm test` 全绿
- [x] 2.2 CLI 技能前缀兼容：`listSourceSkills` / `listDistributableSkills` / 命令清理 / 受管子面 / `commandIdFromFile` 同时识别 `aind-`（新）与 `and-`（旧，迁移窗口）；manifest `skills` 清单写新名。验证：新增「旧 `and-*` 目录 + 新 `aind-*` 源」迁移用例；`cli npm test` 全绿
- [x] 2.3 `.andops-manifest.json` → `.aindops-manifest.json`：`cli/src/hosts.ts` `manifestFile`、`projectManifestPath` / `manifestHostDir` 读旧写新一版；测试与 `cli/README` 更新。验证：`manifest.test.mjs` / `targets.test.mjs` 新名用例；旧 manifest 读兼容用例；`cli npm test` 全绿
- [x] 2.4 `aind upgrade` 一次性命令：`cli/src/commands.ts` 新增 `upgrade`（`--dry-run` / `--all` / `--project` / `--home` / `--repo` / `--yes`）；逐项目备份到 `~/.aindops/backup/<ts>/`、改声明 / 清单 / 技能目录 / 命令文件、删除 `.andops-norms.json` 与旧目录、守恒计数、迁移报告、幂等；`args.ts` help 同步。验证：`aind upgrade --dry-run --all` 在临时项目零写入；`--yes` 后无旧名文件（备份除外）；二次执行 `already-migrated`
- [x] 2.5 `aind upgrade` 的一次性退役：`args.ts` / `commands.ts` 的帮助与分支按「下一版移除」设计（命令内部标记 one-shot / deprecated）；文档注明下一版删除。验证：`aind --help` 列出 upgrade；文档含退役说明
- [x] 2.6 本仓 `.dsh` 生成面：`local_copy_sync` / `and update` 重生成 `aind-*` 副本；删除旧 `and-*` 目录；`.dsh/.andops-manifest.json` 迁移为 `.aindops-manifest.json`（skills 清单新名）；`.dsh/andops.yaml` 已是 `aindops.yaml` 则保留。验证：`check_skill_copy_sync.py` 0 不一致；`.dsh/skills` 无 `and-*`；manifest skills 为 28 个 `aind-*`

## 3. 目标项目迁移

- [x] 3.1 安装新 CLI 前置：本机 `npm i -g @aindops/cli`（或本仓 `npm link`）后 `aind --version` 可用；旧 `@andops/cli` 保留用于回退，迁移后卸载。验证：`aind` 可执行；旧 `and` 版本可查（若仍在）
- [x] 3.2 `aind upgrade --dry-run --all` 盘点五个目标仓（myagent / myllm-example / mynewapi / myknowledge / myAiInfra / worknotebook / opencode-plan-mate / ops-tools）的旧声明 / 清单 / norms 台账 / 技能目录 / 命令文件。验证：dry-run 报告逐项目列出旧项与备份路径，零写入
- [x] 3.3 `aind upgrade --all --yes` 执行；逐项目核验：`aindops.yaml` / `.aindops-manifest.json` 存在、旧 `.andops*` 删除（备份除外）、`skills/aind-*` 28 个、旧命令删除、`aind list` 正常。验证：报告全绿；抽两个项目 `aind update --dry-run` 无旧名
- [x] 3.4 旧 `.andops-norms.json` / `norms/business` / `norms/defaults` 残留：按 `planNormMigration` 已迁移项删除，未迁移项保留并报告；`~/.andops` 旧根删除（备份）。验证：目标项目无 `.andops-norms.json`；`~/.aindops/backup` 有备份；`aind list` 正常
- [x] 3.5 旧 `and ...` 调用点报告：扫描目标项目 md / sh / ps1 / js / yml 中 `and init|update|list|forget`，逐项目列清单交各仓 follow-up；不替改业务脚本。验证：报告含文件:行清单；本仓脚本自身（若有）同步改 `aind`

## 4. 守卫与收口

- [x] 4.1 更新 checker：`check_skill_contracts`（scanned prefix / 4 个收口常量 / glob / 示例）、`check_skill_residue`、`check_skill_copy_sync`、`check_norms` 计数、`check_skill_self_ref`、`localenv docs-consistency`、`local_copy_sync` 全部 `aind-`。验证：各 checker 绿；旧名残留守卫对活跃面报红、对历史面/夹具不报
- [x] 4.2 CLI / deploy / 注释 / 文档中的 `and <verb>` 命令语境全量改 `aind`（只替换命令，不扫普通英文 and）；`cli/README` / `README` / `docs/user-guide` / `docs/getting-started` / `docs/architecture` 同步。验证：`rg '\\band (init|update|list|forget|--version)'` 活跃面零命中；`check_docs` 绿
- [x] 4.3 `cli npm test`（122 例 + 新 upgrade / 旧前缀 / manifest 迁移用例）全绿；`check_norms` / `check_skill_contracts` / `check_core_snapshot` / `check_skill_copy_sync` / `check_docs` / `check_bom_free` / `check_stray_files` / `check_declaration_keys` / `check_declaration_uniqueness` / `check_report_schema --type qualify` 全绿。验证：全量留痕（unit 层证据）
- [x] 4.4 迭代三件套与证据：`dev-notes/feature/<本轮迭代>/` 的 requirements / design / test-plan 起草（test-stances 按层表态）；升级报告 / 迁移备份 / 守恒计数落 `test-reports/`。验证：`docs_triad` 门禁 ok
- [ ] 4.5 提交与推送：按仓内收口规范提交，推送 feature 分支；与 `restate-product-definition` 同批交 qualify / admit。验证：推送成功；门禁 `allowed=true`（证据齐全后）

## Workflow follow-up

- 下一版 CLI 移除 `aind upgrade` 命令与 `--upgrade` 帮助分支（一次性设计）。
- 目标项目各仓 follow-up：业务脚本 / CI 中 `and ...` 调用点改 `aind ...`（本 change 只报告，不替改）。
- 旧 `@andops/cli` 在迁移窗口结束后卸载；npm deprecated 属发布域（D-03），不在本 change。
- 协议 token `<!-- andops:pointer -->` / `<!-- andops:snapshot -->` 如需改名，另立 change。
- 目标机机制品（`/var/lib/andops`、`andops_buildkit_*`、Grafana `andops-*`、`andops-` Job 句柄）如需统一，另立目标机迁移 change。
