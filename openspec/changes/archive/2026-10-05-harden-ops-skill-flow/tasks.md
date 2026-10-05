# Tasks

> 本 change 的交付物：三件套（`and-verify` / `and-integrate` / `and-local-governance`）的**收敛漏改修补 + 流程增强**（分支携带 changes 入口 / commit 幂等 / 报告两段落盘 / ns 回收边界扩展 / 停止纪律少用阻断）+ 文档（迭代需求 / 操作手册 / 收敛漏改文档 / 规范引用）。proposal / design 是过程契约，不是交付物本身。
> 实现走后续 `/opsx-apply`；本 change 为 skill 行为标准变更（`skip_specs: true`），不改 `cli/`、不改项目 `deploy/`。

## 1. 收敛漏改修补（design D1）

- [x] 1.1 修 `skills/and-verify/references/verify-standards.md` 断链：`../_shared/references/deploy-contract.md` → `../../_shared/references/deploy-contract.md`。验证：该文件无 `../_shared/` 残留、`../../_shared/` 指向真实文件
- [x] 1.2 改 `skills/and-verify/SKILL.md` 硬边界「部署驱动」条：由旧两态「无声明则停下报告」改为三态指引（无产物→不适用；有产物无入口→阻塞）。验证：硬边界与 Step4 三态一致，无「无声明则停下报告」残留
- [x] 1.3 清 `skills/and-integrate/SKILL.md` Step5 的 ns 正文残留（`ns=<项目前缀>-master，前缀由部署入口合成`）→ 指向 `deploy-contract`。验证：该 SKILL 无「前缀由部署入口合成」正文，且有契约指针
- [x] 1.4 清 `skills/and-local-governance/SKILL.md` §Step4 的 ns 正文残留（`前缀由部署入口合成` / `前缀属项目部署配置`）→ 指向 `deploy-contract`。验证：该 SKILL 无该正文，且有契约指针
- [x] 1.5 改 `skills/and-integrate/SKILL.md` 的 `description`：`④ master 收口提交与发布（脏则提交、领先则发布）` → 与「仅本次运行产物」一致。验证：description 无「脏则提交」残留
- [x] 1.6 改 `skills/and-verify/SKILL.md` 的 `description`：体现三态与 change 完整性前置门禁。验证：description 含三态/前置门禁要点
- [x] 1.7 改 `skills/and-integrate/SKILL.md` Step1：多 change 分支对**每个**携带的 change 逐个跑 `worktree_merge_check.py`。验证：Step1 明确「逐 change 判门禁」措辞

## 2. 分支携带 changes 入口 + commit 幂等（design D2/D3）

- [x] 2.1 新增 `skills/_shared/worktree_branch_changes.py`：`--dir <worktree> [--base master]`，输出 `[{change, status}]`（命名匹配 ∪ diff 派生，排除 `archive/`）；补单测 `skills/_shared/tests/test_worktree_branch_changes.py`。验证：单测「多 change 分支返回 {C1,C2}」「排除 archive」「命名匹配优先」通过
- [x] 2.2 改 `skills/and-verify/SKILL.md` Step0 前置门禁：改调 `worktree_branch_changes.py` 取携带 changes，再逐个 `--completeness-only` 判。验证：Step0 引用 `worktree_branch_changes.py`，不再描述「手写 diff」
- [x] 2.3 改 `skills/and-verify/SKILL.md` S1 / S7：提交改为「仅当有改动则 commit」。验证：S1/S7 含「仅当有改动」条件，无无条件 `add -A && commit` 直接失败风险

## 3. 治理报告两段落盘（design D4）

- [x] 3.1 改 `skills/and-local-governance/SKILL.md`：删独立「Step2 项目总览」，改为「报告先落总览节（动手前）→ 固化/清理 → 补落结果节」；同步 `references/report-template.md`（写序说明）与 `references/governance-standards.md §八`。验证：SKILL 无独立总览步骤；报告流程含「总览先落/结果补落」；「会话删除前先落盘」表述与新序一致

## 4. ns 回收边界扩展（design D5）

- [x] 4.1 改 `skills/and-integrate/SKILL.md`：Step2（合并）后新增回收该分支派生 ns 的动作（`<项目部署入口> clean <env> <分支>`）。验证：Step2 后含「回收合并分支的 ns」步骤
- [x] 4.2 改 `skills/and-integrate/references/integration-standards.md`：操作对象加「环境 ns」；补「合并后回收派生 ns」规则。验证：§一/§四 含环境 ns 与回收规则
- [x] 4.3 改 `skills/and-local-governance/references/governance-standards.md §四` 的 `D4`：由「唯一回收」降为「**兜底**回收」（主回收在 integrate）。验证：§四 明写「兜底」与主回收归属
- [x] 4.4 改 `skills/_shared/references/deploy-contract.md`：补「分支退役（合并/清理）时回收其派生 ns」一条。验证：契约含该条

## 5. 集成验证全跑 + 停止纪律少用阻断（design D6/D7）

- [x] 5.1 写死集成验证「三层全跑、不因单分支轮次收窄」：改 `integration-standards.md §九` + `skills/and-integrate/SKILL.md Step5`。验证：两处含「三层全跑 / 不收窄」表述
- [x] 5.2 停止纪律重裁：按 design D7 表改三 skill 的「停止纪律」与对应 references（verify：部署失败→记账、测试失败→记账；integrate：归档报错→记异常继续、集成验证失败→出报告；governance：单对象 git 拒绝→单对象停continue）。验证：三处停止纪律与 D7 表一致，无「可记账继续却硬停」残留

## 6. 文档（design D8）

- [x] 6.1 新增 `dev-notes/requirements/harden-ops-skill-flow/README.md`：本次迭代权威需求（覆盖 S/P/D 范围，体例随现迭代需求）。验证：文件存在，且与 proposal 范围一致
- [x] 6.2 改 `dev-notes/requirements/restructure-ops-skills/README.md`：回链标注「R7 等被后续迭代 harden-ops-skill-flow 修订」。验证：该文件含指向本迭代的修订标注
- [x] 6.3 改 `docs/process-vision.md §五`：能力现状更新（部署契约、release 桩、ops 三件套现状）。验证：§五 与当前 skills 一致
- [x] 6.4 规范引用扫描：`AGENTS.md`、`norms/AGENTS-glossary.md`、`norms/AGENTS-docs.md §1.8`、`norms/AGENTS-openspec.md §三` 登记 `and-release` 与三件套指针一致。验证：grep 无缺失/失效指针，`and-release` 已登记
- [x] 6.5 新增 `docs/ops-skills-manual.md`：skill 操作手册（如何运行 verify → integrate → governance / release 桩；教程/参考类）。验证：文件存在，覆盖三件套运行步骤与交接（不放 `articles/`）

## 7. 生成物与收口验证（仅集成检查）

- [x] 7.1 执行 `and update --repo <本仓 worktree>` 重生 `.opencode/`。验证：源与生成物对应文件 MD5 逐一致
- [x] 7.2 全仓复核：`python -m pytest skills/_shared/tests/` 全绿；grep 无残留（断链 `../_shared/`、`无声明则停下报告`、ns 正文复述、`脏则提交`）；`openspec validate harden-ops-skill-flow` 通过。验证：上述命令输出与 grep 结果
