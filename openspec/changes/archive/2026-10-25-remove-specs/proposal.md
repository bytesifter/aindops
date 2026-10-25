# Proposal: remove-specs

## Why

`openspec/specs/` 在本仓库演化为三代形态共存（墓碑式采用声明、契约式行为承诺、cli/exec-env 非能力契约），并产生持续性治理噪声：守卫 I3 把第一代的自我声明强加给所有 spec（契约式 spec 的 Purpose「仅保留采用声明与指针」与正文 5-12 条行为 requirement 自相矛盾）；specs 内 753 处 SHALL 与全仓 `[必须]/[禁止]` 模态纪律分裂；宪法 §六.9 的定义与举例和实际文件形态相反。实践早已绕开该机制：归档 change 大量使用 `skip_specs`，delta→spec 写回基本死亡；采用登记职能已被守卫 I1 的 skill↔spec 一致性校验冗余覆盖；specs 无任何下游消费方（`and init` 不部署 specs）。

现在动手的两个前提已实测成立：OpenSpec 机械层允许零 specs 运行（validate / list 正常）；空 spec 不可行（schema 拒绝零 Requirements 的 spec，因此「内容清空」只能落地为「整体删除」）。

## What Changes

- **BREAKING** 删除 `openspec/specs/` 整体（13 份 spec 目录全部退役）。
- 内容归属核对前置：逐 spec 核对其承诺已被所属体系承载（qualify/admit/machine-manage → 各自 `references/`；andops-cli → `cli/README.md`；exec-env → `skills/_shared/references/base-definition.md`），发现缺口先补进所属体系再删除。
- 守卫四面化：`check_skill_contracts.py` I1 去掉 spec 面、删除 I3（指针式）与 I5（对齐版本）；`check_skill_residue.py` 删除「悬空 spec」检查；`retired-names.yaml` 扫描面说明去掉 specs；对应测试同步更新。
- 宪法联动：`AGENTS.md` §六.9 重写（不设 specs，内容归所属体系，openspec 仅作变更工作台）；§六.8 Q1 增补「作者集判据」一句（产物规则归属 = 作者集：跨能力/跨项目 → norms，单一能力 → 随包 references）。
- norms 指针联动：`AGENTS-skill.md` 删采用声明与对齐版本条款、五面表述改四面、分发副本机制指针改指 `cli/README.md`；`AGENTS-openspec.md` 删「skill 采用声明为指针式」条款。
- `openspec/config.yaml` context：新增「内容→落点总图」（出厂系统 / 工作台 / 参照系 / 产物 / 装配面）与「norms→skills 引用白名单」（仅分工指名与产物规则指针）；「openspec/ 变更与 skill 行为契约」改为「openspec/ 变更工作台」。
- docs 指针行同步：`docs/architecture/business.md` §3 注、`docs/technical/skill-system/` 相关行。
- master 再同步与增量再安置（决策 9）：并行迭代 `add-deploy-domain` 按旧规则使 master 重现 specs 增量（deploy-domain +4、and-machine-manage +1）；方向裁决 D1 不变，5 条增量按落点总图再安置（`deploy/README.md` 新建承接入口契约、顺序语义指 `verification-pipeline.md`、machine-manage 增量核对已覆盖），删净 2 份 spec 后全绿复核。

## Capabilities

### New Capabilities

（无。本 change 不引入任何新行为能力：治理声明迁往宪法与 config context，均非 spec 承载面。`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。既有 13 份 spec 是**整体退役**而非需求修订：delta 删空会产出零 requirement 的 spec，实测 `openspec validate` 拒绝；且本仓先例 `2026-09-12-retire-norm-content-specs` 即以 skip_specs 方式退役 norm 内容 spec。spec 文件删除作为任务直接执行，见 tasks.md。）

## Impact

- **删除面**：`openspec/specs/` 下 13 个目录（11 个 and-* + `andops-cli` + `exec-env`）；master 再同步后再删 2 个（吸收增量后的 `and-machine-manage` 残壳、master 新增的 `deploy-domain`），合计 14。
- **守卫**：`skills/_shared/tests/check_skill_contracts.py`、`check_skill_residue.py`、`test_check_skill_contracts.py`、`norms/retired-names.yaml`（扫描面注释）。
- **规范**：`AGENTS.md`（§六.8 / §六.9）、`norms/AGENTS-skill.md`、`norms/AGENTS-openspec.md`。
- **配置**：`openspec/config.yaml`（context 扩充）。
- **文档**：`docs/architecture/business.md`、`docs/technical/skill-system/README.md`、`entry-matrix.md` 的 specs 指针行。
- **行为不变**：12 个 skill 的 `SKILL.md` / `references/` 行为零变化；cli 功能零变化。
- **版本锚单点化**：「对齐版本」行随 spec 消失，版本唯一锚 = `SKILL.md` frontmatter `version`（分发副本一致性由既有 `check_skill_copy_sync.py` 守护）。
