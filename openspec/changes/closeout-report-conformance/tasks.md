# Tasks

## 1. 模板证据行固定语法

- [x] 1.1 改 `skills/_shared/templates/qualify-report.md`：要点「证据」行由自由文本改为固定语法（`<layer>/<unit> <n> pass` / `e2e <n> case pass` / `checks/<name> rc=<n>` / `<layer> exempt`，多 token 以「、」分隔），加一行示例与填写规则一句（「证据行按固定语法写，供准出前对拍」）。验证：模板内可检出 `unit/<unit> <n> pass` 形态的示例与填写规则句；`check_report_schema.py --type qualify` rc=0（模板骨架模式仍绿，节集合未变）。
- [x] 1.2 同步 `.dsh/skills/_shared/templates/qualify-report.md` 镜像。验证：`check_skill_copy_sync.py` 0 处不一致。

## 2. 真实报告体例断言（先测后实现）

- [x] 2.1 用例先行：`skills/_shared/tests/test_check_report_schema.py` 增例——缺 `档位（profile）` 判红 / profile 取值越界判红 / 重复必填节判红 / 步骤表不足 11 行判红 / 结局取值非法判红 / 步骤 4 缺「可复核 CRITICAL 数」判红 / 步骤 4 为「执行」但同目录无 `consistency-report.md` 判红 / 全合规样例判绿。验证：实现前新增用例红（8 failed / 6 passed，`check_report_body` 尚不存在）。
- [x] 2.2 实现 `check_report_body()`：头部键值解析（D2）、必填节唯一（D3）、步骤表 11 行 + 结局三态（D4）、步骤 4 数字 + `consistency-report.md` 存在性（D5），仅接入 `--report` 分支。验证：2.1 用例转绿；既有 6 例不回归（`pytest test_check_report_schema.py -q` 14 passed 时点）。
- [x] 2.3 实现固定语法解析（D6）与 `--evidence-root` 对拍（D7）：`<layer>/<unit>` 比 `summary.json` 的 `status` 与 `counts.passed`、`e2e` 比 `counts.cases`、`checks/<name>` 比 `rc`；新增 4 例（伪造证据根下计数不符判红 / 相符判绿 / checks rc 不符判红 / 不传 `--evidence-root` 只校语法）。验证：全部转绿（19 passed）；手工跑伪造证据根得报文「证据计数不符 unit/aindops：期望 passed=29，实际 723（…summary.json）」rc=1。
- [x] 2.4 同步 `.dsh/skills/_shared/tests/check_report_schema.py` 与 `test_check_report_schema.py`。验证：`check_skill_copy_sync.py` 0 处不一致（mirrored 2）。

## 3. 调用点命令口径

- [x] 3.1 改 `skills/aind-feature-qualify/references/verify-standards.md` 步骤 10 为 `python skills/_shared/tests/check_report_schema.py --type qualify --report <报告路径> --evidence-root <test-reports>/latest`，并注明「`--evidence-root` 不设隐式默认；只对本轮产出报告执行，历史冻结报告不回改」。验证：按命令字面执行 rc=0（样例报告 + 本迭代 `test-reports/latest` 实测 `[report-schema] OK（1 类）`）；文档内可检出 `--report` 与 `--evidence-root`。
- [x] 3.2 同步 `.dsh/skills/aind-feature-qualify/references/verify-standards.md`。验证：`check_skill_copy_sync.py` 0 处不一致（mirrored 1）。

## 4. F-45 冻结文档口径修正

- [x] 4.1 改 `dev-notes/feature/2026.11.13-closeout-chain-gaps/test-plan.md:25` 散文表：systest「否」→「是」、理由对齐表态段（`:14-16` 的 `needed` 理由）、覆盖列补 R 标识（R-2）。验证：同一文件内表态段（`stance: needed`）与散文表（「是」）无双语义；`git diff` 该行单点替换。
- [x] 4.2 文内追加一行更正注记（含日期 / 人裁依据 / 证据指针）。验证：注记行存在（「更正（2026-12-09）：本表 systest 列原记「否」…按人裁（F-45 复位重派修）就地修正为「是」，证据见本迭代验证报告 systest/andops pass」）。

## 5. 集成校验

- [x] 5.1 全量守卫：`check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_report_schema --type qualify` 逐个 rc=0；`python -m pytest skills/_shared/tests/test_check_report_schema.py -q` 19 passed（全量 `pytest skills/_shared/tests` 904 passed）；`openspec validate closeout-report-conformance` 通过。验证：输出已贴入本轮记录。

## Workflow follow-up

- 准出后由 `aind-feature-admit` 在归档阶段按承接反查关闭台账 F-45 / F-06 / F-166。
- 本 change 与 `checker-consistency` 批（F-177）共用 `check_report_schema.py`：同步主干时若冲突，按函数区（`--report` 分支 vs 模板骨架比对）机械解，并在一致性报告留痕。
