# Tasks

## 1. 门禁判定实现（TDD）

- [x] 1.1 在 `skills/_shared/tests/test_worktree_merge_check.py` 增补失败用例：证据缺失→`not_executed`、`status=fail`→阻断、`status=pass`→放行、指纹不符→视同未执行、`invalid_skips>0`→`fail`、计划只读本 feature；运行 `pytest skills/_shared/tests/test_worktree_merge_check.py` 确认新用例先失败
- [x] 1.2 实现 `summary.json` 读取与状态判定，移除正文 `parse_failures` 解析路径；运行同一测试文件，确认 1.1 用例转绿
- [x] 1.3 实现代码树指纹（`git ls-tree -r HEAD` 剔除 `dev-notes/test-reports/` 后取哈希）；用临时仓库验证「改代码→指纹变、只改证据目录→指纹不变」
- [x] 1.4 修 `plan_text_of()` 按 feature 限定计划范围；用两个 feature 的计划文件验证互不污染
- [x] 1.5 运行 `pytest skills/_shared/tests/test_worktree_merge_check.py` 全绿，且原有用例无删改遗漏

## 2. 测试规范重写

- [x] 2.1 重写 `norms/AGENTS-test.md` §一：义务锚点改为应用（含无部署域退化）、层按替身边界定义、删除「跨组件」表述、写明义务 2N+1 与「义务/激活分离」；运行 `python skills/_shared/tests/check_norms.py` 通过
- [x] 2.2 改写 §3.1 测试计划：补强制声明要求（按「层 × 应用」声明需要与否）；`check_norms.py` 通过
- [x] 2.3 改写 §3.2 测试报告：`summary.json` + `report.md` 双面、三态、`null` 语义、跳过须有理由、未执行不得以缺省表达；`check_norms.py` 通过
- [x] 2.4 在 `norms/agents-defaults.yaml` 增补证据目录默认（`latest/<层>/<应用>/` 与 `runs/<时间戳>-<指纹前 7 位>/`）；运行 `python skills/_shared/tests/check_no_loose_defaults.py` 通过
- [x] 2.5 更新 `skills/_shared/templates/test-report.md` 使字段与 §3.2 逐项对应；用一份样例 `summary.json` 对照检查字段无缺失

## 3. 部署域契约增补

- [x] 3.1 在 `norms/AGENTS-deploy.md` §三 增补 `test` 证据动词（层 / 应用入参、退出码语义、证据落点），并把 `smoke` 定位为快速档读面；`check_norms.py` 通过
- [x] 3.2 核对 §三 动词列表与 §七 就绪三态、§八 清理归属三处的动词名一致（`grep` 动词名逐处确认，无未定义动词）

## 4. skill 行为正文同步

- [x] 4.1 同步 `skills/and-feature-qualify/references/verify-standards.md` §六 报告体例、§七 停止纪律、档位表到新证据契约；运行 `python skills/_shared/tests/check_skill_self_ref.py` 通过
- [x] 4.2 同步 `skills/and-feature-admit/references/integration-standards.md` §三 G3 判据、§九 集成验证、档位表到新判定（读状态与指纹，不解析正文）；`check_skill_self_ref.py` 通过
- [x] 4.3 在仓库根执行 `and update` 同步 `.opencode/skills/` 运行期副本；运行 `python skills/_shared/tests/check_skill_copy_sync.py` 通过

## 5. 集成验证

- [x] 5.1 运行 `openspec validate unify-test-evidence-contract --strict`，确认两条 delta 需求与场景格式通过
- [x] 5.2 构造四态证据目录（`pass` / `fail` / `not_executed` / 指纹过期）各跑一次门禁，确认四种判定与理由文案符合 §三 判据
- [x] 5.3 运行 `pytest skills/_shared/tests` 与全部 `check_*.py`，确认无回归

## Workflow follow-up

- 归档前按项目评审要求复核规范与 skill 正文的一致性。
- 下游项目（如 myagent 的 `deploy/`）按新契约改造，另开独立 change，不并入本变更。
