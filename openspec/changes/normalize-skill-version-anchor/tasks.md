# Tasks

文档影响：本 change 只复位取值与加机械断言，`norms/` 与 `docs/` 均不改（形态的规范措辞裁决归 F-112），故豁免文档任务——判据：`norms/core/AGENTS-docs.md` §三 变更-文档映射对「声明面取值修复」无 docs 任务。

## 1. 形态断言（测试先行）

- [x] 1.1 编写用例（并入 `skills/_shared/tests/test_check_skill_contracts.py`）：临时 skill 目录四态——`version: 0.1.1`（清白）/ `version: .0.1.1`（前导点红）/ `version: 0.1`（两段红）/ `version: 0.1.1.1`（四段红），另一例缺 `version` 字段（红）；验证：`python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` 此刻为红（断言未实现）
- [x] 1.2 实现断言 `skills/_shared/tests/check_skill_contracts.py`：定义单点常量 `_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")`，在 `frontmatter_issues()` 内校验 `version` 字段，错误消息写「version 形态非法（须 x.y.z）：<值>」；验证：1.1 用例转绿，且 `python skills/_shared/tests/check_skill_contracts.py .` 此时**报出 25 份畸变**（红属预期——取值尚未复位）

## 2. 取值复位（源码树）

- [x] 2.1 复位 `skills/and-*/SKILL.md` 25 处 `version`：只删前导点，数字不动（`.0.4.1` → `0.4.1`）；验证：`grep -rn "^version: \." skills` 命中 0，且 `git diff` 对每份显示仅首字符变化
- [x] 2.2 复核 6 份合法值未被改动、未提任何数字；验证：`git diff --stat` 只含 25 份文件，`and-env-tidy` / `and-feature-discard` / `and-iteration-draft` 三份 `git diff` 为空
- [x] 2.3 源码树断言转绿；验证：`python skills/_shared/tests/check_skill_contracts.py .` rc=0

## 3. 镜像同步（副本树）

- [x] 3.1 跑 `python skills/_shared/local_copy_sync.py` 再生 `.dsh/skills/`；验证：`python skills/_shared/tests/check_skill_copy_sync.py .` rc=0，且 `grep -rn "^version: \." .dsh/skills` 命中 0
- [x] 3.2 复核同步未带入本迭代其它 change 的差异；验证：`git status --porcelain` 中 `.dsh/skills/` 的改动文件集与第 2 组的 25 份一一对应，多出一个文件即停下报告

## 4. 复核

- [x] 4.1 逐份对拍并留痕：56 份 `SKILL.md` 的 `version` 全部满足 `x.y.z`，统计「合法 56 / 畸变 0」；验证：结论写入本迭代 `test-reports/consistency-report.md`
- [x] 4.2 六检查器全绿；验证：`check_norms.py` / `check_norm_map.py` / `check_core_snapshot.py` / `check_docs.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 均 rc=0

## Workflow follow-up

- 归档阶段由 `and-feature-admit` 关闭台账 F-123。
- 承接项：根 `AGENTS.md` §六.2「skill 文件为 x.y」与本 change 落定的 `x.y.z` 的措辞张力由 F-112（`clarify-skill-file-version-format`）裁决；若裁为 `x.y`，回调面 = `check_skill_contracts.py` 的 `_VERSION_RE` 一处 + 56 份取值。
