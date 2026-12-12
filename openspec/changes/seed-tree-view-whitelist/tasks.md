# Tasks

## 1. 取值面补种（`norms/agents-defaults.yaml`）

- [ ] 1.1 `audit.tree_view` 段补 `whitelist:` 键：落点在 `exclude` 键之后（文件尾），键缩进恰 4 空格，段内 6 空格 `pattern: "..."` 行三条——`cli/templates/**` / `skills/_shared/templates/**` / `skills/_shared/references/declaration-contract.md`，格式严格按 `tree_view.py:98-100` 解析形态（design D2）；验证：yaml 解析绿（`python -c "import yaml,io;yaml.safe_load(io.open('norms/agents-defaults.yaml',encoding='utf-8'))"` rc=0）且 `python -c "import sys;sys.path.insert(0,'skills/aind-project-audit/scripts');from tree_view import load_config;from pathlib import Path;print(load_config(Path('.'))[0]['whitelist_patterns'])"` 输出恰 3 条
- [ ] 1.2 `exclude` 键补 `- "cli/node_modules/"`：按路径段前缀形态落值（非 `**` glob，exclude 匹配语义见 design D3）；验证：yaml 解析绿 + 1.1 的实跑中节点集不再含 `cli/node_modules/` 下文件

## 2. 格子注记随行（`norms/core/AGENTS-audit.md`，条件任务）

- [ ] 2.1 C7 格（`AGENTS-audit.md:111`）状态补「白名单已就位」解阻注记；C4 格视 3.1 实跑归零结果补豁免就位注记；`:40` 声明句不动、判据正文（§2.1）不动；验证：check_norms rc=0。注：若 apply 阶段探查认定注记无必要，在本 checkbox 处记因跳过（design D4 允许）

## 3. 实跑验证（豁免 / 排除归零）

- [ ] 3.1 实跑 `python skills/aind-project-audit/scripts/tree_view.py --root . --format text`：孤立候选由 29 → 0——Q-4 四类按裁决案1归零（`cli/node_modules` 7 件排除 + `cli/templates`、`skills/_shared/templates`、`declaration-contract.md` 豁免），报告抽检 `whitelisted=true` 标注在场（不允许仅以 yaml 解析通过即验收，防静默空表）；验证：输出孤立 finding=0，命令输出按 apply 所在迭代的 test-reports 约定落盘
- [ ] 3.2 守卫回归触碰面：check_norms（覆盖 `agents-defaults.yaml` 取值段变更与 `AGENTS-audit.md` 注记）；验证：rc=0，输出逐条贴入 apply 记录

## Workflow follow-up

- 归档与本批其他 change 走 `aind-feature-qualify` → `aind-feature-admit` 主链；F-212 台账行的关闭注记交 admit 台账复核承载。
- 下轮 `aind-project-audit` 复审：C4 复跑（台账关闭行所属格子必跑）、C7 白名单解阻后首跑；树快照基线随下轮审计重跑刷新。
- (c) 类引擎建边精度问题（行内反引号引用不建边、仅 markdown 链接建边）单独立项追踪，本 change 不承载。
