# Tasks

## 1. 检查器实现（`skills/_shared/tests/check_norms.py`）

- [x] 1.1 实现检查器入口：接受规范体系根，经根 `AGENTS.md` §二 枚举成员（不写死 `norms/`），输出 JSON（`normRoot`/`findings[]`/`summary`）与 exit code；验证：对当前规范体系运行输出合法 JSON 且 `summary.errors=0`
- [x] 1.2 实现 ① 层归属双向一致（依据 §六.1）；验证：构造「目录有而 §二 无 / §二 有而目录无」样本报 error 且非零退出，现状 0 error
- [x] 1.3 实现 ② 引用目标存在 + `§x.y` 锚可解析（依据 §六.4）；验证：注入失效文件引用与失效章节锚样本报 error，现状 0 error
- [x] 1.4 实现 ⑥ 元数据齐全且不重复（依据 §六.2）；验证：对缺「版本」/重复「最后更新」样本报 error，现状 0 error
- [x] 1.5 实现 ⑦ 加粗模态、散文 `SHALL`/`MUST`（豁免语言 §七 RFC2119 表、反引号 token、fenced code block）、`CRITICAL`/`IMPORTANT`/`WARNING` 强调词（依据 §六.3、语言政策 §四）；验证：注入样本报 error，且对 `AGENTS-language.md` §七 与反引号 token 不误报，现状 0 error
- [x] 1.6 实现 ④ 章号连续性（跳过 fenced block，依据 ④ 通用项口径）；验证：注入子节号错位样本报 error，现状 0 error
- [x] 1.7 在脚本内落「检查 ↔ 规范依据」映射表，并在文件头注明落点归属（避免与 §六 落点表漂移）；验证：映射表覆盖全部检查、无未映射检查（人工核对或断言）

## 2. 声明与 Step 1 落法

- [x] 2.1 在根 `AGENTS.md` §六 增一行检查器声明（固定锚短语 + 路径 + 用途），路径为唯一声明处；验证：`grep` 锚短语命中且路径与 `skills/_shared/tests/check_norms.py` 一致
- [x] 2.2 改写 `skills/and-norm-audit/SKILL.md` Step 1 为发现协议（读声明 → 相对规范体系根解析 → 绝对路径运行 → 消费 JSON），并保留「找不到声明则声明缺位、不以 AI 假判确定性项」；验证：Step 1 文本含四步协议与缺位处理分支
- [x] 2.3 核对 `skills/and-norm-audit/references/audit-dimensions.md` 是否需补「确定性检查器」指针，如需则同步；验证：文档中 ①/⑥/⑦ 与部分 ② 的确定性来源与检查器实现一致

## 3. 闸门接线

- [x] 3.1 新增 `skills/_shared/tests/test_check_norms.py` 薄封装（调 `check_norms.py` 并断言 exit 0）；验证：`python -m pytest skills/_shared/tests -q` 通过且包含该用例
- [x] 3.2 刷新运行期副本：跑 `and update` 同步 `.opencode/skills/_shared/`；验证：`python skills/_shared/tests/check_skill_copy_sync.py` 报 0 不一致

## 4. 集成校验

- [x] 4.1 对当前规范体系整体跑检查器并记录结果（预期 `summary.errors=0`）；验证：命令输出 errors=0
- [x] 4.2 用 `and-norm-audit` 对当前规范体系跑一次，确认 Step 1 走脚本路径并产出确定性结果（而非「等价 lint 兜底」）；验证：审计报告 Step 1 显示检查器 JSON 结果
- [x] 4.3 闸门反向验证：临时注入一处确定性违规（如改一处元数据），确认收口套件将其拦下，随后还原；验证：`python -m pytest skills/_shared/tests -q` 在注入态失败、还原态通过
