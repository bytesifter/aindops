<!-- andops:snapshot from norms/core/skill-input-contract.md @ db0a8e928c45 -->
﻿# skill 入参契约（skill-input-contract）
> 类型：**契约**

本文件是 `SKILL.md`「入参」章的**操作面**（示例 / 陷阱 / 迁移维护）。**形态判据的规则正文**在 `norms/core/AGENTS-skill.md` §三「入参表」；本文件不复述判据，只给可直接照抄的样例与结构说明。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
> 守护：`./skills/_shared/tests/check_skill_contracts.py` 的 I6a / I6b / I6c / I6d。

## 一、为什么要有表

加载面（宿主 `skill` 工具）**零参数**：模型读到的是整篇 `SKILL.md`，不存在由宿主注入的参数绑定。入参表是唯一能让「人 / 调用方点名」被模型看见、并被守卫复核的位置——[禁止] 把入参写成散文（散文无法做必填校验，也无法回答「这个参数到底被谁消费」）。

缓解条款：表上方说明行的义务与判据见 `norms/core/AGENTS-skill.md` §三「入参说明行」（守卫 I6d 断言该行存在）；本节只给样例：

> 加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

## 二、样例（照抄模板，非判据）

`aind-workitem-close` 的入参章样例：

```markdown
| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `ledger` | 可选 | `dev-notes/issues.md` 或 `dev-notes/backlog.md` | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --ledger | 取声明默认 |
| `id` | 必填 | — | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --item | 停止并报原因 |
| `change` | 必填 | — | 路径 | 不适用（无引擎消费面） | 停止并报原因 |
```

散文说明（参数语义、边界）放在表**之后**。

## 三、引擎绑定的正确写法与常见陷阱

| 写法 | 预期判定（由 norms §三派生） | 说明 |
|------|------|------|
| `skills/_shared/worktree_inventory.py --only` | [通过] | 脚本存在且 `--only` 命中参数解析段 |
| `skills/_shared/scripts/ledger/ledger.py --item --ledger` | [通过] | 每个 `--x` 均须命中 |
| `deploy/deploy.sh test --async` | [通过] | 动词族：非 `--` token（`test`）命中 `verb_test()` 声明，`--async` 按参数解析段判定 |
| `./skills/_shared/worktree_inventory.py --only` | [失败] | `../` 会越出仓库根（守卫按 `ROOT / <首 token>` 拼接），被判「脚本不存在」 |
| `skills/_shared/worktree_inventory.py`（无参数串） | [失败] | 有真实绑定参数却留空，属漏声明 |
| `不适用（无引擎消费面）` | [通过] | 仅当确无引擎消费面；[禁止] 用此措辞掩盖真实参数 |

- 路径基准与「参数解析段」的具体判据见 `norms/core/AGENTS-skill.md` §三；本表只示范正误形态，判定结论以该节判据为准。

## 四、与「加载面零参数」的关系

- 宿主不传参是平台事实，本契约 [禁止] 试图改 harness；
- 表的作用是让参数**可见且可校验**，不是让宿主传参；
- 缺参数时 skill [必须] 按「缺席行为」列落处置（停止 / 取声明默认），[禁止] 静默按全量处理而不声明范围。

## 五、F-118 测量口径草案（只记口径，不实现计量）

- **现象**：单次 `aind-env-tidy` 常驻加载 ≈45.6KB（`SKILL.md` 6.8KB + `governance-standards.md` 20KB + `governance-report.md` 18.8KB），动手前即付；全仓无 token / 上下文字节计量。
- **计量对象**：每 skill 常驻面（`SKILL.md` + 其「标准驱动」章引用的 `references/`）+ 每次执行的落盘产出字节。
- **落点**：迭代 `test-reports/` 或治理报告的口径小节；**不进产品代码、不写守卫断言**。
- **归属**：实现归同源需求 D-25（`budget-aind-slim-skill-context`）；本契约只记录口径，避免与 D-25 双实现。

## 六、迁移与维护

- 改**判据**（列、取值闭集、绑定形态、解析段口径）→ 同轮改 `norms/core/AGENTS-skill.md` §三与 I6a / I6b / I6c / I6d 断言，再回来更新本节示例；
- 新增 / 修改本文件样例 → 只影响操作面，不改变判据；
- 引擎新增参数 → 该 skill 的绑定列同步更新（[禁止] 先写文档后补参数）；
- 每次改 `SKILL.md` 行为正文 [必须] 提升 frontmatter `version`，并跑 `./skills/_shared/local_copy_sync.py` 同步副本。

**最后更新**：2026-12-10
**版本**：0.3
**相关文件**：`norms/core/AGENTS-skill.md` §三（形态判据规则正文）、`./skills/_shared/tests/check_skill_contracts.py`（守护）、`./inventory-contract.md`（盘点引擎过滤参数契约，绑定示例来源）
