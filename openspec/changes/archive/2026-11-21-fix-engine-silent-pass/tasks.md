# Tasks

## 1. F-56 BOM 解码修复

- [x] 1.1 `engine.py` `main()` 被检文件解码改 `utf-8-sig`（`raw` 保持原字节不动），验证：现有 `tests/test_engine.py` 全绿（`python -m unittest skills.and-article-validate.tests.test_engine`，无 BOM 用例行为零变化）
- [x] 1.2 补回归用例：BOM + `## 二级标题` 输入下 `^## ` 规则 1 命中、`heading_sequence` 非 0（对照台账实测形态），验证：新用例通过且无 BOM 同文结果一致

## 2. F-55 锚定校验与文档化

- [x] 2.1 `engine.py` `run()` 机器规则分派处加 `regex_line_scan` pattern 自锚定校验（不以 `^` 开头 → coverage_gaps 追加 id + reason），验证：未锚定 pattern 用例（行中 TODO → findings 空 + gaps 含规则 id）通过
- [x] 2.2 补对照回归用例：自锚定 pattern（`^.*TODO`）命中且 gaps 无该规则，验证：用例通过
- [x] 2.3 `SKILL.md` 原语表 `regex_line_scan` 行补锚定语义与 gap 行为说明，验证：SKILL.md 通读无歧义、表行与 engine 行为一致

## 3. 收口验证

- [x] 3.1 用带 BOM 的真实文章跑一次完整校验（`python skills/and-article-validate/engine.py <文章> --ruleset <规则集>`），验证：报告 findings 与无 BOM 版本一致、无异常
- [x] 3.2 全量单测回归 + 副本同步检查（`check_skill_copy_sync` 末次内容提交后复跑），验证：单测全绿、副本 rc=0

## Workflow follow-up

- 按 and-feature-qualify 走准出（三件套由 and-iteration-draft 从 change 工件派生）。
- 目标项目部署副本经 `and update` 再生；下游副本滞后窗口按现状接受。
