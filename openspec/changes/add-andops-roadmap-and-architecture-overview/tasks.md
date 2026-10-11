# Tasks

## 1. 愿景归位：docs/roadmap.md

- [x] 1.1 创建 `docs/roadmap.md`：定位 + 「两张地图」（愿景 vs 产品路线图）+ 参照系（环路骨架：4 阶段 / 7 环节 / 2 回边 + 纯 ASCII 环路图 + 核心命题）。验证：文件存在；含两张地图与环路图；图内 9 环节齐全且为纯 ASCII（无 Unicode 绘图字符）
- [x] 1.2 写入人机分工双档（当下档 / 目标档 + 运行域 / 后备 / 交接）与演进方向，并**固定环节语义**：`交付 = 制品（已建）`、`部署 = dev/test（已建）`、未建收敛为 `发布 / 生产部署 / 运维`，补记「收口」在环路中的位置。验证：含双档表与环节语义条目；`grep -n '交付' docs/roadmap.md` 无「交付未建」旧表述
- [x] 1.3 重写「能力现状」与实现对齐：补记**审计族（5 skill）**、**机器域（`and-machine`）**、**CLI（`andops-cli`）**；`dev-notes/proposals/` 记为「落点零填充」；环境派生 ns 回收记为已建。验证：能力现状含审计族 / 机器域 / CLI 三类条目，且 `proposals` 条目为「零填充」口径
- [x] 1.4 写入「未完成清单」（上游：需求环节、方案环节；下游：发布能力、生产部署、运维运营）+ 角色分工 + 范围边界 + 治理约定。验证：未完成清单 5 项齐全，且与 `AGENTS-project.md` §6.3「上游确认」呼应
- [x] 1.5 `docs/roadmap.md` 格式与单一权威自检：无 `---` 分隔线、标题不跳级、代码块标语言、规则只给指针不复述。验证：`Select-String -Path docs/roadmap.md -Pattern '^---$'` 无命中；人工确认规则为「摘要 + 指针」

## 2. 架构概览：docs/architecture/README.md

- [x] 2.1 创建 `docs/architecture/README.md` 的 §1 定位与读者（维护者）+ §2 系统上下文与分层（`norms` / `skills` / `cli` / `openspec` 四层 + `.opencode` 声明面）。验证：文件存在；含 4 层与声明面（`andops.yaml` / `machines/` / `commands/` / `skills/` / manifest）描述
- [x] 2.2 写 §3 Skill 全景：12 个 skill 家族表（机械层 / 就绪·机器 / 环路执行 / 审计校验），每 skill 一句辨识 + 指针（`SKILL.md` / `docs/ops-skills-manual.md`）。验证：表覆盖全 12 个 skill；`and-release` 标「占位·未实现」；无规则正文复述
- [x] 2.3 写 §4 三条时间线（A 机器初始化 / B 项目接入 / C 目标机代码供给），表或 Mermaid + 各自归属。验证：三条线齐全；各注权威指针（`and-machine` / `and` CLI + `and-readiness` / `norms/AGENTS-deploy.md`）
- [x] 2.4 写 §5-7：共享引擎与契约（`skills/_shared` / 部署缝 / 声明面）+ 证据与产物落点（`dev-notes/governance`·`dev-notes/test-reports` / 报告归属）+ 维护者扩展点（新增 skill / 新增命令 / 升级 CLI 的路径 + 常见漂移）。验证：§5-7 齐全；扩展点给出可执行路径
- [x] 2.5 写 §8 权威源索引（一页指针表），并做格式自检（无 `---`、不跳级、代码块标语言、Mermaid 使用合法）。验证：索引表存在；`Select-String -Path docs/architecture/README.md -Pattern '^---$'` 无命中

## 3. process-vision 退役 + 活跃引用同步

- [x] 3.1 删除 `docs/process-vision.md`（内容已迁入 `docs/roadmap.md`）。验证：`Test-Path docs/process-vision.md` 为 `False`
- [x] 3.2 改 `norms/AGENTS-glossary.md`：§二 多条指针（阶段 / 环节 / 回边 / 人工测试 / 技能 / 承载者 / 深度 / 运行域 / 后备-交接 / 证据 / 角色）+ 尾「相关文件」由 `./docs/process-vision.md` 改指 `./docs/roadmap.md`（§锚同步到 roadmap 对应节）。验证：`Select-String -Path norms/AGENTS-glossary.md -Pattern 'process-vision'` 无命中
- [x] 3.3 改 `docs/ops-skills-manual.md` 尾「相关文件」、`README.md` 的 `docs/` 条目描述、`openspec/config.yaml` 的 `context` 行。验证：三文件均无 `process-vision` 命中

## 4. 集成复核

- [x] 4.1 全仓活跃引用扫描：确认 `process-vision` 仅剩**历史快照**（`openspec/changes/archive/**`、`dev-notes/analysis/iteration-efficiency/README.md`）命中，活跃引用为 0。验证：`Select-String -Path (Get-ChildItem -Recurse -File -Include *.md,*.yaml) -Pattern 'process-vision'` 的命中路径全部落在历史快照
- [x] 4.2 文档体系落点复核：确认 `docs/roadmap.md` 与 `docs/architecture/README.md` 存在、`docs/process-vision.md` 不存在，且落点属 `AGENTS-docs.md` §1.2 定义类型（愿景槽 / 架构枚举）。验证：两新文件存在、旧文件不存在；可选跑 `and-design-system-audit` 按 §1.2 复核给出合规结论
