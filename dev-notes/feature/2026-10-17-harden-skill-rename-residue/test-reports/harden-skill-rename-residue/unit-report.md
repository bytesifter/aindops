# 单元测试报告：harden-skill-rename-residue

- **范围**：CLI 存在谓词（`listSourceSkills`）行为、残留探测检查器、既有确定性契约检查器；本地零依赖。
- **命令**：`python -m pytest skills/_shared/tests/test_check_skill_residue.py`；`python skills/_shared/tests/check_skill_residue.py`；`python skills/_shared/tests/check_skill_copy_sync.py`；`python skills/_shared/tests/check_norms.py . --format text`；CLI 行为夹具（见下）。
- **用例数**：15（pytest 8 + 确定性检查器 3 + CLI 行为 scenario 4）
- **通过**：15
- **失败**：0
- **覆盖率**：不适用（CLI 无测试框架；以行为观测为据；`check_skill_residue` 两条不变量经临时夹具正反例覆盖）
- **关键风险**：见文末。

## 一、确定性检查器

| 检查器 | 结果 | 备注 |
|--------|------|------|
| `check_skill_residue.py`（新增） | pass | 残留探测：0 处命中（I1 空壳 skill + I2 悬空 and-* 能力 spec） |
| `check_skill_copy_sync.py` | pass | `skills/` ↔ `.opencode/skills/` 副本 0 处不一致 |
| `check_norms.py .` | pass | 规范一致性 errors=0 warnings=0（含 `AGENTS-skill.md` 改名纪律与元数据） |

## 二、残留探测夹具（pytest，8 passed）

| 用例 | 覆盖 | 结果 |
|------|------|------|
| `test_clean_repo_passes` | 真实仓薄封装（收口套件覆盖） | pass |
| `test_hollow_skill_detected` | I1 正例：`skills/and-foo/` 缺 `SKILL.md`（含 `__pycache__`） | pass |
| `test_hollow_in_dot_opencode_detected` | I1 正例：`.opencode/skills/and-bar/` 空壳 | pass |
| `test_shared_and_real_skill_not_flagged` | I1 反例：`_shared` 与真实 skill 不误报 | pass |
| `test_dangling_spec_detected` | I2 正例：`and-retired-cap` 能力 spec 无对应 skill | pass |
| `test_non_and_spec_exempt` | I2 反例：`andops-cli` / `exec-env` 豁免 | pass |
| `test_clean_fixture_all_green` | 正反例混合全绿 | pass |
| `test_root_defaults_to_repo` | ROOT 解析 | pass |

## 三、CLI 行为夹具（对齐 `specs/andops-cli/spec.md` 四条 scenario）

**夹具设置**：源侧 `skills/and-foo/` 仅含被忽略产物 `__pycache__/dummy.pyc`（模拟改名残留空壳）；目标为临时目录（已清理，不污染仓库）。运行 = 以新构建的 CLI（`cli/bin/and.js update --repo <源仓> --yes`）。原始证据见 `cli-verify.log`。

| scenario | 观测 | 结果 |
|----------|------|------|
| registry 生成现行 skill 命令 | 运行 1：目标 `.opencode/commands/` 含 `and-env-tidy.md`；清单含 `and-env-tidy` | pass |
| registry 不生成已退役 skill 命令 | 运行 1：目标 `.opencode/commands/` 无 `and-worktree-*.md` | pass |
| **and- 目录缺 SKILL.md 不视为 skill**（新增） | 运行 1：源侧 `and-foo/`（无 `SKILL.md`）→ 无 `and-foo` 的「已部署 / 已拷贝」行；目标无 `commands/and-foo.md`、无 `.opencode/skills/and-foo/`；清单不含 `and-foo` | pass |
| **缺 SKILL.md 的 and- 目录由 update 反向清理**（新增） | 运行 2：目标预置幽灵 `commands/and-foo.md` + `.opencode/skills/and-foo/tests/` → CLI 报「prune：已清理 command and-foo.md」「prune：已清理 skill and-foo/」，二者消失 | pass |

> 说明：`and-foo` 为中性夹具名（不用真实旧名，避免污染旧名终检）。

## 四、关键风险

1. **缓存/夹具卫生**：CLI 行为夹具的临时目标与源侧空壳已删除；`cli/node_modules` 为 junction（被 `.gitignore` 忽略），不入库。
2. **`opencode` 校验 INFO**：删除幽灵 spec 后，`openspec validate --all` 报两条 INFO（归档 change 的 MODIFIED delta 目标 spec 不存在）——属归档记录，不影响校验通过（17 passed / 0 failed）。
3. **CLI 无自动化测试框架**：`and-foo` 场景以行为观测为据，未落为回归测试；后续若引入 CLI 测试框架，宜把这些 scenario 固化。
