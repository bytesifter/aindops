# Tasks

## 1. G1：skill 集口径（运维 → 收口与看管）

- [x] 1.1 改 `README.md:12`：`运维三件套操作手册` → `收口与看管 skill 操作手册`；验证：该行不再含「运维三件套」且含「收口与看管」
- [x] 1.2 改 `docs/ops-skills-manual.md:1` 标题：`# AndOps 运维三件套操作手册` → `# 收口与看管 skill 操作手册`；验证：首行等于新标题
- [x] 1.3 改 `docs/process-vision.md:85`：`运维三件套（and-verify / and-integrate / and-dev-governance）` → `收口与看管（and-verify / and-integrate / and-dev-governance）`；验证：该行含「收口与看管」且不含「运维三件套」
- [x] 1.4 改 `AGENTS.md:54`：`运维 skill 私有执行标准` → `收口与看管 skill 私有执行标准`；验证：该行不再含「运维 skill」
- [x] 1.5 改 `skills/_shared/references/deploy-contract.md:3,7`：`and-* 运维类 skill` → `and-* 收口与看管 skill`；`运维变更类动作——集群部署 / 应用部署 / 应用升级` → `集群变更类动作——集群部署 / 应用部署 / 应用升级`；验证：文件不再含「运维类 skill」「运维变更类动作」
- [x] 1.6 同步副本 `.opencode/skills/_shared/references/deploy-contract.md`（同 1.5 两处）；验证：与 `skills/` 版逐行一致（`git diff --no-index` 无输出）
- [x] 1.7 改 `openspec/config.yaml:7`：`skills/   技能定义（and-* 审计与运维 skill）` → `skills/   技能定义（and-* 审计与收口看管 skill）`；验证：该行含「收口看管」且不含「运维 skill」

## 2. G2：产品品牌口径（DevOps → 产研）

- [x] 2.1 改 `README.md:1,3`：`# AndOps — AI Native for DevOps` → `# AndOps — AI 原生产研工具`；`AndOps = AI Native for DevOps（A·N·D）` → `AndOps = AI Native Dev（A·N·D，AI 原生产研工具）`；验证：标题等于新标题、第 3 行按新配义
- [x] 2.2 改 `cli/README.md:3`：`AndOps（AI Native for DevOps）的安装器` → `AndOps（AI 原生产研工具）的安装器`；验证：该行不含「DevOps」
- [x] 2.3 改 `docs/process-vision.md:1,15`：`# AI-native DevOps 愿景` → `# AI 原生产研愿景`；`**AI-native DevOps 愿景（团队级，本文件）**` → `**AI 原生产研愿景（团队级，本文件）**`；验证：标题与"两张地图"条均为「AI 原生产研愿景」
- [x] 2.4 改 `cli/package.json:4`：description 中 `AndOps — AI Native for DevOps 自举安装器` → `AndOps — AI 原生产研工具 自举安装器`；验证：description 不含「DevOps」
- [x] 2.5 改 `cli/src/index.ts:17`：usage 横幅 `AndOps — AI Native for DevOps 自举安装器` → `AndOps — AI 原生产研工具 自举安装器`；验证：该字符串不含「DevOps」，且未改动其余逻辑
- [x] 2.6 再生 `cli/dist/index.js`（`cd cli && npm run build`，或与 src 手动对齐该字符串）；验证：`cli/dist/index.js` 中对应字符串与 `cli/src/index.ts` 一致（不含「DevOps」）

## 3. 校验与集成

- [x] 3.1 活跃文档口径终检：在仓库内搜索 `运维|DevOps`，排除 `openspec/changes/archive/`、`articles/`、`dev-notes/requirements/restructure-ops-skills/`；验证：剩余命中全部为 `docs/process-vision.md` 的**生命周期阶段**用法（§三/§四/§六），无 skill 集/品牌误标
- [x] 3.2 双副本一致性终检：`git diff --no-index skills/_shared/references/deploy-contract.md .opencode/skills/_shared/references/deploy-contract.md`；验证：无差异（或经 `and update` 后无差异）
- [x] 3.3 落点与范围复查：确认未触碰 `norms/`、`openspec/specs/`、`articles/`、`openspec/changes/archive/`、历史迭代需求，且未修改任何 `SKILL.md` 的 `description`；验证：`git status` 变更文件集仅限 design D5 表中的文件
