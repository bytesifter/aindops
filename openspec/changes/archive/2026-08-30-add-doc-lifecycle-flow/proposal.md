## Why

myagent 迭代暴露两类流程缺口：① 程序项目迭代时，change 的产生未受上游设计约束——openspec change 可脱离 愿景→架构 凭空产生，或与已有设计冲突而不被发现（如 skills 讨论中 design.md 提"移除 default_mcps"而 specs 只讲 skills 的偏差）；② 设计细化链不完整——`docs/` 只有愿景与架构文档，缺技术方案层，复杂 change 的设计只能临时挤在 change 的 design.md 里。目标：升级从最早的愿景开始、逐层向下细化到技术文档，change 生成后不得超出既有设计边界（避免"没设计就执行"），并用审计 skill 对新 change 手动验证符合性。

## What Changes

- **AGENTS-project.md §六 新增 6.3「文档产物生命周期流程」**：定义 愿景→架构→技术方案→openspec change→代码 的细化链；升级从最早的愿景开始逐层向下（愿景→架构→技术文档），技术文档完成后才生成 change；每个 change 开工前须确认上游已到位，上游存在未同步时 tasks 须含同步任务。
- **AGENTS-openspec.md §二 propose 检查新增「上游引用完整性」**：proposal 的 Why/Impact 须引用三层上游——① 愿景/路线图（roadmap + 任务 ID）；② 架构文档（docs/*-architecture.md 对应章节）；③ 技术方案（docs/technical/<topic>/，升级类必须）。缺失层须显式标注该层不存在。
- **AGENTS-docs.md §一 新增 `docs/technical/<topic>/` 技术方案落点**：升级类 change 必须有（README 总览 + 按需拆篇，每篇引用上游架构章节）；§三 变更-文档映射表新增技术方案类变更。
- **新建 `skills/audit-openspec/` 校验 skill**：对新生成的 openspec change 做四维审计——① 存在性（上游三层是否都有对应）；② 清晰度（每层是否比上层更具体）；③ 粒度（细化粒度是否递增）；④ 偏差（change 是否超出/冲突上游设计）。change 生成后由用户**手动执行**，只读报告不自动修改。镜像 validate-article 三层结构（L1 引用完整性脚本 / L2 结构质量 AI 判断 / L3 一致性核查）。

## Capabilities

### New Capabilities
- `doc-lifecycle-flow`: 文档产物生命周期流程规范——愿景→架构→技术方案→openspec→代码的细化链定义；升级从愿景开始逐层向下到技术文档；技术方案为升级类必须层；change 开工前上游确认。
- `openspec-upstream-audit`: openspec change 上游引用审计——proposal 三层上游引用完整性、审计 skill 的四维检查（存在/清晰/粒度/偏差）；面向新 change 生成后手动执行，只读报告。

### Modified Capabilities
<!-- 无既有能力需求变更：AGENTS-project/AGENTS-docs/AGENTS-openspec 均为新增条目，不改既有需求 -->

## Impact

- **规范文件**：`AGENTS-project.md`（§六 新增 6.3）、`AGENTS-openspec.md`（§二 propose 检查新增一行）、`AGENTS-docs.md`（§一 目录结构 + §三 变更映射）。
- **新 skill**：`skills/audit-openspec/SKILL.md` + `lint.py` + `references/`（镜像 validate-article 结构）。
- **规范仓库 openspec 变更记录**：本 change 记录此次规范升级。
- **下游项目影响**：规范生效后，程序项目（如 myagent）每次升级按细化链逐层向下细化（愿景→架构→技术文档），再生成 change；新 change 的 proposal 须引用三层上游，生成后由用户手动执行 audit-openspec 验证符合性。存量 change 不审计、不回填上游引用。
