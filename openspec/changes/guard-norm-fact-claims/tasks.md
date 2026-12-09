# Tasks

## 1. 规范面：版本分派与计数示例

- [ ] 1.1 改写根 `AGENTS.md` §六.2 版本格式分派：结尾「最后更新 / 版本」只约束规范正文 / 标准 / `docs/`；`skills/**/SKILL.md` 版本唯一锚 = frontmatter `version`（`x.y.z`），不要求结尾字段。验证：grep 该条含「frontmatter」且不再把 skill 文件列进「结尾必备」，`check_norms.py` 仍绿
- [ ] 1.2 改 `norms/core/AGENTS-skill.md` §7.2：删除「14 / 16 / 17」计数示例，改为「[禁止] 在本文件维护第二份清单或计数」。验证：`grep -n "14 / 16 / 17" norms/core/AGENTS-skill.md` 0 命中
- [ ] 1.3 删三份双锚 `SKILL.md` 页脚（`aind-feature-assess` / `aind-requirement-harvest` / `aind-worktree-audit`）。验证：29 份 `SKILL.md` 中 `^**最后更新**` 0 命中，frontmatter `version` 29/29
- [ ] 1.4 刷新 `docs/reference/mode-matrix.md`、`docs/reference/skill-map.md` 页脚日期到正文末次改动所属日期。验证：`git log -1 --format=%cs -- <文件>` 与页脚日期一致（人工复核）

## 2. 计数断言改造（`check_norms.py`）

- [ ] 2.1 抽声明位常量（`SKILL_COUNT_DECLARATION = docs/reference/mode-matrix.md`）并改为「文件缺失 → `note`、无计数声明 → `note`、有声明且与目录数不符 → `error`」。验证：临时目录构造「无 mode-matrix 的规范根」→ `rc=0` 且 findings 内含 note
- [ ] 2.2 保留强断言语义。验证：临时目录构造「声明 30 / 实际 29」→ `error` 且 `rc=1`
- [ ] 2.3 更新 `test_check_norms.py`（或拆出的计数用例）覆盖 note / error 两态。验证：`python -m pytest skills/_shared/tests/test_check_norms.py -q` 全绿

## 3. 路径守卫 `norm-path-existence`（首版 warning）

- [ ] 3.1 实现规则：扫描 `norms/**/*.md` 反引号内仓内前缀路径（`norms/` `skills/` `docs/` `cli/` `deploy/` `dev-notes/` `openspec/`），去 `#锚` 与 `:行号`，多基址解析；白名单闭集（`norms/project/`、`norms/business/` 外置层；行内含「示例 / 如 / 例如」）；`norms/defaults/` 记 `note`（退役层名）。验证：`python skills/_shared/tests/check_norms.py .` 输出该规则命中数 = 11 且其中退役层为 note
- [ ] 3.2 新增单测覆盖四条路径：存在 / 外置层豁免 / 示例标记豁免 / 退役层 note。验证：新增测试全绿，且断言白名单常量集合（防滥用）

## 4. 存量清理与转 error

- [ ] 4.1 清 `norms/defaults/` 引用（`norms/core/norm-ownership-contract.md` 两处）。验证：`grep -rn "norms/defaults" norms/` 0 命中
- [ ] 4.2 修 `skills/_shared/norms_resolver.py` docstring 层目录为 `core / flow / team`。验证：`grep -n "defaults" skills/_shared/norms_resolver.py` 0 命中，且搜索序未变
- [ ] 4.3 白名单外不存在路径清零后把规则转 `error`。验证：`python skills/_shared/tests/check_norms.py .` `rc=0`、`summary.errors=0`

## 5. 收尾

- [ ] 5.1 全量守卫回归。验证：`check_norms.py .` / `check_docs.py` / `check_contracts.py` / `check_skill_contracts.py` 均 `rc=0`
- [ ] 5.2 change 校验。验证：`openspec validate "guard-norm-fact-claims" --type change` `rc=0`

## Workflow follow-up

- 准出与准入按项目流程执行（`aind-feature-qualify` / `aind-feature-admit`），本文件不重复其步骤。
- 归档前确认 `check_norms` 与单测在合并后 master 侧复跑仍绿。
