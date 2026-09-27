# Spec Delta

## MODIFIED Requirements

### Requirement: 八维度审计范围

审计 skill SHALL 按八维度审计规范体系：① 归属与加载；② 交叉引用（目标存在、章节锚有效 → `§六.4`「引用格式」；单向、成环 → `§六.7`「主题单一权威」，按规则依赖判定；可达 → 审计通用项）；③ 边界与重复（同主题多处定义）；④ 内部一致性（文件内自相矛盾）；⑤ 可执行性 / 正确性（含事实纪律：无出处的外部事实断言）；⑥ 元数据（最后更新 / 版本齐全、无重复行）；⑦ 语言政策（中英夹杂、模态标记统一）；⑧ 时效性（命令 / 工具链 / 版本过时或矛盾）。规范文件的定位 SHALL 经根 `AGENTS.md` 路由表（§二 层归属表）解析其路径（如 `norms/AGENTS-x.md`），SHALL NOT 假设规范文件与根 `AGENTS.md` 同目录；审计对象 SHALL 由路由表指向的规范体系确定。

#### Scenario: 全量覆盖

- **WHEN** 用户对规范体系触发审计
- **THEN** 审计 SHALL 覆盖全部 `AGENTS-*.md` 及 `agents-defaults.yaml`，并逐一给出八维度结果

#### Scenario: 逐维度出清单

- **WHEN** 某维度发现问题
- **THEN** 报告 SHALL 按维度分组列出问题，每条含「文件:行 / 事实 / 依据」

#### Scenario: 引用环按规则依赖判定

- **WHEN** 判定 ② 中是否存在引用环
- **THEN** 仅当两条边均为**同一主题的规则依赖**（A 的规则依赖 B，且 B 的规则依赖 A）时 SHALL 判为环；主题互指、前置依赖与信息性交叉引用 SHALL NOT 判为环

#### Scenario: 可达为通用项

- **WHEN** 判定 ② 中的引用可达性
- **THEN** 仅当某**规则依赖**指向引用方项目类型不加载的文件时 SHALL 报告为**审计通用项**（不伪装为规范要求）；信息性交叉引用 SHALL NOT 报告

#### Scenario: 经路由表定位规范文件

- **WHEN** 审计规范体系且规范文件位于子目录（如 `norms/`）
- **THEN** 审计 SHALL 读根 `AGENTS.md` 路由表，按层归属表解析各 `AGENTS-*.md` 与 `agents-defaults.yaml` 的实际路径并审计，SHALL NOT 假设它们与根 `AGENTS.md` 同目录
