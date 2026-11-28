# Tasks

## 1. 默认值面（`layout.docs`）

- [x] 1.1 `norms/agents-defaults.yaml` 的 `layout.docs` 树在 `technical/` 之后、`concepts/` 之前插入 `reference/` 行（注明「参考文档——查表用，含 `contracts/` 子层」）；验证：`python skills/_shared/tests/check_declaration_keys.py .` 与 `python skills/_shared/tests/check_norms.py .` 均 rc=0，且 `python -c "import yaml,pathlib;yaml.safe_load(pathlib.Path('norms/agents-defaults.yaml').read_text(encoding='utf-8'))"` 成功
- [x] 1.2 复核 `layout.docs` 行集与 `AGENTS-docs.md` §1.2 层 2 枚举的差集为空；验证：逐行对读两处并把差集结论写入本迭代 README 的「实施记录」节（`consistency-report.md` 是准出阶段 openspec 一致性核对的产物，实施期不改该文件）

## 2. 项目 context 面

- [x] 2.1 `openspec/config.yaml` 的「参照系」行在 `docs/` 后补 `technical/`、`concepts/`、`reference/contracts/`；验证：`openspec context --json` 返回 `root.path` 非空，且 `openspec list --json` 正常输出
- [x] 2.2 复核 context 未复述 §1.2 的必建 / 条件必建规则（只列落点）；验证：与 `norms/core/AGENTS-docs.md` §1.2 对读，`context` 段内零命中「必建」「条件必建」形态

## 3. 集成复核

- [x] 3.1 三个 checker 全绿并把差集结论与四落点（`AGENTS-docs.md` §1.2 / `docs/README.md` 类型表 / `layout.docs` / `config.yaml`）的一致性结论写入本迭代 README 的「实施记录」节；验证：`check_norms.py` / `check_docs.py` / `check_declaration_keys.py` 三个命令均 rc=0

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-152 与 F-128（F-128 的裁决依据记为本 change 与规范正文 `AGENTS-docs.md:31` / `:122`）。
