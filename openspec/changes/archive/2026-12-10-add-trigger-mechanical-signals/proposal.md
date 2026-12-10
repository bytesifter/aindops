# Proposal: add-trigger-mechanical-signals

## Why

`AGENTS.md` §2.2 触发层 6 个文件的加载条件全是**散文触发词**（「存在 `articles/` 产物」「遇到飞书链接」「变更工作台作业」「开发 / 修改 `skills/`」「开发 / 修改 `deploy/`」「登记问题、定级需求」），「是否命中触发条件」无任何机械锚点，只能靠会话自述。§六.8 Q2 的中间档「钩子表检查」只覆盖 openspec 流程内部检查点（`AGENTS-workbench.md` §三 12 行），触发层加载本身不在其中。

后果有二：① 漏加载的产物违规只能在后续审计轮发现，返工一轮；② 每轮开发对触发条件的命中判定不可复核，也无法在收口报告中留证。批次同树的 `audit-norm-meta-injection`（D-34）刚落定「元规则中间档落点 = 触发型规范文件」，其新文件 `AGENTS-norm-authoring.md` 的触发面（写 / 改 `AGENTS-*.md`）同样需要本 change 提供信号——两 change 构成「落点 + 信号」的闭环。

## What Changes

- **信号形态裁决（三选一）**：落 **路径触碰映射 + 清单化 advisory**。否决「宿主 hook」（强依赖宿主能力、不可跨宿主移植）与「已读锚硬判」（「是否已读某规范」无机械可观测面，硬判会造出假红）。信号只做「应加载清单」的清单化输出，不做硬门禁。
- **映射数据落 `norms/agents-defaults.yaml` 新增 `triggers:` 段**：`paths`（仓库根相对 glob，`dir/` 前缀表示目录）→ `norms`（应加载的规范文件列表）。落取值面的理由：路径映射随目录演进迭代，属 §六.5「可迭代默认值」；规则判据仍在 §2.2，本段只是机械信号的取值数据（不构成第二份清单，§六.1）。
- **新增守卫 `skills/_shared/tests/check_trigger_load.py`**：输入一轮触碰路径集（缺省取 `git diff --name-only <base>`），输出 `expected`（应加载规范清单）/ `declared`（报告中已声明加载的清单）/ `missing`（应当但未声明），advisory 输出供人复核；退出码语义对齐既有 checker（0 = 无 missing；1 = 有 missing）。
- **映射覆盖 D-34 承接面**：`AGENTS.md`、`norms/**/AGENTS-*.md` 的触碰 → `AGENTS-norm-authoring.md`（D-34 新文件）；同时覆盖既有 6 个触发表行。
- **收口链消费**：`aind-feature-qualify` / `aind-feature-admit` 的报告留痕节新增「触发面加载清单」一行（引用 checker 输出，不复制判据）。

## Capabilities

### New Capabilities

（无。本仓 `openspec/` 只作变更工作台、不设 specs，`AGENTS.md` §六.9；`.openspec.yaml` 已声明 `skip_specs: true`。本 change 交付机械信号与守卫，不产生能力级行为契约。）

### Modified Capabilities

（无。同上。）

## Impact

- `norms/agents-defaults.yaml`：新增 `triggers:` 段（路径 glob → 规范文件映射，含 D-34 新文件一行）。
- `skills/_shared/tests/check_trigger_load.py` + `test_check_trigger_load.py`：新增（守卫与单测）。
- `AGENTS.md` §2.2：触发层各行加「机械信号见 `agents-defaults.yaml` `triggers:` 段」指针（不复制映射表，§六.1）。
- `skills/aind-feature-qualify/references/verify-standards.md`、`skills/aind-feature-admit/references/integration-standards.md`：报告留痕节新增「触发面加载清单」一行。
- 不改：§六.8 Q2 的档位判据（D-34 已裁）；钩子表（不在 openspec 阶段，不适用）。
- 下游影响：`triggers:` 段随 `aind update` 分发；下游项目的路径集合不同，映射按可迭代默认值被项目声明面覆盖。

## 触碰路径

```text
norms/agents-defaults.yaml
skills/_shared/tests/check_trigger_load.py
skills/_shared/tests/test_check_trigger_load.py
AGENTS.md
skills/aind-feature-qualify/references/verify-standards.md
skills/aind-feature-admit/references/integration-standards.md
```
