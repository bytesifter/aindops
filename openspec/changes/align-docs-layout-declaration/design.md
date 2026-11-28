# Design

## Context

- **权威分工**：`AGENTS-docs.md:31` 把「完整布局」的权威指给 `norms/agents-defaults.yaml` 的 `layout.docs`；同文件 §1.2 / §1.8 定义子目录必建规则与层 2 枚举（`:122` 已含 `reference`）。
- **现状缺口**：`layout.docs`（`agents-defaults.yaml:103-114`）无 `reference/` 行；`openspec/config.yaml:19-20` 参照系只列 `charter.md` / `architecture/` / `user-guide/`。
- **机械守卫现状**：`check_norms.py` 校层成员 / 引用 / 旧名，不校 `layout.docs` 与 §1.2 枚举的一致性；`check_no_loose_defaults.py` 约束默认值不散落到规范正文。故本 change 无「改了就被拦」的既有守卫。
- 动机见 `proposal.md` §Why，此处不重述。

## Goals / Non-Goals

**Goals**

- 默认值权威（`layout.docs`）与项目 context 两处声明面追上规范正文的层 2 枚举。
- 保持单一权威：枚举权威仍在 `AGENTS-docs.md` §1.2 / §1.8，`layout.docs` 与 context 只做投影。

**Non-Goals**

- 不改层 2 枚举、不新增 / 删除文档类型（`reference` 的类型裁决已由规范正文承载）。
- 不改 `layout.docs` 的其他行、其他 layout 段，以及 `docs/README.md` 的类型表。
- 不引入 `layout.docs` ↔ 层 2 枚举的机械对拍（见 D3）。

## Decisions

### D1 `reference/` 插在 `technical/` 之后、`concepts/` 之前

按 `AGENTS-docs.md:122` 的枚举次序（charter / architecture / technical / reference / concepts / user-guide / api-reference / developer-guide / assets / getting-started），树内按同一相对次序插入，使后续任何「树 ↔ 枚举」对拍的成本最低。

- 备选：追加到末尾。否决——顺序与枚举漂移会让未来的对拍先要处理排序噪声。

### D2 config context 只做指针式增量

`openspec/config.yaml` 的参照系行补 `technical/`、`concepts/`、`reference/contracts/` 三项，不复述 §1.2 的必建 / 条件必建规则。

- 理由：根 `AGENTS.md` §三要求项目根与 context 为指针式，禁止复制权威源内容；context 只需让 AI 取得到落点。
- 备选：把 §1.8 的四层结构整段抄进 context。否决——重复权威且随规范改动即腐化。

### D3 不做 `layout.docs` ↔ 枚举的机械对拍

- 理由：本 change 是声明面同步，不是新增判据；对拍需先定义「YAML 块标量的树形文本 ↔ 中枚举行」的解析规则，成本与当前收益不匹配。
- 备选：在 `check_declaration_keys.py` 内加一项对拍。否决——超出本 change 的对象；若后续同类漂移复发，另立 change 定义判据（可与 `check_norms.py` 的「默认值分离」维度合并裁决）。

## Risks / Trade-offs

- [Risk] `layout.docs` 是 YAML 块标量，缩进错一个空格即破坏解析 → 缓解：改动仅插一行且沿用同级缩进；改后跑 `check_declaration_keys.py` 与 `check_norms.py` 复核。
- [Risk] 下游项目已建 `docs/` 但无 `reference/` → 缓解：本 change 只补声明，不强制迁移；目标项目按自身需要建目录。
- [Trade-off] context 与 §1.8 之间仍有投影重复面 → 接受：本 change 只对齐不合并，合并属规范正文重构（另案）。

## Migration Plan

1. `norms/agents-defaults.yaml` 的 `layout.docs` 插入 `reference/` 行；
2. `openspec/config.yaml` 参照系行补三项；
3. 复跑 `check_norms.py`、`check_docs.py`、`check_declaration_keys.py`；
4. 台账：F-152 由 admit 阶段关闭；F-128 同批关闭（裁决已由规范正文承载）。

回滚：还原两行即可，无运行时代码依赖。

## Open Questions

（无）
