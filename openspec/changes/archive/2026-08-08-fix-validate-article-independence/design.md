## Context

现状见 proposal.md - Why。要点：`SKILL.md` 有两处破坏 skill 独立性的耦合——`SKILL.md:103` 引用「遵循 D8」（change 内部编号），`SKILL.md:4` description 与 `SKILL.md:32` Step 0 硬编码 `articles/`、`docs/` 目录。`lint.py` 与其余 `references/` 无此类问题。

关键约束：skill 是用户级共享单元，经 `sync.sh` 整体复制分发，必须自包含、可独立工作、不引用任何 change 内部编号或外部规范文件路径。

## Goals / Non-Goals

**Goals:**
- 使 `SKILL.md` 自包含：不引用 D8 或任何外部规范文件路径
- 输入定位改为用户显式指定为主，`articles/`、`docs/` 仅作可选兜底
- 保持 skill 现有三层校验与四维评分逻辑完全不变

**Non-Goals:**
- 不改变 `lint.py` 的 L1 确定性检查逻辑
- 不重写 skill 的三层校验工作流本身
- 不调整 CSDN 四维权重或 S/A/B/C 分级映射

## Decisions

**决策 1：语言策略内联到 SKILL.md，而非引用外部编号或文件**

- **选择**：把 D8 的语言策略直接写入 `SKILL.md` 的「输出语言」章节，删除「遵循 D8」引用。
- **理由**：skill 须自包含；D8 是 change 内部设计编号，归档后悬空。语言策略本身只有一句话边界，内联成本极低。
- **备选**：引用 `AGENTS-language.md`（仍耦合外部规范体系，不可取）；保留 D8（悬空引用，不可取）。

**决策 2：Step 0 输入定位改为「用户显式优先 + 可选兜底」**

- **选择**：Step 0 改写为——待校验文章路径以用户显式给定为主；仅当用户未指定且当前项目确实存在 `articles/` 或 `docs/` 目录时才作可选兜底扫描；两者皆无时提示用户提供路径。
- **理由**：`articles/` 是单个项目（myagent）的个人约定，非通用标准；硬编码为规范断言会让 skill 在其他项目失效。
- **备选**：完全移除目录扫描，只接受显式路径（丢掉了便利性，且不匹配原 spec 的「跨项目可用」兜底意图）；保留硬编码（耦合单项目，不可取）。

**决策 3：description 元数据同步去硬编码**

- **选择**：SKILL.md front-matter 的 `description` 中「对 articles/ docs/ 下的 .md 做合规核查」改为「对用户指定的 markdown 文章（或项目内 articles/、docs/ 目录下的文章）做合规核查」。
- **理由**：description 是 skill 触发/匹配的入口，含错误假设会影响 skill 是否被调用。

## Risks / Trade-offs

- [skill 兜底能力略降] → 不再无条件扫 `articles/`、`docs/`，改为仅在目录确实存在时兜底。缓解：绝大多数技术项目有 `docs/`，兜底仍生效；显式路径始终可用。
- [外部规范同步] → 需同步更新 `add-validate-article-skill` change 内 spec 的「跨项目可用」需求描述。缓解：本 change 的 delta spec 已覆盖，归档时保持一致。
