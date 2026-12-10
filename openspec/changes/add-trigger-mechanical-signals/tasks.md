# Tasks

## 1. 映射数据

- [x] 1.1 `norms/agents-defaults.yaml` 新增 `triggers:` 段：`paths` 列表每项含 `match`（仓库根相对 glob，`dir/` 前缀表目录、`*` 单段通配）与 `norms`（规范文件相对路径数组）；覆盖 §2.2 触发层 8 行 + 新增 D-34 的 `AGENTS-norm-authoring.md`（`match: "AGENTS.md"` 与 `"norms/**/AGENTS-*.md"`）；验证：`python -c "import yaml,pathlib;yaml.safe_load(pathlib.Path('norms/agents-defaults.yaml').read_text(encoding='utf-8'));print('ok')"` 输出 ok，且 `python skills/_shared/tests/check_no_loose_defaults.py` rc=0（本段不引入「散落默认值」新红）
- [x] 1.2 映射行逐条对照 §2.2 触发行：验证 —— 写一次性脚本 `temp/verify_triggers.py`（提交前删除，判据 `AGENTS-project.md` §5.2 临时资源纪律），断言 `triggers.paths` 的 `norms` 集合覆盖 `skills/**`、`deploy/**`、`openspec/**`、`dev-notes/**`、`articles/**`、`cli/**`、`norms/**` 七类触碰面，且每项 `norms` 指向的文件真实存在；运行 `python temp/verify_triggers.py` 输出 `ok` 后删除该脚本

## 2. 守卫实现（TDD 配对）

- [x] 2.1 **编写测试** `skills/_shared/tests/test_check_trigger_load.py`：用例覆盖——① 路径命中单条映射；② 路径命中多条（去重后 norms 合并）；③ 未命中任何映射（expected 为空）；④ `declared` 从报告文本按固定格式提取；⑤ `missing = expected - declared`；⑥ 退出码 0（missing 空）/ 1（missing 非空）；验证：`python -m pytest skills/_shared/tests/test_check_trigger_load.py -q` 全绿（实现前应红，实现后转绿）
- [x] 2.2 **实现** `skills/_shared/tests/check_trigger_load.py`：参数 `--paths`（显式）或 `--base`（缺省 `origin/master`，取 `git diff --name-only <base>...HEAD`）；输出 JSON `{expected, declared, missing}`；`declared` 读取 `--report` 指定的报告文件并匹配「触发面加载清单」小节内的规范路径；验证：同 2.1 测试转绿，且 `python skills/_shared/tests/check_trigger_load.py --paths AGENTS.md` 输出含 `norms/core/AGENTS-norm-authoring.md`
- [x] 2.3 边界加固：空 diff / 非 git 目录 / yaml 缺失三种输入分别返回明确 JSON（不抛栈）；验证 `--paths=`（PowerShell 下 `--paths ""` 会被吞成缺参）rc=0 且 `expected: []`，非 git 目录走 `--base` rc=2 带 `git diff` 错误；三条边界均有单测覆盖

## 3. 接入

- [x] 3.1 `AGENTS.md` §2.2 表下加一行指针
- [x] 3.2 `skills/aind-feature-qualify/references/verify-standards.md` 与 `skills/aind-feature-admit/references/integration-standards.md` 报告留痕节各新增一行模板

## 4. 集成验证

- [x] 4.1 全量守卫：`check_norms` rc=0（errors=0 / warnings=11）、`check_no_loose_defaults` rc=0（0 处）、`check_bom_free` rc=0（0 处）、`pytest test_check_trigger_load.py` 8 passed。`check_skill_contracts` 报 2 处旧名命中（`norms/core/AGENTS-glossary.md:63` / `skills/aind-workitem-register/references/ledger-standards.md:51`，`roadmap` 词根）——与 master 基线同值（2026-12-09 实测），非本 change 引入，属既有红留档
- [x] 4.2 实跑一轮：`--base origin/master` 输出 `expected 3 / declared 0 / missing 3（AGENTS-norm-authoring.md，AGENTS-docs-flow.md，AGENTS-workbench.md）`，与 §2.2 触发行手工对照一致（无 report 时 declared 空属预期，rc=1 由 missing 驱动）
- [x] 4.3 回归：`norm-ref-direction` advisory 数未增（`check_norms.py . --format text` 末行 warnings=11，与基线同值）

## Workflow follow-up

- 本批三个 change 齐备后，由迭代 README 页脚声明 `**change 清单**`。
- D-34（`audit-norm-meta-injection`）实现时若新增触发面，本 change 的 `triggers:` 段需同步补行（两 change 同树，顺序可 D-34 先）。
- 归档前按项目准出 / 准入链执行（本 tasks 不承载收口指派）。
