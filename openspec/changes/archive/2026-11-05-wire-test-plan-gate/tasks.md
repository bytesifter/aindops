# Tasks

## 1. 指纹排除面扩展（共享引擎 B1）

- [x] 1.1 `skills/_shared/worktree_merge_check.py`：`FINGERPRINT_EXCLUDES` 追加 `dev-notes/test-plans/` 与 `dev-notes/governance/`，同步更新常量注释与 `code_fingerprint` docstring（剔除非被测产物：证据 / 测试计划 / 收口报告）。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -k fingerprint` 全绿。
- [x] 1.2 `skills/_shared/tests/test_worktree_merge_check.py`：扩展 `test_code_fingerprint_ignores_evidence_dir` 或新增用例——计划目录新增 / 治理目录新增不改指纹；`skills/` 下文件变更仍改指纹。验证：新断言先红后绿（改前跑一次确认旧实现按预期失败）。
- [x] 1.3 引擎完整回归：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全量通过，确认排除面扩展不破坏 G3 其余判定路径（表态解析 / 份数对账 / skip 语义）。

## 2. skill 标准与规范同步（B2 + 文档面）

- [x] 2.1 `skills/and-feature-qualify/references/verify-standards.md` §二（前置门禁）：增加计划读面——查 `dev-notes/test-plans/<change>/README.md` 内嵌 ` ```test-stances ` 表态段；三态语义与 `norms/AGENTS-test.md` §1.3 逐字对齐（needed / not_needed 理由非空 / 段或层缺失视同 needed）；缺失 → 提示补写指引 + 一致性报告留痕，不阻断。验证：读回 §二 对照 specs/and-feature-qualify delta 四条 requirement 逐条有对应条款。
- [x] 2.2 同文件 §三（层装配）：落优先级链「显式输入 > 计划表态 > skill 默认」，含显式输入偏离表态 [必须] 留痕、计划缺失回落默认并留痕。验证：读回 §三 与 delta 层装配优先级链 requirement 一致。
- [x] 2.3 同文件元数据递增：版本 2.2 → 2.3、最后更新改本轮日期。验证：文件尾版本字段为 2.3。
- [x] 2.4 `skills/and-feature-qualify/SKILL.md`：执行步骤同步计划读面（前置门禁步骤补读计划表态、装配步骤按 §三 优先级链）。验证：SKILL.md 步骤与 verify-standards §二/§三 无矛盾表述。
- [x] 2.5 `skills/and-feature-admit/references/integration-standards.md`：§三 G3 判据处加一行排除面指针（引用 `norms/AGENTS-test.md` §3.2，[禁止] 复制语义），版本 2.5 → 2.6 + 更新日期。验证：版本字段 2.6，排除面语义仅出现在 AGENTS-test。
- [x] 2.6 `norms/AGENTS-test.md` §3.2：指纹语义一句扩展（「排除证据目录自身」→「排除证据目录自身、测试计划目录与治理报告目录等非被测产物」）+ 元数据更新。验证：`python -m pytest skills/_shared/tests/ -k consistency` 中 docs-consistency 相关断言通过。

## 3. 镜像同步与全量回归

- [x] 3.1 `skills/_shared/local_copy_sync.py` 镜像同步（改动命中 `skills/` 必跑），同步 `.opencode/skills/` 副本。验证：同步后 `.opencode/skills/` 下两个标准文件与 `skills/` 源一致（比对指纹排除清单与版本号字符串）。
- [x] 3.2 全套件回归（12 套件：andops unit / cli unit / systest / e2e / docs-consistency 等），按各套件标准入口执行。验证：全部 pass，新指纹下产出 `summary.json`（本次代码变更本身按新算法取证）。（本地口径完成：pytest 16 模块 150 例全绿、11 项契约检查 exit 0、norms 校验 errors=0、真实树新算法指纹 `64b0e986` 计算并生效确认；entry-contract / systest / e2e 为目标机专属套件、正式 `summary.json` 由目标机收集方产出（§3.2 禁手写）——均按设计归 qualify 流程，见 follow-up。）

## Workflow follow-up

- 落地后的下一轮 qualify/admit 按新语义执行：滞留分支 `feature/add-host-liveness-probe` 与 `feature/add-reclaim-reference-and-evidence` 补测试计划 + 按新算法重取证后过闸（属收口流程，不在本 change 跟踪内）。
- 变更归档走 and-feature-admit 常规流程。
