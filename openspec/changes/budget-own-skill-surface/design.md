# Design

## Context

`SKILL.md` 是每个 skill 的主要加载面；`description` 常驻上下文。当前 29 个 skill 的 `SKILL.md` 合计 240.5KB、`description` 合计 10,713 字，无任何预算门。团队目标（D-45）为 `SKILL.md` ≤3KB、`description` ≤200 字，但现状距目标很远，一次性硬卡会让 29 个 skill 全红、迫使大规模搬迁。

## Goals / Non-Goals

**Goals:**

- 立即止住增长（基线棘轮），并对新增 skill 用目标上限（3KB / 200 字）。
- 基线与检查器可机械复算；有意增改有显式 `--update` 通道。
- 规范文本登记预算义务与长期目标。

**Non-Goals:**

- 不在本 change 把存量 skill 压到 3KB / 200 字（工作量大，需逐 skill 拆 references；另批）。
- 不把预算检查接入准出 / 准入套件（本 change 只提供 checker 与基线；接入由收口标准另裁）。
- 不度量 `references/` 总量（按需加载，不进常驻面）。

## Decisions

### D1 存量基线棘轮 + 新增硬上限

存量 29 个 skill 以当前实测为基线，禁止增长；新增 skill 直接套 3KB / 200 字目标。这样既不制造 29 个红，又把「未来膨胀」锁住。**备选**：一次性全卡 3KB——会产生 29 个红与大规模搬迁，超出本批范围。

### D2 基线是 JSON 投影，`--update` 是唯一写入口

`skill_surface_budget.json` 记 `schema` / `total_skill_md_bytes` / `skills`（逐 skill 两字段）。`--update` 重写；手工编辑基线不禁止但无意义（值即实测）。增改后不更新基线 → checker 红，迫使在 change 中显式说明。

### D3 检查器独立于 `check_skill_contracts.py`

`check_skill_contracts` 已在做十项契约检查，塞入预算会让单文件继续膨胀；独立 `check_skill_budget.py` + 单测，便于接入 / 摘除。输出标签 `[skill-budget]`。

### D4 长期目标写进规范，不写进 checker

3KB / 200 字是收敛目标，不是当前门禁；写进 `AGENTS-skill.md` §八 以免读者把基线棘轮误当目标值。存量收敛批次另立。

## Risks / Trade-offs

- **基线锁死合理增长**：确实需要加内容时必须 `--update`，多一步显式操作；这就是预算门的代价。
- **description 提取假设单行**：frontmatter `description` 若折行会被少计；当前 29 个 skill 均为单行（实测），风险低；未来出现折行需扩展解析。
- **未接入门禁**：checker 存在但收口不跑，靠人 / 后续接入；本 change 不扩到收口链。
