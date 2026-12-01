# Proposal：AINDops surface 全量更名（and → aind）

## Why

产品已更名 **AINDops**，但活跃面仍混用 `and` 动词、`and-*` 技能前缀与 `.andops*` 文件：产品名与标识面不一致，用户看到的是 `AINDops` 产品配 `/and-feature-qualify` 命令、`and init` 安装器、`.andops-manifest.json` 部署清单。上一轮 `restate-product-definition` 把 `and-*` 与 `.andops-manifest.json` 作为「保留面」裁掉，只做了正文名 / 声明文件 / 环境变量 / 主目录；本 change 收口剩余标识面，并把一次性迁移做成 `aind upgrade`，避免新旧长期并存。

## What Changes

- **BREAKING**：28 个 skill 前缀 `and-*` → `aind-*`（目录 / frontmatter `name` / description / references / 命令面 / 副本），全量 28/28，无永久别名；旧名入 `retired-names.yaml`（28 条，`since: 2026-11-30`）由既有旧名守卫扫残留。
- **BREAKING**：CLI 命令 `and` → `aind`（`cli/package.json` bin、`bin/and.js` → `bin/aind.js`、测试 `BIN`、命令文档、目标项目脚本报告）；旧 `and` 不保留，旧包 `@andops/cli` 迁移后卸载。
- **BREAKING**：项目文件 `.andops-manifest.json` → `.aindops-manifest.json`（CLI 读旧写新一版 + 迁移删除）；`.andops-norms.json` 为已退役台账，迁移后**删除**（备份保留），不重命名；`.dsh` / `.opencode` 下 `andops.yaml` 由上一 change 的兼容逻辑迁移为 `aindops.yaml`，本 change 的升级脚本一并收口；`~/.andops` → `~/.aindops`（迁移后删除旧根，备份保留）。
- **新增**：`aind upgrade` 一次性升级命令（`--all` / `--project` / `--home` / `--repo` / `--dry-run` / `--yes`）：逐项目备份 → 改声明 / 清单 / 技能目录 / 命令文件 → 删除退役文件 → 守恒计数与迁移报告；迁移成功后旧 `.andops*` 文件与旧目录删除；该命令按一次性设计，下一版从 CLI 移除。
- **文档 / 代码 / 注释 / 命令**全量 sweep：docs 256 处、norms 380 处、skills 1,252 处、cli 40 处、deploy 8 处、根 AGENTS.md 6 处（共 1,943 处 / 259 文件，不含 `.dsh` 镜像与历史面）；CLI / checker / sync 的约 31 处硬编码前缀同步（`listSourceSkills`、命令清理、受管子面、`check_skill_contracts` 的 glob 与 4 个收口常量、`check_skill_residue`、`check_skill_copy_sync`、`check_norms` 计数、`check_skill_self_ref`、`localenv docs-consistency`）。
- **兼容窗口**：仅迁移期一版——旧前缀目录 / 旧命令 / 旧 `.andops*` 文件由 `aind upgrade` 识别、备份、删除；不保留双前缀长期共存；测试夹具保留旧名（兼容用例，进 `retired-names.yaml` 的 `allow`）。
- **历史面不回改**：`dev-notes/`、`openspec/changes/archive/`、`articles/` 保持旧名；协议 token `<!-- andops:pointer -->` 与 `<!-- andops:snapshot ... -->` 暂保留（不是 `.andops` 文件，改它另议）。
- **与 `restate-product-definition` 同批**：两 change 同批 admit；上一 change 的 D4/D6「保留 `and-*` / `.andops-manifest`」由本 change 覆盖。

## Capabilities

### New Capabilities

- `aindops-surface`: AINDops 标识面契约——技能前缀 / CLI 命令 / `.aindops*` 文件命名、旧名一次性迁移与退役、历史面豁免、协议 token 边界。

### Modified Capabilities

<!-- 本仓不设主 specs（AGENTS.md §六.9）；现有 change restate-product-definition 的 product-identity 不是主 spec，本 change 以新 capability 收口标识面。 -->

## Impact

- **代码**：`cli/`（bin 重命名、commands 新增 `upgrade`、args/help、manifest 文件名常量、技能前缀过滤、命令清理、受管子面、测试 122 例 + 夹具）、`skills/_shared/`（checker / sync / localenv 计数）、`deploy/` 文案。
- **技能**：28 个 `skills/and-*` 目录 → `skills/aind-*`；28 份 `SKILL.md` frontmatter / description；`references/**` 全量引用；`.dsh/skills` 与目标项目 `<宿主>/skills` 副本；`.opencode/commands/and-*.md` 命令面。
- **项目文件**：`.dsh` / `.opencode` 的 `andops.yaml`、`.andops-manifest.json`、`norms/business|team/.andops-norms.json`；`~/.andops` 登记表 / 外置证据 / tmp。
- **下游**：myagent / myllm-example / mynewapi / myknowledge / myAiInfra / worknotebook / opencode-plan-mate / ops-tools 各仓需 `aind upgrade`（先装新 CLI）；各仓业务脚本中的 `and ...` 调用点由升级报告列出，本 change 不替改。
- **风险**：技能名无别名机制，旧命令删除后肌肉记忆断；旧 CLI 看不到新前缀，必须先装新 CLI；脏副本删除需备份；两 change 同批合并的评审面较大。
