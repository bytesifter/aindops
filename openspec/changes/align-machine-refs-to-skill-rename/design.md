# Design

## Context

（动机与实测后果见 `proposal.md` — Why，此处只列约束。）

- **改名已完成**：master 的 `align-skill-naming` 把 8 个 skill 改名，并在**两棵树**（`skills/` 与 `.opencode/skills/`）落地；旧名路径实测皆不存在，`check_skill_residue.py`（I1 空壳 / I2 悬空 spec）**0 命中**。本 change 只处理**引用跟随**，不处理改名本身。
- **测试的既有形态**：`HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"` → `ROOT="$(cd "${HERE}/../../.." && pwd)"` → **再拼 skill 名**（写死）。即：根路径本已自推导，写死发生在最后一步。
- **自推导先例**：`skills/_shared/tests/check_skill_residue.py` 用 `ROOT = Path(__file__).resolve().parents[3]`，从不写死 skill 名。
- **当前红灯基线（实测）**：① `registry-ui-surface.test.sh` 与 `prepare-configure-contract.test.sh` 因 `/skills/and-machine/...` 不存在而 **FAIL**（含 `grep/cp: No such file or directory`）；② `openspec validate declare-registry-ui-surface` 报 **"Archive would refuse this delta: and-machine: target spec does not exist"**；③ `check_skill_copy_sync.py` 红——**已定位为"未解 merge 冲突"的投影**（两文件只差冲突标记里的路径标签），不属本 change。
- **归属边界**（`proposal.md` Impact 非目标）：同步主干 / 解内容冲突 / 推送 / `.opencode` 副本再生，均不在本 change。

## Goals / Non-Goals

**Goals:**

- `and-machine-manage` 的测试/守卫**改名免疫**：不再写死自身 skill 名。
- 两个在飞 change 的**命名引用与 spec delta 路径**跟随新名，恢复"可校验、可归档"。
- 把"不得写死自身 skill 名"写成**不变量 + 离线确定性守卫**（含负向），防下一个改名周期重演。

**Non-Goals:**

- 不代解 `and-machine-manage/SKILL.md` 等 **merge 内容冲突**（两侧同区域，属冲突解决）。
- 不代做**同步主干 / 推送 / `.opencode` 副本再生**（分别归 `and-feature-qualify` 与 `and update`）。
- 不改任何**行为 / 能力语义 / 配置**。
- 不做"在飞 change 自动跟随改名"的**制度机制**（记为观察项）。

## Decisions

### D1 · 测试的路径来源：**从自身位置推导**，而非把旧名硬改成新名

```
  OLD  RFILE="${ROOT}/skills/and-machine-manage/scripts/provision/configure-k8s.sh"
  NEW  SKILL="$(cd "${HERE}/.." && pwd)"; RFILE="${SKILL}/scripts/provision/configure-k8s.sh"
```

**替代**：(a) 把 `and-machine` → `and-machine-manage`（这次能过，下次改名再红——我们正在还的就是这笔债）；(b) `git rev-parse --show-toplevel` 求根——**仍需拼 skill 名**。
**理由**：与文件内既有的 `HERE` 推导是**同一条链**，只删掉最后一步"拼名"；并且与项目先例（`check_skill_residue.py` 的 `__file__` 推导）一致。**一处改动同时消灭 9 处引用**。

### D2 · 守卫的形态：限定射程，避免误伤夹具

新增 `skills/_shared/tests/check_skill_self_ref.py`（离线）：断言 `skills/and-*/tests/*.test.sh` 内**不得出现** `${ROOT}/skills/and-`（或 `.opencode/skills/and-`）形式的**自身路径**。

**替代**：(a) 只靠 review（无门禁，必复发）；(b) 全仓正则禁 `skills/and-` —— 会**误伤** `test_check_skill_residue.py` 里用**假名**做的断言夹具（`"skills/and-foo/（缺 SKILL.md）"`、`"and-retired-cap"`）。
**理由**：把射程限定在**真实缺陷形态**（shell 测试把自己的目录写死）；假名夹具不在射程。
**已知覆盖边界**（非遗漏）：不覆盖 `.py` 侧同类写法、不覆盖非 `tests/` 的脚本——不追条款（禁规则增生）。
守卫自身 [必须] 自推导根路径（同 D1），否则它会被下一次改名一并打坏。

### D3 · 在飞 change 的引用：按**引用类型**分别处理，不做全局字符串替换

| 引用类型 | 处置 |
|---|---|
| 能力名 / 目录路径（`skills/and-machine/...`） | [必须] 改新名 |
| spec delta **路径**（`specs/and-machine/`） | [必须] **移动**到 `specs/and-machine-manage/` |
| delta **正文**里的能力名（"本项目采用 `and-machine` skill"） | [必须] 改新名 |
| 若存在"旧名 → 新名"的**沿革陈述** | 保留原样（那是历史，不是引用） |

**理由**：避免把"记录改名这件事"的文本也改掉。
**顺序**：先移动 delta 路径 → 再改正文与引用 → 最后 `openspec validate` 复检（`proposal.md` 里那条"归档会被拒"必须消失）。

### D4 · 不变量落点：`references/machine-standards.md` §四 能力面，新增一条

与既有 `§4.7 对外面四闭合` / `§4.8 prepare↔configure 契约` **同层**（skill 内部行为标准 + 确定性校验指针）。不新增地板护栏（G1–G6 不变）。

### D5 · 与收口的边界：本 change **不含**同步主干 / 解内容冲突 / 推送

**理由**：`./norms/AGENTS-test.md` §四.1 明令 tasks [禁止] 承载收口指派（准出 / 收口 / 归档 / 推送分支 / 合并主干）。且 `SKILL.md` 的未解冲突是**内容**合并（两侧同区域改了不同字段），与"改名类引用"不同类，不代解。

### D6 · spec 边界：`skip_specs: true`

不改变任何能力的 requirement（`and-machine-manage` 采用范围枚举不变）；行为标准变更按该 spec 自身场景不产生 delta。先例：`harden-skill-rename-residue`、`align-machine-component-image-names`。

## Risks / Trade-offs

- **[改动面比"硬改名"大]**（6 文件 / 9 处 vs 2 行）→ 只修 2 处会让新纪律与现状**自相矛盾**（既有 7 处仍违规，守卫会红）；故一并改。改动是机械的（同一条推导链），风险低。
- **[守卫射程有限]** → 只覆盖 `skills/and-*/tests/*.test.sh`；`.py` 夹具与非 `tests/` 脚本不在内。记为已知边界，不追条款。
- **[本 change 会改到两个"已 complete"的 change 产物]** → 理由与先例：master 用 `harden-skill-rename-residue` 修的正是改名遗留（**不回开旧 change**）；且不改则它们**无法归档**（硬失败已证）。
- **[merge 未解冲突仍是红的]** → 本 change 不掩盖它：`check_skill_copy_sync` 与 `SKILL.md` 的红将持续到收口阶段；本 change 只保证"改名类"引用收敛后可复检。
- **[树上另有未提交产物（另一写者）]** → 动手前 [必须] 划清"哪些属本 change、哪些是他人未提交"；本 change **不吞并**他人未提交内容。

## Migration Plan

1. 6 个测试改为自推导（`SKILL="$(cd "${HERE}/.." && pwd)"`）+ `@component` 标签同步。
2. `machine-standards.md` §四 补不变量；新增 `skills/_shared/tests/check_skill_self_ref.py` + 其单测（含负向）。
3. 两个在飞 change：delta 路径移动 → 正文与引用改名（16 处）。
4. 复检：全量 `bash -n` · 6 个测试全绿 · 新守卫（含负向）· `check_skill_residue.py` · `check_norms.py` · `openspec validate`（两个在飞 change + 本 change）。
5. 回滚：`git revert`（纯引用 / 路径，无状态迁移）。

**最后更新**：2026-10-18 ｜ **版本**：1.0
