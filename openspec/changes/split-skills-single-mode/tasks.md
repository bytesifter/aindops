# Tasks

## 1. 规范与旧名

- [x] 1.1 `norms/AGENTS-skill.md` §16：动作段 [必须] 为动词（对象段仍单词，两段固定）
- [x] 1.2 `norms/AGENTS-skill.md` §88：改写为「一 skill 一 mode；mode id = 动作段；同对象按动作拆、跨对象另立 skill」；删「包多 mode」与「mode 数 >3 复核」两段
- [x] 1.3 `docs/technical/mode-system.md` §2：补「mode 长期保留；当前形态单 mode」
- [x] 1.4 `norms/retired-names.yaml`：登记 4 条旧名（`and-env-ready` / `and-localenv-govern` / `and-machine-manage` / `and-workitem-ledger`）

## 2. 拆包（6 → 17）

- [ ] 2.1 `and-env-ready` → `and-env-diagnose` / `and-env-fix` / `and-env-warm`（正文按 mode 切分，references 随包）
- [x] 2.2 `and-env-tidy` → `and-env-tidy`（apply）/ `and-env-inspect`（report-only）
- [x] 2.3 `and-feature-discard` → `and-feature-discard`（apply）/ `and-feature-inspect`（report-only）
- [ ] 2.4 `and-localenv-govern` → `and-localenv-clean` / `and-localenv-migrate`
- [ ] 2.5 `and-machine-manage` → `and-machine-provision` / `and-machine-repair` / `and-machine-observe` / `and-machine-retire`；`act` 删除并下沉为内部方法（`references/` + `scripts/`），[禁止] 建 `and-machine-act`
- [ ] 2.6 `and-workitem-ledger` → `and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-workitem-dispatch`
- [ ] 2.7 每个新 skill 的 `SKILL.md`：frontmatter（`name`/`version`/`description`）+ 执行入口 + 一行 mode 表 + 入参 / 安全红线 / 义务 / 停止 / 标准驱动 / 反触发 / 共享模块边界
- [ ] 2.8 删 4 个旧目录（`and-env-ready` / `and-localenv-govern` / `and-machine-manage` / `and-workitem-ledger`）；`and-env-tidy` / `and-feature-discard` 原地改写并新增只报类目录；确认无空壳目录

## 3. 装配面与守卫

- [ ] 3.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/` 镜像（28 目录）
- [ ] 3.2 `.dsh/.andops-manifest.json`：`faces.dsh.skills` 更新为 28 项 + `_shared`
- [ ] 3.3 `docs/reference/mode-matrix.md`：18 行（含 29 mode）→ 28 行（每 skill 一行、一个 mode），与 28 目录一一对应
- [ ] 3.4 复核 `check_skill_contracts.py` 的 mode 表断言（单行 mode 通过）与 `check_skill_residue.py`（无空壳）

## 4. 验证（准出证据面）

- [ ] 4.1 `check_skill_contracts.py` / `check_skill_residue.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>` / `check_docs.py` 全绿
- [ ] 4.2 28 个 `and-*` 目录与 `.dsh/skills` 28 目录逐名一致；`git ls-tree` 与 manifest 清单一致
- [ ] 4.3 旧名扫描 0 命中（活跃面）；`dev-notes/` 与归档 change 不扫
- [ ] 4.4 迭代三件套与证据随本迭代产出，交 `and-feature-qualify` 准出
