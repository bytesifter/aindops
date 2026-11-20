# Design：align-release-version-line

## Context

动机见 `proposal.md` 的 Why。本设计只需要三组现状事实：

- **tag 现状**：`v1.0`（2026-10-27）、`v1.1`（11-13）、`v2.0`（11-17）都是轻量 tag、无说明，且都打在「代际收尾」的提交上——`v1.1` 的树是 1.x 文档末态、`v2.0` 的树是 2.x 文档末态；三个 tag 都是 HEAD 的祖先（删名不会孤立提交）。
- **docs 页脚现状**：32 份 docs 的 `**版本**` 分布为 3.0 ×24、3.1 ×2、2.0 ×3、2.1 ×1、1.0 ×1、0.1 ×1——不是统一产品版本，是「最后一次整篇重写所处的代际.修订」。
- **检查器现状**：`check_norms.py` 只扫根 `AGENTS.md` + `norms/AGENTS-*.md`（`skills/_shared/tests/check_norms.py:130-135`）；`check_docs.py` 只校验 `**最后更新**` / `**版本**` 字段存在（`skills/_shared/tests/check_docs.py:47-50`），不校验格式。docs 页脚改三段不触发任何检查器改动。

## Goals / Non-Goals

**Goals：**

- 产品版本线、docs 页脚、规范三处表达指向同一个 1.x 事实；
- 旧 tag 名清除后，历史里对旧名的引用仍可经一张映射表解析；
- 发布「产品版本」与「兼容性承诺」从此各有单一载体，互不冒充。

**Non-Goals：**

- 不建发布能力（D-03 暂缓）、不引入 CHANGELOG 或发布流水线；
- 不重写历史归档 / 历史迭代中被引用的旧名；
- 不把 docs 页脚改回「文档修订号」（本 change 明确选择产品版本语义）；
- 不清理活契约里的「AndOps 2.x」头（另案）。

## Decisions

### D1 主号 = 产品代际；兼容性移出产品 tag（N1）

- **决策**：`v<主>.<次>.<补>` 中，主 = 产品代际（模型或对外身份换代才 +1），次 = 代际内发布（代际收尾 +1），补 = 已发布版本修复。破坏性变更由**契约版本**独立承载：端口版本（`deploy/v1` → `v2`）、skill 契约版本（`SKILL.md` frontmatter `version`），并给弃用窗。
- **理由**：兼容性已有载体且正在用——`docs/architecture/compatibility.md` §7 已规定「破坏性变更走 major」管的是端口线；skill 契约版本由分发守卫守着。分发也不按 tag 锁定（`and init` / `and update` 从仓库取，无版本参数）。产品 tag 实际只表达代际，硬套 semver 会让 3.x 这种「只改 `docs/**`、不碰分发面」的迭代抬成主版本。
- **备选**：继续 semver（保留 2.0 / 3.0 语义）→ 与单线 1.x 叙事冲突，且把非兼容性改动标成 breaking；否决。留 tag 主号表达代际、端口版本不动但规范不提「分离」→ 后人仍会按 semver 读；否决。

### D2 docs 页脚 = 产品版本三段，语义为「最后变更所属发布」

- **决策**：`docs/**` 的 `**版本**` 写产品版本（`x.y.z`），语义 = **该文档最后一次内容变更所属的发布**。本次落位：`1.3.0` 27 份、`1.2.0` 4 份（`technical/norm-ownership`、`report-renderer`、`shared-engine`、`windows-nginx-frontdoor`）、`1.0.0` 1 份（`installation.md`）。发布义务：打 tag 前 [必须] 把本次实际变更的文档页脚刷到该版本；未变更文档保留原版本。
- **理由**：保留「哪些文档没在 1.3 更新」这一信号（4 份 technical + 1 份 installation 会被显性标出），而不是用统一 1.3.0 把它抹掉；发布只刷实际变更文档，避免每次全量改 32 份。
- **备选**：全套统一 1.3.0 → 每次发布全量刷、信号丢失；否决。页脚保持 3.0 只改标签 → 页脚仍被读成产品 3.0；否决。
- **代价**：docs 不再保留代内修订号（`3.1` 的差异消失），修订轨迹只留 git 历史。

### D3 旧 tag 删除、不留别名，映射表兜底

- **决策**：先建 `1.0.0` / `1.1.0` / `1.2.0`（annotated，指向原提交），核对后删除本地与远端的 `v1.0` / `v1.1` / `v2.0`。新旧映射落 `docs/architecture/compatibility.md` §7。
- **理由**：留别名会让 `git tag` 继续撒谎（同一提交两个身份）；旧名没有机器消费者（已核对：skills / cli / deploy 无按 tag 取版的代码）。
- **代价**：历史文本 6 处引用悬挂——归档 4 处（`2026-11-13-define-andops-2x` 的 proposal / design ×3）+ 历史迭代 2 处（`dev-notes/feature/2026.11.13-define-andops-2x` 的 design / qualify-report）；另 3 处 `v2.0-baseline` 是当时的提案文字，不构成引用。历史文本不回改，按映射表解析。
- **备选**：留旧 + 加新（tag 列表 6 条、双身份）→ 与「旧名应清除」的决定冲突；否决。只落映射不改 ref → tag 列表仍写 v2.0；否决。

### D4 新 tag 用 annotated，带一句发布内容

- **决策**：`1.0.0` / `1.1.0` / `1.2.0` / `1.3.0` 一律 annotated，message 记一句本次发布内容（如「1.x 代收尾」）。
- **理由**：现有 tag 是轻量 tag、无说明，发布无法回溯「这一版是什么」；annotated 是最小发布说明，不引入新文件。规范 §5.3 同步写「tag [必须] 为 annotated」。

### D5 docs 代际标签写 1.3

- **决策**：`docs/README.md` 标题 `AndOps 1.3 文档地图`、状态列 `1.3 已建 / 部分已建 / 已更新`；其余 3.x 表述改 1.3；`system-model.md` §10 以 1.2 / 1.3 重述并注明 1.2 由 tag `1.2.0` 保留。
- **理由**：与页脚 1.3.0 同源；写 `1.x` 会在 1.4 发布时过期，写 `3.x` 是错误代际。
- **代价**：下次代际发布（1.4）时标题再改一次——属正常发布动作，不是漂移。

### D6 版本字段的分派落 `AGENTS-docs` §1.4，宪法只留指针

- **决策**：根 `AGENTS.md` §六.2 改为「规范 / 标准 / skill 文件 = 文件修订号（x.y）；`docs/` = 生效产品版本（x.y.z，语义见 `./norms/AGENTS-docs.md` §1.4）」；docs 页脚的完整规则（语义、发布义务、归档冻结）落 `norms/AGENTS-docs.md` §1.4；`AGENTS-glossary.md` 的「文档版本 / 发布版本」条目改写。
- **理由**：§六.2 是宪法级元规则，只该定义「必须有版本字段 + 格式分派」；docs 细节属格式要点，权威在 `AGENTS-docs.md` §1.4（§六.7 主题单一权威、§六.3 引用格式）。
- **备选**：全部塞进 §六.2 → 宪法膨胀且与 §1.4 重复；否决。

### D7 历史冻结：归档、历史迭代、活契约的 2.x 头都不动

- **决策**：不改归档 change、历史迭代目录、归档文档页脚；6 份活契约头与 `and-worktree-audit` SKILL 的「AndOps 2.x」按「历史的标准」保留。
- **理由**：用户口径；归档冻结是既有原则；活契约头属另一主题（活产物去代际标签），另案处理。
- **代价**：活树里仍有 2.x 头（已知残留，不静默：proposal 非目标已声明）。

### D8 检查器零改动

- **决策**：不新增 / 不修改检查器与测试。
- **理由**：见 Context 的检查器现状；docs 三段版本不在任何格式断言内。根 `AGENTS.md` 自身仍用 4.x 两段修订号，`check_norms` 的元数据断言不受影响。
- **验证方式**：改完后跑 `python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_docs.py .` 与 `python skills/_shared/tests/check_skill_contracts.py`，均应为 0。

### D9 1.3.0 是发布事件，不进 tasks

- **决策**：`1.3.0` 在本轮活文档定稿、合入 master 且集成验证通过后，由人打 annotated tag；不写成 tasks 行。
- **理由**：`norms/AGENTS-openspec.md` §二禁止把收口 / 发布编排写进 tasks；发布是事件驱动的人工动作（发布能力未建）。
- **副作用**：本 change 的交付物是「规则 + 文档 + 历史 tag 归位」；1.3.0 在准入收口后补打，属发布记录。

### D10 目标机 bare 仓的 tag 迁移做成存量任务

- **决策**：声明面 `machines/active` 指向的机器若存在 `~/.andops/repos/andops.git`，在源仓 retag 后执行 `git fetch --tags --prune --force`（或重建 bare 仓），并以 `git tag -l` 核对集合一致；不存在则记「不适用（无 bare 仓）」；非 active 的历史机器另行探测，不可达记「未观测（原因）」。
- **理由**：`norms/AGENTS-deploy.md` §五 / §六 的机器域与源仓分离——目标机 bare 仓是镜像，不会自动跟随远端 tag 删除；`fetch` 默认不移动既有 tag，必须 `--force`。
- **备选**：不管目标机 → 机器侧长期留着旧名，与源仓不一致；否决。

## Risks / Trade-offs

- [gitee 保护 tag，删除被拒] → 停、报原因，不绕过；此时新名已建、旧名仍在，tag 列表短暂双身份（可接受），由人处置后再删。
- [旧 clone / 其他机器保留旧 tag] → 映射表说明；提示相关机器 `fetch --tags --prune --force`；旧 tag 不影响新名解析。
- [历史 6 处引用悬挂] → `compatibility.md` §7 映射表是唯一解析入口；proposal 已声明历史不回改。
- [页脚被误读为「当前产品版本」] → `AGENTS-docs.md` §1.4 写明「最后一次内容变更所属发布」+ 发布义务；`compatibility.md` §7 四条版本线同页对照。
- [发布时漏刷页脚] → §1.4 把「打 tag 前刷本次变更文档页脚」写成 [必须] 义务；发布能力建成后由流水线固化。
- [删远端 tag 后无法回滚] → 回滚 = 重建旧名指向原提交（本地 `git tag` 即可，无需远端；原提交仍是 master 祖先）。

## Migration Plan

1. 建 annotated `1.0.0` / `1.1.0` / `1.2.0`，指向 `v1.0` / `v1.1` / `v2.0` 当前解析的提交；核对 `git rev-parse` 两两一致。
2. 推送新 tag 到 origin；确认远端可解析。
3. 删本地旧名，再删远端旧 ref（gitee）；任一失败即停、报原因。
4. 目标机 bare 仓同步（D10）；无 bare 仓记不适用。
5. 文档 / 规范改动随本分支提交；1.3.0 在合入 master + 集成验证通过后由人补打（D9）。

回滚：文档与规范改动 `git revert` 单提交；tag 侧删新名、按原提交重建旧名即可，不改历史提交。

## Open Questions

- `1.3.0` 的具体打点日期与执行人——发布事件，操作时点可后定，不影响本 change 的任务拆解。
