# Tasks

## 1. 规则升格

- [x] 1.1 `norms/core/AGENTS-skill.md` §三 增「入参表上方 [必须] 一行说明（含『加载面零参数』）」义务；改 `:36` 的「散文说明放表之后」为「其余散文说明放表之后」，消除与 I6d 的矛盾。
- [x] 1.2 `skills/_shared/references/skill-input-contract.md:12` 降为指针（不复述义务）。
- [x] 1.3 `check_skill_contracts.py` I6d 的说明与报错文案与 §三 措辞统一。
- [x] 1.4 验收：`python skills/_shared/tests/check_skill_contracts.py` rc=0（现有 28 个 skill 不因措辞调整而新红）；§三 出现「加载面零参数」且 `skill-input-contract.md` 不再复述该义务。
