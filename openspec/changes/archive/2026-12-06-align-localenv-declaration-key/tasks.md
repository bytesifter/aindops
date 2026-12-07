# Tasks

> 权威落点：声明键的唯一读面在实现（`config.ps1`），本 change 只对齐文档 / 告警 / 测试，不改清理行为与默认值。

## 1. 文档键名统一

- [x] 1.1 `skills/aind-localenv-clean/SKILL.md` 的解析链改为 `skills.aind-localenv.*`（删除 `aind-localenv-clean.*` 表述与重复的「缺省回退」句），并加一行迁移提示（旧键命中即告警）。
- [x] 1.2 `skills/aind-localenv-migrate/SKILL.md` 的解析链改为 `skills.aind-localenv.*`（删除 `.migrate.*` / 回退 `.clean.*` 表述）。
- [x] 1.3 两份 skill 的 `references/` 核对：`cleanup-standards.md` / `migrate-standards.md` 及 `skills/_shared/localenv/*.md` 均无「`aind-localenv-clean.*` / `.migrate.*`」键形态命中（无命中）。
- [x] 1.4 验证：`grep -n "aind-localenv-clean\.\*\|aind-localenv-migrate\.\*" skills/aind-localenv-*/` 0 命中（`aind-localenv-clean` 作为 skill 名本身不受影响，只查键形态）。

## 2. 退役键告警闭集

- [x] 2.1 `skills/_shared/localenv/scripts/lib/config.ps1` 的退役检测由单值扩为六值闭集（`and-host-govern` / `and-host-clean` / `and-localenv-govern` / `and-localenv-clean` / `aind-localenv-clean` / `aind-localenv-migrate`），沿用字符串拼接避免活跃面出现旧名字面量；命中任一 → warn「请迁移至 skills.aind-localenv（旧键不再解析）」，继续走兜底。
- [x] 2.2 验证：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/_shared/localenv/tests/config.test.ps1` **78 / 0 通过**（含 G2.4 退役键显式告警 + G2.5 旧键不解析回落兜底）；本仓 `.dsh/aindops.yaml` 无旧键命中。

## 3. 一致性测试读面与断言

- [x] 3.1 `skills/_shared/localenv/tests/docs-consistency.test.ps1` D5 改为声明面根解析：`.dsh/aindops.yaml` → `.opencode/aindops.yaml` → `.opencode/andops.yaml`；断言 `skills.aind-localenv` 键存在、六个旧键 0 命中、打印实际读取路径。附带修 `$repoRoot` 层级错位（3 → 4 层）。
- [x] 3.2 找不到任何声明面时显式失败：`D5.0` 断言的详情列出三条候选路径（[禁止] 静默跳过）。
- [x] 3.3 验证：`powershell -NoProfile -ExecutionPolicy Bypass -File skills/_shared/localenv/tests/docs-consistency.test.ps1` 的 **D5 组全部 PASS**（实际读取 `.dsh/aindops.yaml`；六个旧键 0 命中）；该脚本其余断言组为**既有漂移**（通过 13 / 失败 62，rc=1），见「实施发现」第 3 条，不在本 change 修。

## 4. 声明面确认

- [x] 4.1 确认 `.dsh/aindops.yaml` 的 `skills.aind-localenv` 节存在且六个旧键 0 命中（键值未动，只改节名历史已由前序迭代完成）；验证：D5.1 / D5.2 全 PASS。

## 5. 副本与全量守卫

- [x] 5.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/`；验证：`check_skill_copy_sync.py .` 0 处不一致。
- [x] 5.2 全量守卫：`check_skill_contracts` / `check_norms` / `check_skill_copy_sync` / `check_core_snapshot`；口径 = 0 新增红（存量基线不计）。
- [x] 5.3 准出证据面：已记「声明面实际路径（`.dsh/aindops.yaml`）+ D5 组 8 条 PASS + config.test 78/0」；`docs-consistency` 整体 rc=1 因既有 62 条漂移断言（见实施发现 3，另立台账），准出证据同时记该口径。

## 实施发现（交台账登记）

1. **测试脚本 `$repoRoot` 层级错位**：`docs-consistency.test.ps1` 用 3 层 `Split-Path -Parent` 解析；测试目录从 `<skill>/tests/` 迁到 `skills/_shared/localenv/tests`（深一层）后未调整，实际指向 `skills/`，整脚本无法解析仓库文件——这是 D5「静默跳过」之外的更深原因。已修为 4 层。
2. **旧键断言只扫声明键行**：扫整文件文本时，`.dsh/aindops.yaml` 注释中的技能名（`aind-localenv-clean` / `aind-localenv-migrate`）会误报；改为解析 `skills:` 下缩进 2 的键名集合后断言（注释跳过）。
3. **测试其余断言组大面积漂移（既有债）**：`probe_*` 探针机制已从标准 / SKILL 移除；`docs/technical/skill-system/entry-matrix.md`、`docs/user-guide/ops-skills-manual.md` 路径已变；`.opencode/commands/` 在本仓（DSH-only 装配面）不存在 → 62 条断言失败、脚本 rc=1。本 change 只保证 D5 组可运行且通过；其余建议另立 change 修（登记台账）。
4. **PowerShell 数组字面量优先级陷阱**：`@('a' + 'b', 'c' + 'd')` 会被 `+` / `,` 优先级塌成单个拼接串（实测 `Count=1`）；六值闭集改用括号分组（`('skills.' + 'and-' + 'host-govern'), …`）后才逐项生效（config.test 的 G2.4 由红转绿）。

## Workflow follow-up

- 本 change 与同批其余四条路径无交集（只碰 localenv 与 `.dsh/aindops.yaml`），可在批次内最后落地；合并时仅 `.dsh/skills/` 镜像面可能与其他 change 重叠。
- 实施发现 3（`docs-consistency` 的 62 条漂移断言）建议另立 change（台账登记），不在本批扩围。
- 若告警闭集需要区分「旧名 / 文档旧键」两类文案，按 design Open Question 在后续迭代定，不改变键的唯一读面。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 F-103。
