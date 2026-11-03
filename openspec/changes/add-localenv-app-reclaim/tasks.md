# Tasks

## 1. 声明层扩展（域 / 机制 / 去重键 / 校验）

- [x] 1.1 `scripts/lib/catalog.ps1` 域闭集加 `app`、清理机制闭集加 `app-reclaim`，并写入互斥约束：`app` 域只允许 `app-reclaim`，`app-reclaim` 只允许 `app` 域；验证 `tests/catalog.test.ps1` 的「app 行用错机制 / 非 app 行用 app-reclaim」两条用例被拒收
- [x] 1.2 去重键按域分叉：`app` 域用 `(target, param)`、其余域维持 `target`；验证同一 `opencode` 的 5 条动作行全部入表，而 `%TEMP%` 写两行不同年龄参数仍被拒收
- [x] 1.3 app 行校验：`target` 与 `param` 均须匹配 `^[a-z0-9][a-z0-9-]*$`，`elevated` 必须为 `no`，列数仍为 8；验证 `tests/catalog.test.ps1` 新增矩阵（合法行通过 / 大写 target 拒收 / elevated=yes 拒收 / param 为空拒收）全绿
- [x] 1.4 `tests/catalog.test.ps1` 补齐 app 行校验矩阵；验证该文件全绿（93 通过 / 0 失败）

## 2. 适配器框架

- [x] 2.1 新增 `scripts/lib/app.ps1`：按 `target` 动态加载 `scripts/app/<target>.ps1`，适配器缺失记 `failed`（未知适配器）且不影响其余条目；验证 `tests/app.test.ps1` 的未知适配器用例返回 failed 且同批次其他行继续执行（A6.1–A6.4、A7.1–A7.3 全绿）
- [x] 2.2 `scripts/lib/clean.ps1` 接入 `app-reclaim` 分派，`profile = report-only` 时只调 `Get-<Tool>Candidates` 不调 `Invoke-<Tool>Action`；验证 report-only 跑完数据库中 `time_archived` 与 `worktree` 行数零变化（A4.1–A4.5、A7.10–A7.11 证明只读档不触达执行函数；真实库行数核对在 7.1 收官）
- [x] 2.3 `scripts/lib/report.ps1` 的产物：app 动作行带 `rollback_path`、`candidates`、`skipped`、`failed` 计数；`schema` 保持 `and-localenv-govern/{result,ledger,suggestions}/1` 不变（只做加法）；验证 `tests/artifacts.test.ps1` 断言新字段存在且旧行读取不报错（A12.1–A12.14 全绿）
- [x] 2.4 新增 `tests/app.test.ps1` 契约测试：适配器三函数齐备、report-only 只出候选、未知动作返回 failed；验证该文件全绿（46 通过 / 0 失败）

## 3. opencode 适配器

- [x] 3.1 `scripts/app/opencode.ps1` 实现 `dedupe-worktree-registry`：按 `(project_id, lower(replace(directory,'/','\')))` 找重复行，保留 `time_created` 最早的一行，其余删除；回滚脚本逐行 `INSERT` 原始字段；验证以当前库只读运行时命中 9 组重复（65 行 → 56 行），且回滚脚本重放后行数回到 65（用例 A9.1–A9.7；原任务写的「54 个不同目录」是**跨 project** 全局去重口径，会误删不同项目共享同一路径的行，去重键必须带 `project_id`）
- [x] 3.2 实现 `drop-empty-worktrees`：目录存在且不含 `.git` 且无 `session_v2.directory` 指向才入选，被删目录内条目数非 0 时拒绝执行；回滚脚本 `INSERT` 注册行；验证空壳目录被删、有内容目录未被删、回滚脚本重放后注册行恢复（用例 A10.1–A10.10；实测本机候选 1 个，保留 missing 33 / has_git 27 / referenced 2 / not_empty 1 / unsafe 1）
- [x] 3.3 实现 `archive-projects`：按 `design.md` D5 三条判据筛候选，只 `UPDATE project SET time_archived`，**不暴露任何 `DELETE FROM project`**；回滚脚本置 `time_archived = NULL`；验证有活跃会话或活 worktree 的项目不在候选集内，且回滚后 `time_archived` 恢复为 NULL（用例 A11.1–A11.9；实测 16 个未归档项目中 7 个可归档、4 个被活跃会话挡住、5 个被活 worktree 挡住）
- [x] 3.4 实现 `reclaim-orphan-sessions`：候选 = 所属 project 已归档且自身 `time_archived IS NULL`；默认只报告，显式动作档才归档；回滚脚本一次写入全部候选 id；验证报告给出的候选数与只读实测同量级，且 apply 后回滚脚本能全部还原（用例 A12.1–A12.6；实测候选 449 条，与前期只读实测一致；回滚按 200 条一批分段写入）
- [x] 3.5 实现 `prune-db-backups`：只匹配 `opencode.db*.bak-*` 与 `opencode.db-wal.bak-*`，永不触碰当前库与当前 WAL，风险档 `high` 默认只建议；验证当前库与 WAL 不在候选集内（用例 A13.1–A13.7；实测候选 3 个文件、合计 1.72 GB）
- [x] 3.6 适配器测试：用临时 sqlite 库与临时目录造数据，逐动作断言候选集、执行结果、回滚脚本内容；验证 `tests/app.test.ps1` 五个动作用例全绿（85 通过 / 0 失败）

## 4. 标准与产物规则

- [x] 4.1 `references/cleanup-standards.md` §2.1 机制表加 `app-reclaim` 行，§2.2 校验规则加 app 行判据与去重键分叉；验证 `tests/docs-consistency.test.ps1` 断言标准正文含两个新标识（D6 机制循环含 `app-reclaim`、D6.6 断言 `app` 域、D6.10 断言去重键分叉；33 通过 / 0 失败）
- [x] 4.2 新增「适配器契约」小节：三段式、回滚强制、活跃引用保护（D5）、目标下沉判据（D7，含「内含运行中二进制的目录禁止整树机制」）、`dev-notes/host/<hostname>/rollback/` 产物路径；验证该小节被 SKILL.md 以 §锚 引用（标准 §2.4；SKILL.md 写作「适配器契约见其 §2.4」）
- [x] 4.3 建议箱裁决：`suggestions.json` 增 `promoted` / `dismissed` 两态，`promoted` 带指针、`dismissed` 带理由与复核日期；agent 不得自行改 `dismissed`；验证 `tests/artifacts.test.ps1` 断言两态可写入且 `observing` 不被自动改写（A13.1–A13.6；100 通过 / 0 失败）
- [x] 4.4 `SKILL.md` 重写边界三层：本机环境（跨项目）/ 项目 git 实体（归 `and-env-tidy`）/ 远程机器（归 `and-machine-manage`），并更新机制闭集与能力描述；验证 `check_skill_contracts.py` 的 I6 章节检查全绿（0 处命中）

## 5. catalog 行

- [x] 5.1 `locations/win.clean.tsv` 新增 app 行 5 条（`opencode` × 五个动作），风险档按 `design.md` D6 表填写（`dedupe-worktree-registry` = `medium`，其余四条 = `high`）；验证 `tests/catalog.test.ps1` 全部通过、拒收清单为空
- [x] 5.2 新增路径行：`%USERPROFILE%\Downloads\Temp`、`%USERPROFILE%\.cache\torch`、`%LOCALAPPDATA%\pnpm-cache`、`%LOCALAPPDATA%\pypoetry`、`%USERPROFILE%\.cache\opencode\node_modules`、`%USERPROFILE%\.cache\opencode\packages`；验证全部通过校验且目标不与既有行重复（`%USERPROFILE%\Downloads\cache\Temp` 不写：`%TEMP%` 展开后即同一目标）
- [x] 5.3 复核官方清理命令可用性：`poetry` 未安装、`bun pm cache rm` 跟随 `BUN_INSTALL_CACHE_DIR` 漂移且越界清 `bunx`（与拒绝 `pip cache purge` 同判据）→ 两条均不写 `official-cmd`，按 `age-sweep` 声明；验证 catalog 中不存在 `bun` / `poetry` 的 `official-cmd` 行，且 `.bun\install\cache` 行机制为 `age-sweep`
- [x] 5.4 核对 `.local/share/opencode/bin`（918 MB）是否仍被 CLI 引用：结论为内容 `kotlin-ls`（OpenCode 按需下载的 Kotlin language server），仍被引用 → 不入 catalog；该目标属应用托管的二进制，归 `app-reclaim`（结论同时写进 `design.md` Open Questions）
- [x] 5.5 `tests/catalog.test.ps1` 断言新增行全部通过校验；验证拒收清单为空、条目数与声明一致
- [x] 5.6 `%LOCALAPPDATA%\Yarn\Cache`（578.3 MB）与 `%LOCALAPPDATA%\pnpm\store`（22.9 MB）现声明 `official-cmd`，但两个工具均已卸载、命令永久不可执行，降级为 `age-sweep`；验证 `Read-HostCleanCatalog` 通过且两条 target 仍唯一。通用「工具在走命令、不在走年龄门」的机制 fallback 不在本 change 范围，另开 change

## 6. CLI 命令面模板

- [x] 6.1 `cli/templates/command.md` 删除「只处理当前 worktree / 当前项目，不跨项目操作」，保留其余两句；验证模板渲染结果不含该句
- [x] 6.2 运行 `and update`（本仓）再生全部 `.opencode/commands/*.md`；验证全部命令文件不含该句、且每个 skill 的 ID 与描述仍正确
- [x] 6.3 `tests/docs-consistency.test.ps1` 增断言：模板与再生后的命令面均不含该句；验证该文件全绿

## 7. 集成验证

- [x] 7.1 以 `profile = report-only` 实跑一次 `clean`，人工核对 app 候选集与证据（哪些 project 可归档、哪些 worktree 是空壳、哪些注册行重复）；验证产物落 `dev-notes/host/<hostname>/` 且 `time_archived` / `worktree` 行数零变化
- [x] 7.2 首次 `apply` 只开 `dedupe-worktree-registry`，执行后重放回滚脚本；验证行数往返一致（65 → 56 → 65）
- [x] 7.3 先完成第 8 章契约收敛，再跑 `skills/and-localenv-govern/tests/` 全部 `*.test.ps1`（含新增 `app.test.ps1`）；验证全绿
- [x] 7.4 跑 `skills/_shared/tests/check_skill_contracts.py` 与 `check_norms.py`；验证零命中
- [x] 7.5 `openspec validate add-localenv-app-reclaim --strict`；验证通过

## 8. 契约收敛（决策 D）

- [x] 8.1 `scripts/app/opencode.ps1` 的 `Get-AppActions` 删除 `risk` / `reversible` / `requires_rollback` 三字段，只返回 `id` / `description`；同步 `references/cleanup-standards.md` §2.4 适配器契约与 `SKILL.md` 相关表述；验证 `tests/app.test.ps1` 不引用被删字段且全绿
- [x] 8.2 全仓确认三字段零残留：`skills/and-localenv-govern/` 下不再命中 `reversible` / `requires_rollback`；验证 `check_skill_contracts.py` 与 `tests/docs-consistency.test.ps1` 全绿

## Workflow follow-up

- 本 change 与 `rename-host-govern-to-localenv` 同批合并：先合改名、再合扩展，merge 后复跑一次旧名终检。
- 归档两个 change。
