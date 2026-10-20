# Tasks

> 前置：`fix-qualify-completeness-gate-determinacy` 的 13/13 任务已完成但未归档，且其 proposal 使用旧路径 `and-qualify`。开工前先经 `and-feature-admit` 归档，或确认其编辑已在 master；避免与本 change 同段并行。
> 证据：本 change 改 skill 编排与规范归属，验证以检查器、pytest、人工三轴复核为准；不运行目标机部署。
> 引用基准：下述 `norms/...` 路径按 AndOps 仓库根解析。

## 1. 共享契约与检查器骨架（TDD 红）

- [x] 1.1 新建 `skills/_shared/references/verification-pipeline.md`：写偏序（`unit < build < up < systest < e2e`）、前置闭包（有效证据 / 同 `code_fingerprint`）、失败即停、证据产出点；层 / 义务 / 证据形状 / 动词 / 就绪 / 安全语义全部指针到 `AGENTS-test.md` §1.1 / §1.2 / §3.2 / §4.3、`AGENTS-deploy.md` §三 / §七、`safety-redlines.md`；头部声明「引用基准：AndOps 仓库根」与「本文件不复述」。验证：文件存在；人工核对四段齐全且语义段均为指针（`grep -n "2N+1\|summary.json"` 无正文定义）。
- [x] 1.2 新建 `skills/_shared/tests/check_verification_pipeline.py` 与 `test_check_verification_pipeline.py`：断言契约存在且含四段；qualify / admit 引用契约；skill 不再出现当前文本的旧顺序句（`verify-standards.md` 步骤 6 / 7 的 build-before-unit 步骤块；`integration-standards.md` §九 的「`build` / `up`，再经入口 `test --layer` 运行**完整测试**（unit + 系统内 + e2e」原句）；契约步骤覆盖 deploy `test --layer` 取值。验证：先跑 `python -m pytest skills/_shared/tests/test_check_verification_pipeline.py -q`，契约断言绿、skill 断言红（记录红项，作为 2 / 3 的目标）。
- [x] 1.3 在 `docs/architecture/README.md` 的检查器说明处登记新检查器（与 `check_norms.py` / `check_skill_copy_sync.py` 并列）。验证：文档含新命令，且 `python skills/_shared/tests/check_verification_pipeline.py` 可运行。
- [x] 1.4 在 `skills/_shared/references/base-definition.md` 的「相关文件」加入契约指针（若已有相关文件段）。验证：链接可解析；`python skills/_shared/tests/check_base_definition.py` 退出 0。

## 2. qualify（转绿）

- [x] 2.1 改 `skills/and-feature-qualify/references/verify-standards.md`：把步骤 6 / 7 收成「按 `verification-pipeline.md` 执行验证」；unit 在当前 worktree 先跑（不等待目标机 / setup），再 build / up；删除内联的 build-before-unit 顺序；保留 `layers` 档位到步骤状态的映射。验证：新检查器 qualify 断言绿；人工核对步骤表不再出现 build-before-unit。
- [x] 2.2 改 `skills/and-feature-qualify/SKILL.md` 的「分层测试」义务：改为「按契约执行；unit 先跑」，删除内联顺序；证据落点句保留（证据副本另立 change）。验证：新检查器 qualify 断言绿；旧步骤块原句无命中。
- [x] 2.3 在 verify-standards 的档位段补「`layers` 子集对前置封闭；不适用层记 `not_applicable`，不删节点」。验证：与契约 D1 表一致；新检查器步骤覆盖断言绿。

## 3. admit（转绿）

- [x] 3.1 改 `skills/and-feature-admit/references/integration-standards.md` §九（并清理 G3 中的执行顺序句）：集成验证引用契约；删除 build / up -> 完整测试的内联顺序；G3 字段与清理流程保持指针，不复制。验证：新检查器 admit 断言绿；§九旧原句无命中。
- [x] 3.2 改 `skills/and-feature-admit/SKILL.md` 的集成验证义务：引用契约；把 `smoke` 档位改名为 `unit-only`（入口 `smoke` 动词不动），同步所有引用。验证：`grep -n "smoke" skills/and-feature-admit` 仅命中入口动词语境；新检查器 admit 断言绿。
- [x] 3.3 在 integration-standards 的档位段补 `delivery` / `unit-only` -> 步骤状态映射。验证：与契约一致；新检查器绿。

## 4. 规范修剪

- [x] 4.1 改 `norms/AGENTS-test.md` §4.3：保留 unit 先于 build、失败即停、[禁止] 继续构建生产镜像、unit 镜像 != 生产镜像、systest 跑构建产物；删除五步序列；删除 §1.2 中与 §4.3 重复的「便宜在前」`[推荐]`。验证：`python skills/_shared/tests/check_norms.py . --format text` 0 错；契约仍含全部约束指针。
- [x] 4.2 改 `norms/AGENTS-deploy.md` §三：删除 `test --layer unit` 的 `[推荐] 构建前执行（见 §4.3）`；保留「unit 不依赖环境」与动词 / 退出码 / `--app` 接口。验证：check_norms 0 错；该行不再含 `[推荐]` 顺序；新检查器步骤覆盖断言绿。
- [x] 4.3 复核 test §4.3 与 deploy §三删改后无悬空锚、无同一顺序的强弱两版。验证：check_norms 绿；人工 diff 两条规范不再出现两个强度的顺序规则。

## 5. 引用基准与声明

- [x] 5.1 把 5 个标准文件头部的「不依赖项目规范体系」改为「本文件随 skill 分发；规范语义依赖 AndOps 规范体系（根相对引用），本文件只写编排」，并加「引用基准：AndOps 仓库根」：`skills/and-feature-qualify/references/verify-standards.md`、`skills/and-feature-admit/references/integration-standards.md`、`skills/and-env-tidy/references/governance-standards.md`、`skills/and-env-ready/references/readiness-standards.md`、`skills/and-machine-manage/references/machine-standards.md`。验证：`grep -rn "不依赖项目规范体系" skills/` 0 命中；新检查器引用断言绿。
- [x] 5.2 运行新检查器，按命中清单为其余引用 `norms/AGENTS-*.md` 的 skill 文件补基准声明（至少 `discard-standards.md`、`base-definition.md`、`safety-redlines.md`）。验证：引用检查 0 未声明 / 0 不可解析 / 0 锚点缺失。
- [x] 5.3 修 `skills/_shared/tests/check_no_action_verbs.py` 的声明与实现不一致：把 docstring 收窄到实际的 4 字符串 denylist，或显式豁免流水线契约；不扩 denylist。验证：`python skills/_shared/tests/check_no_action_verbs.py` 退出 0；docstring 与实现一致。
- [x] 5.4 处理 `skills/_shared/tests/check_norms.py` 的 `base_dir` 死参数：删除或注明「根相对」；不改变检查结果。验证：改前 / 改后 `python skills/_shared/tests/check_norms.py . --format text` 输出一致（0 错）。

## 6. 副本同步与集成

- [x] 6.1 运行 `and update` 同步 `.opencode/skills/`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出 0。
- [x] 6.2 全量检查：`check_norms.py . --format text`、`check_base_definition.py`、`check_declaration_keys.py`、`check_no_action_verbs.py`、`check_no_loose_defaults.py`、`check_ns_normalization.py`、`check_skill_residue.py`、`check_skill_self_ref.py`、`check_skill_copy_sync.py`、`check_verification_pipeline.py` 全部 0；`python -m pytest skills/_shared/tests -q` 全绿（既有红项须有基线对比并记录）。验证：逐条命令退出 0，输出留痕。
- [x] 6.3 人工三轴复核：顺序只剩契约 1 个权威 + skill 2 个应用；qualify / admit 均 unit 先于 build；规范无五步序列、无强弱两版；引用基准已声明。验证：复核表落 `dev-notes/test-reports/extract-verification-pipeline-contract/`（含命令输出与判定）。
- [x] 6.4 回归旧缺陷：在 qualify 的 unit-only 档与 admit 的 unit-only 档分别走查，确认 unit `fail` 时不会继续 build。验证：记录步骤状态序列（unit fail -> 后续 not_executed）。

## Workflow follow-up

- 经 `and-feature-qualify` 收口为可准入分支（分档测试 + 证据落 `dev-notes/test-reports/extract-verification-pipeline-contract/`）。
- 经 `and-feature-admit` 按门禁并入 master 并归档本 change；归档前先处理已完成的 `fix-qualify-completeness-gate-determinacy`。
