# Design

## Context

- **权威条款**：`norms/core/AGENTS-docs.md:144`——迭代身份由声明确定，与 worktree / 分支无绑定；`**分支**` 行已删除；存量旧行读入忽略、不回改；迭代与 worktree / 分支为多对多。
- **同一文件内的矛盾条款**：`norms/core/AGENTS-docs.md:130` 的布局条款仍括注「一次迭代（worktree = 分支 = feature）一个目录」。
- **默认值侧**：`norms/agents-defaults.yaml:141`（活迭代行注释）与 `:142`（页脚说明，仍教「页脚 `**分支**` 全 ref / `**批次**`」）。
- **项目 context 侧**：`openspec/config.yaml:12` 的 dev-notes 行含同一恒等式，并复述了三件套与嵌套布局。
- **入口实现现状**：入口迭代解析仍以页脚 `**分支**` 为匹配键（F-02，实现面，不在本 change 范围）。
- **实施期新增两处**（台账未列，复核时 grep 命中）：`norms/core/AGENTS-glossary.md:34` 的「迭代」词条（`迭代 = worktree = 分支 = feature`）与 `norms/flow/AGENTS-test-flow.md:15` 的落点句（同款括注）。
- **合法保留项**：`norms/agents-defaults.yaml:154` 的「原分支全 ref」属**历史迭代目录**归档锚，非活迭代页脚口径，不改。
- **实证**：`dev-notes/feature/2026.11.22-docs-restructure/README.md:17` 在声明制落地后仍新写 `**分支**` 行。
- **`AGENTS-test.md`**：台账记「:102 存疑」；复核无该恒等式 → 本 change 不改该文件。

## Goals / Non-Goals

**Goals**

- 删除六处仍在教旧恒等式的正文 / 注释（台账记四处 + 实施期复核新增 `AGENTS-glossary.md` 词条与 `AGENTS-test-flow.md` 落点句），消除 `AGENTS-docs.md` 文件内自相矛盾。
- 使新建迭代的默认模板（defaults 注释）与声明制一致，遏制 `**分支**` 行继续被新写。

**Non-Goals**

- 不改入口迭代解析实现（F-02）。
- 不改存量迭代 README 的旧 `**分支**` 行（`:144` 明定读入忽略、不回改）。
- 不改 `AGENTS-test.md`（已清，避免空改动）。
- 不新增 checker 判据。

## Decisions

### D1 `AGENTS-docs.md:130` 保留布局、删除恒等式、身份改指针

改写为「一个迭代一个目录 `<YYYY.MM.DD>-<feat_dir>/` ……」，删除「（worktree = 分支 = feature）」括注；身份口径不再在此处定义，改为指向同文件 §1.8（`见 §1.8「迭代身份权威（声明制）」`），[禁止] 复述该节正文。

- 理由：布局（目录命名与批次前缀）与身份（声明制）是两个主题；根 `AGENTS.md` §六.7 主题单一权威要求不重复定义。
- 备选：把 :130 整条并入 §1.8。否决——会让 §1.8 段落过载，且布局条款在层 2 枚举附近更易被读到。

### D2 `agents-defaults.yaml` 页脚说明改为声明制字段

`:141` 注释删恒等式（保留「前缀是受理日批次，不是发布版本」这一有用信息）；`:142` 页脚说明改为「页脚 `**批次**` / `**change 清单**`（声明制，见 `AGENTS-docs.md` §1.8）；纯文档迭代另加 `**形态**：纯文档`」。

- 理由：目标是「不再教旧写法」，而不是在此处定义完整页脚规范；故只列字段名 + 指针。

### D3 `openspec/config.yaml:12` 只删恒等式

该行其余内容（目录、三件套、历史迭代目录、非迭代产物、台账、权威指针）保留——它承担 AI 取落点的职责；只删「（worktree = 分支 = feature）」。

- 备选：整行重写为纯指针。否决——会让 context 丢掉落点信息，与「项目 context 是注入 AI 的项目事实」相悖。

### D4 `AGENTS-test.md` 不改，台账记「已清」

复核（2026-11-27）该文件无「worktree = 分支 / 分支 = feature」形态；若为满足台账描述而硬改，属制造空改动。

### D5 引擎侧补声明制放行分支（实施期新增）

`resolve_iteration` 在唯一候选且页脚无 `**分支**` 时：若 README 含 `**change 清单**` 声明 → `ok`（reason 记「声明制形态确认」）；若两者皆无 → 仍 `mismatch`（fail-closed）。

- 理由：本批新建的声明制迭代 README（无 `**分支**` 行）被门禁判 `mismatch`，导致证据层全判 `missing`（假红）；入口 `deploy.sh:349/377` 早已有同口径放行分支，引擎未跟上。不修则「声明制形态」的迭代无法通过准出 / 准入。
- 备选：迭代 README 补回 `**分支**` 行。否决——等于宣布声明制不可用，与本批目标相反，且会让每个新迭代继续写已删字段。

## Risks / Trade-offs

- [Risk] 删掉注释后，作者仍凭记忆写 `**分支**` 行 → 缓解：defaults 页脚说明显式列出正确字段；且入口侧旧行本就被忽略（`:144`），不产生判定影响。
- [Risk] `:130` 改写后与 §1.8 的措辞不一致（如目录命名细节） → 缓解：改后跑 `check_norms.py` 复核引用与旧名，并人工对读两处。
- [Trade-off] 存量迭代 README 仍带旧行 → 接受：`:144` 已明定不回改；清理存量属另一对象。

## Migration Plan

1. 改 `AGENTS-docs.md:130`；
2. 改 `agents-defaults.yaml:141` / `:142`；
3. 改 `openspec/config.yaml:12`；
4. 复跑 `check_norms.py`、`check_declaration_keys.py`；
5. 台账：F-153 由 admit 阶段关闭；F-10 / F-02 作为同域关联行在报告中记明「不在本 change 范围」。

回滚：三处文本还原即可。

## Open Questions

（无）
