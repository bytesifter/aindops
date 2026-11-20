# Proposal：产品版本线归位 1.x（align-release-version-line）

## Why

AndOps 实际只有一条 1.x 产品线（三个代际迭代），但版本表达在三处各说各话：

- **tag** 是 `v1.0` / `v1.1` / `v2.0`——两段格式（规范要求 `v<主>.<次>.<补>`），且把代际迭代抬成了主版本跳跃；
- **docs** 自称「3.x 文档地图」，页脚统一 3.0，读者会读成产品 3.0；
- **规范** 写「发布遵循 semver」，把主号定义为破坏性变更；而 2.x 代际本身标了 BREAKING——按规范读，2.0 才是对的。

三处互不对应，任何一处都无法独立回答「现在是什么版本」。同时活产物上的代际标签会腐烂：当代 3.x 的树里，6 份活契约的头仍写着「AndOps 2.x」——代际标签活不过一个代际。

现在归位成本最低：发布能力未建（`dev-notes/backlog.md` D-03 暂缓），tag 与页脚都是手工动作；一旦下游按 tag 取版，改名就是破坏性变更。

## What Changes

- **产品版本线定为 1.x**：主号 = 产品代际（现为 1），次号 = 代际内发布，补号 = 已发布版本的缺陷修复。tag 重打为 `1.0.0` / `1.1.0` / `1.2.0`（annotated，同一提交），旧名 `v1.0` / `v1.1` / `v2.0` 在本地与远端一并删除。
- **docs 页脚改为产品版本**：`docs/**` 的 `**版本**` 写该文档生效的产品版本（三段），语义 = 最后一次内容变更所属的发布；32 份按 `1.3.0`（27 份）/ `1.2.0`（4 份）/ `1.0.0`（1 份）落位。
- **docs 代际标签归到 1.3**：`docs/README.md` 标题与状态列、其余 3.x 表述、`system-model.md` §10 以 1.2 / 1.3 重述。
- **规范改造（N1）**：`norms/AGENTS-project.md` §5.3 发布语义改为「产品版本按代际推进 + 兼容性由契约版本承载」；`norms/AGENTS-docs.md` §1.4 增 docs 页脚规则；`norms/AGENTS-glossary.md` 改写「文档版本 / 发布版本」；根 `AGENTS.md` §六.2 的版本字段格式按产物类型分派。
- **版本线总表与映射**：`docs/architecture/compatibility.md` §7 扩为产品 / 端口 / skill 契约 / CLI 四条版本线 + 新旧 tag 映射表。
- **发布事件**：本轮活文档定稿、合入 master 且集成验证通过后，由人打 annotated `1.3.0`。

**BREAKING**（仅对本仓读者）：旧 tag 名删除；归档 change 与历史迭代里 6 处 `tag v1.1` 引用悬挂，按 `docs/architecture/compatibility.md` §7 映射表解析，历史文本不回改。

非目标：

- 不建发布能力（D-03 仍暂缓），不引入发布流水线；
- 不改历史归档、历史迭代、归档文档页脚；
- 不动 6 份活契约与 `and-worktree-audit` SKILL 的「AndOps 2.x」头（按「历史的标准」处理）；
- 不改检查器（`check_norms.py` 只扫根 `AGENTS.md` + `norms/AGENTS-*.md`；`check_docs.py` 只查字段存在）；
- 不修 5 份未在 1.3 更新的文档内容（内容债另立项）。

## Capabilities

不适用：`.openspec.yaml` 已声明 `skip_specs: true`（本仓不设 specs，`AGENTS.md` §六.9）。本 change 只改版本表达、文档与发布规则，无 spec 级行为变更。

## Impact

**规范**：`AGENTS.md`（§六.2）、`norms/AGENTS-project.md`（§5.3）、`norms/AGENTS-docs.md`（§1.4）、`norms/AGENTS-glossary.md`。

**文档**：`docs/README.md`、`docs/charter.md`、`docs/architecture/system-model.md`、`docs/architecture/compatibility.md`（§7）、`docs/architecture/technology.md`、`docs/architecture/contracts/report.md`、`docs/technical/mode-system.md`、`docs/user-guide/maintainer.md`，以及 32 份 docs 页脚。

**工作台**：`openspec/config.yaml` 的 `context` 补一行发布版本事实（产品 1.3.0 + 规则与映射指针）。

**git**：新增 annotated `1.0.0` / `1.1.0` / `1.2.0`；删除本地与远端（gitee）的 `v1.0` / `v1.1` / `v2.0`。

**目标机**：声明面 `machines/active` 指向的机器若已有 bare 仓（`~/.andops/repos/andops.git`），需同步 tag 集合（`fetch --tags --prune --force` 或重建）；非 active 的历史机器另行探测，不可达记「未观测」并附依据——属存量迁移项。

**上游引用**（`norms/AGENTS-project.md` §6.3）：愿景 = `docs/charter.md` §二（产品身份）与 §九（治理）；架构 = `docs/architecture/system-model.md`（版本不是模型层）与 `docs/architecture/compatibility.md` §7（端口 / 版本策略，本 change 在此扩表）；技术方案层 = `docs/technical/` 无版本主题，按常规修正显式标注**该层不存在**。

**下游影响**：无代码、无部署、无 schema；下游项目经 `and update` 取到新规范与新文档页脚，行为不变。
