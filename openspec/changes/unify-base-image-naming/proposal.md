# Proposal

## Why

**同一个概念在 `norms/` 里有两套写法，其中一套是英文。**

`align-runner-image-ownership` 落地后，`norms/` 内指向「应用构建基座」的说法分成两种：

- 中文写法：`AGENTS-deploy.md` §二.2:59「构建（含镜像生产、基础镜像预热）」、§八:223「应用制品（基础镜像 / 应用镜像）」；
- 英文写法：§三:90「构建 base + 运行期镜像」、§三:141「构建 base + 运行期」与「`FROM` 引用的 base 镜像」、§十:267「构建期 base 拉取」、§十:273「应用半（应用镜像 / base 镜像 / 部署清单）」、§十:278「`FROM` 的 base」。

`and-norm-audit` 维度 ④「内部一致性」的检查项明写「术语是否通篇一致（同一概念不多名）」，该变更的 task 3.2 据此判 `语义·存疑` / 维度 `待确认`，**审计门禁因此未闭合**。

**为什么统一到「基础镜像」而不是反向统一到「base 镜像」：**

- 仓内已是多数写法：`skills/and-env-tidy`（构建基础镜像缓存）、`skills/and-feature-qualify` 与 `skills/and-feature-admit`（基础镜像预热）、`skills/and-machine-manage`（以其为构建基础镜像）、`skills/_shared/references/safety-redlines.md`、`deploy/README.md`（不适用应用镜像删除口径）全部用中文或中性表述，**没有一处用 `base 镜像`**。
- 「base image」有标准中文对等词，不属于语言政策里「技术术语保留英文」的对象；英文只在 `FROM` / `base` 作为 Dockerfile 关键字出现时才有必要。
- 术语索引刚新增的词条名为「应用 base 镜像」，若正文改为中文，索引与正文的词面才能对齐、可按词检索。

**为什么单独成一个 change 而不塞回 `align-runner-image-ownership`：** 那条 change 的正文结论（归属 + 指针 + 依赖登记）不因用词而变，用词统一是其后置的、可独立验证与回滚的收尾动作；单独成 change 也让「③ 归档」与「④ 用词统一」的次序可判。特此记录：本 change 必须在 ③ 之后落地（同一条 feature 分支上叠加），落地后回勾 ③ 的 task 3.2。

## What Changes

- `norms/AGENTS-deploy.md` 五处共七处「base」名词写法改为「基础镜像」：§三:90、§三:141（两处）、§十:267、§十:273、§十:278。
- `norms/AGENTS-glossary.md`:50 词条名「应用 base 镜像」改为「应用基础镜像」（词条正文与指针不变）。
- `norms/retired-names.yaml` 登记旧写法「base 镜像 → 基础镜像」（`since: 2026-11-05`），由 `check_skill_contracts.py` 的旧名扫描拦住回潮。
- 元数据同批升级：`AGENTS-deploy.md` 4.2 → 4.3、`AGENTS-glossary.md` 0.10 → 0.11。

## Capabilities

### New Capabilities

（无。`skip_specs: true`：本仓 `openspec/` 为变更工作台、不设 specs，见根 `AGENTS.md` §六.9；本次变更只动用词，行为面由规范体系检查器守护。）

### Modified Capabilities

（无。同上。）

## 非目标

- **不碰语义**：归属（机器半 / 应用半）、清理口径、就绪判据、`carrier` 取值一律不动，本次只换词面。
- **不改 `skills/` 与 `deploy/`**：两侧已是「基础镜像」或中性表述，无一处 `base 镜像`。
- **不改 `FROM` / `base` 作为 Dockerfile 关键字的语境**：`FROM` 指令、`base` 关键字本身属代码语汇，只把「指代那个镜像对象」的名词改成中文。
- **不回填 `dev-notes/`**：历史报告与 test-reports 属存档，按既有口径不回填（存档不参与活跃面扫描）。
- **不重新裁决 ③ 的结论**：本 change 以 ③ 已落地的 §十 文本为前提。

## Impact

- 规范：`norms/AGENTS-deploy.md`（5 行）、`norms/AGENTS-glossary.md`（1 行）、`norms/retired-names.yaml`（1 条）。
- 检查器：`check_norms.py`（锚 / 引用 / 元数据 / 模态）与 `check_skill_contracts.py`（旧名扫描，新条目生效后活跃面须 0 命中）。
- 跨 change：落地后回勾 `align-runner-image-ownership` 的 task 3.2，③ 方可归档。
- 代码 / 部署：无影响。`skills/`、`deploy/`、`norms/agents-defaults.yaml` 的现有取值均不变。
