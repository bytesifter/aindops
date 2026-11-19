# 迭代测试计划：skill-independence

本文件按 `skills/_shared/templates/dev-notes/test-plan.md` 模板结构填写（三段契约；受众：机器读面 = 骨架 fence 含 test-stances 表态段，人读面 = 正文，交接面 = 无）。外层骨架 fence 用 4 反引号，内层 test-stances 为 3 反引号。

````markdown
# 迭代测试计划：skill-independence

- 分支：feature/split-skills-single-mode
- 批次：2026.11.19

## 覆盖取舍

- 本轮改动集中在 `skills/` 结构（目录 / SKILL.md / mode 行 / 命名）、`norms/` 与 `docs/`，无运行时代码与入口动词变更；验证面以静态守卫为主。
- 三层（unit / systest / e2e）均无被测行为：拆分不改任何 skill 的执行逻辑，只改「有哪些入口、叫什么、怎么被校验」。
- 静态面：`check_skill_contracts`（目录 / name / 旧名 / mode 表 / 章结构）、`check_skill_residue`（无空壳）、`check_skill_copy_sync`（镜像逐字节）、`check_norms`、`check_docs`。
- 覆盖映射（需求 → 验证面）：R-1 → 28 目录与 mode 表（check_skill_contracts）；R-2 → 无 act 目录 / mode 行（contracts + residue）；R-3 → 旧名扫描 0 命中与动作段动词（contracts）；R-4 → 规范改写（check_norms）；R-5 → harvest 标准无「消费」条、ledger 标准含判型 / 查重（抽验）；R-6 → draft skill 结构（contracts）；R-7 → 无 and-version-release 目录、skill-map 占位行；R-8 → skill-map 与 28 目录一致（语义对拍）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "无运行时代码改动：拆分只改 SKILL.md 结构与命名，ledger.py / harvest 无脚本逻辑变更"
  - layer: systest
    stance: not_needed
    reason: "无入口动词与部署面变更：deploy.sh 与目标机零改动"
  - layer: e2e
    stance: not_needed
    reason: "不涉及集群 / 部署行为；目录、命名、旧名与镜像一致性由静态守卫覆盖"
```

## 通过标准

- `check_skill_contracts.py` / `check_skill_residue.py` / `check_skill_copy_sync.py` / `check_norms.py <仓库根>` / `check_docs.py` 全部 rc=0。
- `skills/` 的 28 个 `and-*` 目录 = `.dsh/skills/` 28 个目录 = `.dsh/.andops-manifest.json` 清单 = `docs/reference/mode-matrix.md` 28 行。
- 旧名扫描 0 命中（`retired-names.yaml` 4 条生效）。
- `docs/reference/skill-map.md` 与 28 目录逐名一致；占位区不含 `and-` 目录名、不含 `/` 命令形态。
- 改动后 `openspec validate --strict` 对本轮 change 全绿。
````
