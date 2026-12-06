# Tasks

> 权威落点：声明键的唯一读面在实现（`config.ps1`），本 change 只对齐文档 / 告警 / 测试，不改行为。

## 1. 文档键名统一

- [ ] 1.1 `skills/aind-localenv-clean/SKILL.md` 的解析链改为 `skills.aind-localenv.*`（删除 `skills.aind-localenv-clean.*` 表述与重复的「缺省回退」句），并加一行迁移提示（旧键见告警）。
- [ ] 1.2 `skills/aind-localenv-migrate/SKILL.md` 的解析链改为 `skills.aind-localenv.*`（删除 `.migrate.*` / 回退 `.clean.*` 表述）。
- [ ] 1.3 两份 skill 的 `references/` 中涉及声明键的行核对（`cleanup-standards.md` / `migrate-standards.md` 等）；有则同改，无则记「无命中」。
- [ ] 1.4 验证：`grep -n "aind-localenv-clean\.\*\|aind-localenv-migrate\.\*" skills/aind-localenv-*/` 0 命中（`aind-localenv-clean` 作为 skill 名本身不受影响，只查键形态）。

## 2. 退役键告警闭集

- [ ] 2.1 `skills/_shared/localenv/scripts/lib/config.ps1` 的退役检测由单值扩为六值闭集（`and-host-govern` / `and-host-clean` / `and-localenv-govern` / `and-localenv-clean` / `aind-localenv-clean` / `aind-localenv-migrate`），沿用字符串拼接避免活跃面出现旧名字面量；命中任一 → warn「请迁移至 skills.aind-localenv（旧键不再解析）」，继续走兜底。
- [ ] 2.2 验证：构造临时声明面（含六个旧键各一）跑该脚本的解析入口，warn 全部命中且不读取旧键值；本仓 `.dsh/aindops.yaml`（无旧键）无 warn。

## 3. 一致性测试读面与断言

- [ ] 3.1 `skills/_shared/localenv/tests/docs-consistency.test.ps1` D5 改为声明面根解析：`.dsh/aindops.yaml` → `.opencode/aindops.yaml` → `.opencode/andops.yaml`；断言 `skills.aind-localenv` 节存在、六个旧键 0 命中、报告实际读取路径。
- [ ] 3.2 找不到任何声明面时显式失败，错误信息列出三条候选路径与期望键（[禁止] 静默跳过）。
- [ ] 3.3 验证：`pwsh -File skills/_shared/localenv/tests/docs-consistency.test.ps1` 在本仓通过（实际读取 `.dsh/aindops.yaml`）；临时造一个「无声明面」目录树，断言失败路径命中。

## 4. 声明面确认

- [ ] 4.1 确认 `.dsh/aindops.yaml` 的 `skills.aind-localenv` 节存在且六个旧键 0 命中；如需迁移旧键（如 `age_days` 等键值无需动），只改节名不动值；验证：`grep` 旧键（拼接构造）0 命中。

## 5. 副本与全量守卫

- [ ] 5.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/`；验证：`check_skill_copy_sync.py .` 0 处不一致。
- [ ] 5.2 全量守卫：`check_skill_contracts` / `check_norms` / `check_skill_copy_sync` / `check_core_snapshot`；口径 = 0 新增红（存量基线不计）；输出贴入准出证据。
- [ ] 5.3 准出证据面：把 `docs-consistency.test.ps1` 的通过输出与「声明面实际路径」记入本轮测试证据（该测试属 localenv 自身测试面）。

## Workflow follow-up

- 本 change 与同批其余四条路径无交集（只碰 localenv 与 `.dsh/aindops.yaml`），可在批次内最后落地或与其他分支并行（合并时仅 `.dsh/skills/` 镜像面可能重叠）。
- 若告警闭集需要区分「旧名 / 文档旧键」两类文案，按 design Open Question 在实施时定，不改变键的唯一读面。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 F-103。
