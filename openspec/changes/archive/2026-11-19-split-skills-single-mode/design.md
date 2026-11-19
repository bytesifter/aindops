# Design

## Context

见 `proposal.md` - Why。设计侧四个事实：

1. **命令面按目录生成**：DSH 把 `skills/<name>/SKILL.md` 映射成 `/name`，一个目录一条命令；`mode` 不产生命令（`mode-system.md:11`「一个 skill = 一组 mode 的包」）。
2. **mode 是执行契约的落点**：`type / 环 / 线 / path / terminal / gate / contracts` 全部声明在 mode 表；`check_skill_contracts.py` 与 `mode-matrix.md` 都以这张表为锚。
3. **命名规则**：`and-<对象>-<动作>`，两段固定、对象段单词；当前多 mode 包的名字是「对象 + 领域词」（`env-ready` / `workitem-ledger`），不是「对象 + 动作」。
4. **镜像与清单**：`.dsh/skills/` 是逐字节副本（`check_skill_copy_sync.py`），`.dsh/.andops-manifest.json` 记录已装 skill 清单；两者必须随目录变化同步。

## Goals / Non-Goals

**Goals：**

- 一 mode 一 skill：17 → 28（拆 6 个包为 17 个，删 `act` 一个 mode，不动其余 11 个单 mode skill）；
- 类型由唯一 mode 派生（skill 层不再有类型标签）；
- 旧名可查、镜像一致、checker 绿、mode-matrix 与目录一一对应。

**Non-Goals：**

- `and-requirement-harvest` 收口、新增 `and-iteration-draft`、删除 `and-version-release` 占位桩、目标清单 / 环图落 docs、机器域对象面拆分；
- 不动 `.dsh/skills/openspec-*` 9 个第三方 skill；
- 不改任何 skill 的行为（只拆结构与命名）。

## Decisions

### D1 拆包映射（17 个新 skill）

| 旧包 | mode | 新 skill |
|---|---|---|
| and-env-ready | diagnose / fix / warm | `and-env-diagnose` / `and-env-fix` / `and-env-warm` |
| and-env-tidy | apply / report-only | `and-env-tidy`（apply）/ `and-env-inspect`（report-only） |
| and-feature-discard | apply / report-only | `and-feature-discard`（apply）/ `and-feature-inspect`（report-only） |
| and-localenv-govern | clean / migrate | `and-localenv-clean` / `and-localenv-migrate` |
| and-machine-manage | provision / repair / observe / retire | `and-machine-provision` / `and-machine-repair` / `and-machine-observe` / `and-machine-retire` |
| and-workitem-ledger | register / grade / close / dispatch | `and-workitem-register` / `and-workitem-grade` / `and-workitem-close` / `and-workitem-dispatch` |

`apply` 类保留原 skill 名（`and-env-tidy` / `and-feature-discard` 的 action 段仍是动词）；只报类改用 `inspect`。

### D2 单 mode 形态：保留 mode 层

每个新 skill 的 `SKILL.md` 仍保留 mode 表，**恰好一行**，`id` = 动作段：

```
| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
| `dispatch` | 流程 | 治理 | observe→assess→prepare→execute | 已派发并承接就绪 | 人工确认 | ledger, report |
```

- 保留理由：`mode-schema` / `checker` / `matrix` 不用重写；将来若再合包不必回滚；与 openspec 9 个 skill 形态一致。
- 「两类型 skill」是**派生属性**：skill 只有一个 mode，其类型即该 mode 的类型；[禁止] 在 frontmatter 或正文给 skill 贴类型标签（`AGENTS-skill.md:74` 禁令不变）。
- `profile` / `action` 选择器退化为单值，但字段与 checker 断言保留。

### D3 `act` 下沉（不建 skill）

依据 `mode-system.md:45`「capability 可带内部方法（`references/` 中的步骤 / 检查表）；方法不是流程状态机」：

- `act` 的六类机制（`fs` / `service` / `package` / `runtime` / `cluster` / `git`）与 G7 / 七道护栏保留，改为 `and-machine-provision` / `and-machine-repair` / `and-machine-retire` 的 `references/` + `scripts/` 内部方法；
- 不产生 `and-machine-act`；`act` 不再出现在任何 mode 表；
- 若未来出现「独立执行口」的真实需求，另立 D 项，不在此 change 回填。

### D4 命名与旧名

- 动作段 [必须] 为动词（`diagnose` / `fix` / `warm` / `inspect` / `clean` / `migrate` / `provision` / `repair` / `observe` / `retire` / `register` / `grade` / `close` / `dispatch`）；
- `inspect` 语义 = 只读、只出报告、不改状态（对应原 `report-only` 的 path=`observe`）；
- `norms/retired-names.yaml` 增 4 条：`and-env-ready` / `and-localenv-govern` / `and-machine-manage` / `and-workitem-ledger` → 各自新名（一条旧名对应多新名时 `new` 记现行主名，其余在备注列一句）；
- `retired` 扫描范围不变；旧名终检按 `AGENTS-skill.md:25` 在 **merge 之后**复跑。

### D5 规范改写

- `norms/AGENTS-skill.md` §16：段3 = 施动动作，[必须] 动词；对象段仍单词。
- `norms/AGENTS-skill.md` §88：改为「一个 skill 一个 mode；mode id = 动作段；同对象多动作按动作拆；跨对象另立 skill」；删「包同一对象 / 域的多个 mode」与「mode 数 >3 复核」两段（单 mode 后失去对象）。
- `docs/technical/mode-system.md` §2：补一句「mode 长期保留；当前形态为单 mode，包内多 mode 仅在确需共门共终态时回摆」。

### D6 装配面与守卫

- `.dsh/skills/`：由 `python skills/_shared/local_copy_sync.py` 生成，28 个 `and-*` 目录 + `_shared`；
- `.dsh/.andops-manifest.json`：`faces.dsh.skills` 清单更新为 28 + `_shared`；
- `docs/reference/mode-matrix.md`：29 行 → 28 行（删 `and-version-release` 之外的合并行，逐个新 skill 一行）；
- `check_skill_contracts.py`：`mode_issues()` 仍要求「至少一行 mode」，单行即过；`PLACEHOLDER` 常量本 change 不动（占位桩删除归姐妹 change）。

### D7 实施顺序

```
① 规范（§16 / §88 / mode-system）→ ② 建 17 个新目录与 SKILL.md（正文从旧包按 mode 切分）
→ ③ 删 6 个旧目录（apply 类保留目录名）→ ④ 镜像同步 → ⑤ checker / matrix / manifest
→ ⑥ 全量验证（含旧名扫描）
```

目录先建后删，避免中途出现「旧名已消、新名未建」的空窗。

### D8 风险与回退

- **旧名残留**：`check_skill_contracts` I2 扫活跃面；`dev-notes/**` 与归档 change 不扫（历史留痕允许旧名）。
- **镜像漂移**：`.dsh/skills` 与 `skills/` 必须逐字节一致；同步后复跑 `check_skill_copy_sync`。
- **mode-matrix 行数**：28 行必须与 28 目录一一对应；`check_docs.py` 会校验模式矩阵。
- **回退**：结构变化集中在一个 change，回退 = revert 该 change 的提交；台账 D-20 行保留（不改写历史）。
