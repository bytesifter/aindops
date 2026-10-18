# Tasks

> 上游说明：细化链技术方案层（`docs/technical/`）**不存在**——本 change 属常规修正（引用/路径收敛），按 `./norms/AGENTS-project.md` §6.3「常规修正无技术方案层」显式标注该层缺失；无架构层改动。
>
> 文档变更无需更新：本次为**纯引用收敛**（对外接口、行为、配置均无变化），且本仓无 `docs/getting-started/` 与 `docs/user-guide/`；skill 内部标准与脚本文档的同步见 3.1 / 3.2。（依据 `./norms/AGENTS-docs.md` §三「纯内部变更允许豁免声明」。）

## 1. 测试/守卫改名免疫（自推导路径）

- [x] 1.1 编写测试 `skills/_shared/tests/check_skill_self_ref.py` + 其单测：断言 `skills/and-*/tests/*.test.sh` 内**不得**出现 `${ROOT}/skills/and-` 或 `.opencode/skills/and-` 形式的**自身路径**；含**负向**用例（注入写死路径须被拒）；守卫自身 [必须] 自推导根路径；对当前仓执行应**失败**（验证：脚本落 `skills/_shared/tests/`，退出非零＝预期红；负向用例证明守卫能拒）
- [x] 1.2 实现：`and-machine-manage/tests/` 下 6 个测试（`image-name-align` / `invariants` / `observe-readonly` / `provision-dag` / `registry-ui-surface` / `prepare-configure-contract`）改为**从自身位置推导** skill 根（`SKILL="$(cd "${HERE}/.." && pwd)"`），消除 9 处写死形态；顺带同步 `@component` 标签（验证：1.1 转绿；6 个测试全部通过；`bash -n` 全量通过）

## 2. 在飞 change 的引用跟随改名

- [x] 2.1 实现：`declare-registry-ui-surface` 的 spec delta **路径移动** `specs/and-machine/` → `specs/and-machine-manage/`，并改其正文中的能力名（验证：`openspec validate declare-registry-ui-surface` 不再出现「Archive would refuse this delta: and-machine: target spec does not exist」）
- [x] 2.2 实现：两个在飞 change 产物的 16 处旧名引用按 **design D3 的引用类型**对齐（能力名/路径/delta 正文 → 改新名；"旧名→新名"沿革陈述 → 保留）（验证：两 change 目录内旧名引用仅剩沿革陈述；`openspec validate` 两者均通过）

## 3. 不变量与标准

- [x] 3.1 实现：`skills/and-machine-manage/references/machine-standards.md` §四 新增不变量「skill 内的测试/守卫 [禁止] 写死自身 skill 名（[必须] 由自身位置推导）」，并**绑定** 1.1 的确定性校验（验证：`python skills/_shared/tests/check_norms.py .` 通过；不变量正文引用守卫路径）
- [x] 3.2 文档：`skills/and-machine-manage/SKILL.md` 脚本表同步（列出新增守卫）（验证：`SKILL.md` 含该守卫条目）

## 4. 集成复检

- [x] 4.1 复检矩阵：全量 `bash -n` · 6 个测试 · 新守卫（含负向）· `python skills/_shared/tests/check_skill_residue.py`（I1/I2）· `check_norms.py .` · `openspec validate`（两个在飞 change + 本 change）（验证：除**未解 merge 冲突**相关项（`check_skill_copy_sync`、`and-machine-manage/SKILL.md`）外全部绿；冲突项按名记原因，不计入本 change 失败）
- [x] 4.2 出测试计划与报告（`dev-notes/test-plans/align-machine-refs-to-skill-rename/` 与 `dev-notes/test-reports/align-machine-refs-to-skill-rename/`）（验证：计划与报告齐备、失败=0）
