# Design：AINDops surface 全量更名（and → aind）

## Context

`restate-product-definition` 已完成产品名 / 首屏定义 / 五环主语 / 声明文件 / 环境变量 / 主目录复制迁移，并在 design D4/D6 把 `and-*` 与 `.andops-manifest.json` 作为保留面裁掉。本 change 覆盖该保留面：技能前缀、CLI 命令、`.andops*` 文件、一次性迁移。现状规模：28 个 `and-*` skill 目录、28 份 frontmatter、1,943 处活跃引用 / 259 文件、约 31 处硬编码前缀、33 条既有 retired 台账；`.dsh` 镜像 1,305 处由 `and update` 重生成。约束：旧 CLI 看不到新前缀；host skill 命令无别名；历史面冻结；协议 token 已存在。

## Goals / Non-Goals

**Goals:**
- 28/28 skill 前缀、CLI 命令、项目 `.aindops*` 文件、主目录全部新名，活跃面零旧名。
- 一次性迁移可预览、可回滚、幂等、逐项目报告；旧文件迁移后删除，只留备份。
- 旧名入 retired 台账，守卫可机械复核；历史面与兼容夹具显式豁免。
- 与 `restate-product-definition` 同批合并，目标项目一次 `aind upgrade` 收口两轮更名。

**Non-Goals:**
- 不保留 `and-*` / `and` 永久别名；不双前缀长期共存。
- 不重写 `dev-notes/` / `openspec/changes/archive/` / `articles/` 历史面。
- 不改 `<!-- andops:pointer -->` / `<!-- andops:snapshot -->` 协议 token（本 change 暂保留）。
- 不改目标项目业务脚本中的 `and ...` 调用点（升级报告列出，各仓 follow-up）。
- 不做目标机机制品（`/var/lib/andops`、`andops_buildkit_*`、Grafana `andops-*`、`andops-` Job 句柄）改名。

## Decisions

### D1 前缀与命令：`aind-*` + `aind`

skill 前缀取 `aind-`（AIND 段，短且可指认）；CLI 命令取 `aind`（与 skill 前缀同源）。备选 `aindops-*` / `aindops`——否：命令与 1,943 处引用普遍变长，显式性收益低；保留 `and`——否：用户已裁「CLI 需要修改，不保留」。

### D2 技能名无别名，旧名一次性退役

host skill 命令按目录名派生，没有别名机制；保留旧目录会双触发。因此旧 `and-*` 目录/命令在迁移后删除，旧名入 `retired-names.yaml`（28 条）由 `check_skill_contracts` 扫活跃面。兼容仅存在于迁移期：新 CLI 的 `listSourceSkills` / 命令清理 / 受管子面同时识别新旧前缀，`aind upgrade` 负责删除旧项。

### D3 `.andops*` 文件：manifest 改名、norms 台账删除、home 迁移

- `.andops-manifest.json` 是活协议（faces / skills / agentsMdSha256），改名 `.aindops-manifest.json`；CLI `hosts.ts` 常量、`projectManifestPath`、`manifestHostDir` 读旧写新一版，`aind upgrade` 迁移删除旧件。
- `.andops-norms.json` 是 3.x 旧规范副本迁移台账（`--force-norms` 已退役，仅 `planNormMigration` 读历史校验和）；**删除**（备份）而非重命名，避免保留死文件。
- `~/.andops` 是登记表 / 外置证据 / tmp；当前 change 已复制到 `~/.aindops` 并保留旧根；`aind upgrade --home` 完成切换后删除旧根（备份保留）。
- `andops.yaml` 已由当前 change 的 CLI 兼容读旧写新；`aind upgrade` 一并迁移，确保目标项目不残留旧声明。

### D4 `aind upgrade` 一次性命令

新 CLI 增加 `upgrade` 动词：`--dry-run` / `--all` / `--project` / `--home` / `--repo` / `--yes`。逐项目：识别宿主面 → 备份到 `~/.aindops/backup/<ts>/` → 改声明 / 清单 / 技能目录 / 命令文件 → 删除 `.andops-norms.json` 与旧目录 → 守恒计数（文件数 + 字节数）→ 报告。幂等：新名已存在则 `already-migrated` 跳过。脏副本：备份后报告，不静默覆盖用户改动。命令按一次性设计，下一版从 CLI 移除（`args.ts` 帮助与 `commands.ts` 分支同步删除）。

### D5 硬顺序：先装新 CLI，再 upgrade

旧 CLI 只认 `and-` 前缀，无法看到 `aind-*` 源；目标项目必须先 `npm i -g @aindops/cli` 得到 `aind`，再 `aind upgrade`。旧 `@andops/cli` 迁移后卸载，不留 `and` 别名。升级报告列出目标项目脚本 / CI 中仍在调用 `and ...` 的位置。

### D6 守卫、台账与历史面

- `retired-names.yaml` 新增 28 条 `and-* → aind-*`（`since: 2026-11-30`）；`check_skill_contracts` 的 scanned prefixes / 4 个收口常量 / glob 同步新前缀。
- `check_skill_residue` / `check_skill_copy_sync` / `local_copy_sync` / `check_norms` 计数 / `check_skill_self_ref` / localenv `docs-consistency` 全部改 `aind-`；兼容测试夹具（旧前缀迁移用例）进 `allow`。
- 历史面 `dev-notes/` / `archive/` / `articles/` 不回改；协议 token 保留；`.dsh` 镜像由同步器重生成，不手改。

### D7 与当前 change 的同批关系

`restate-product-definition` 的 D4/D6 保留裁决由本 change 覆盖；两个 change 同批 admit。当前 change 已提交的 `andops.yaml` / env / home 兼容逻辑保留（目标项目迁移仍需要），本 change 的 `aind upgrade` 作为统一迁移入口；两 change 合并后目标项目一次 upgrade 完成全部旧名收口。

## Risks / Trade-offs

- [技能命令无别名，旧命令删除后用户肌肉记忆断] → 升级报告 + 文档迁移指引；一次性窗口，不保留双前缀。
- [旧 CLI 看不到新前缀，误跑 `and update` 不复制新技能] → 文档与升级命令硬顺序：先装新 CLI；`aind upgrade` 检测旧 CLI 版本并告警。
- [目标项目技能副本被用户改动，删除丢内容] → 备份 + 脏副本核验 + 报告；不静默覆盖。
- [1,943 处引用 sweep 漏改] → retired 台账 + 守卫 + `cli npm test` + checker 全量回归；`.dsh` 重生成。
- [两 change 同批评审面大] → 分开 artifacts、同批 admit；任务按「源 → CLI → 生成面 → 目标项目 → 守卫」分段。
- [`.andops-manifest.json` 改名打断旧 CLI 识别] → 新 CLI 读旧写新；旧 CLI 在升级窗口内仍可用，升级后卸载。
- [`aind upgrade` 长期留存成永久命令] → 一次性设计，下一版移除；迁移窗口只保留一个版本。

## Migration Plan

1. 源与台账：28 目录 `git mv`、frontmatter / references、retired 台账、硬编码前缀。
2. CLI：`aind` bin / `upgrade` 动词 / manifest 与技能前缀兼容；测试。
3. 生成面：`.dsh` 重生成、`.andops-manifest.json` 迁移、`.aindops-manifest.json`、命令面。
4. 目标项目：`aind upgrade --all --yes`（先装新 CLI）；报告与验证。
5. 收口：旧命令 / 旧 `.andops*` / 旧 home 删除（备份），守卫与证据。

回滚：升级前备份 + `--dry-run`；单项目失败停在该项目并保留备份，不进入下一项目。
