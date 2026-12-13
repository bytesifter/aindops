<!-- andops:snapshot from norms/core/ledger-contract.md @ 28ee52bf8226 -->
# 台账契约（Ledger Contract）
> 类型：**契约**

本文件是 AINDops 2.x **问题台账 / 需求台账的跨 skill 契约**：定义登记、定级、派发、关闭的交接面。台账 schema / 状态闭集 / 生命周期写在各自文件头（`./dev-notes/issues.md` / `./dev-notes/backlog.md`）；定级记法归 `./norms/flow/AGENTS-priority.md` §七；本文件只做跨 skill 契约，不复述上述正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、对象

| 对象 | 编号 | 落点 | 状态闭集 |
|---|---|---|---|
| 问题 | `F-xx` | `dev-notes/issues.md` | `待修` / `已派发(<change>)` / `暂缓` / `已关闭(...)` |
| 需求 | `D-xx` | `dev-notes/backlog.md` | `待立项` / `已立项(<change>)` / `暂缓` / 已交付 / 已拒绝 |
| 迭代需求 | `R-x` | 迭代 `requirements.md` | 本次承诺范围（不跨迭代） |

## 二、单写者

```text
feature 侧（qualify / 会话） → 只写「实施发现 + 待登记清单」，不改台账
master 侧（admit / tidy / discard / workitem-ledger） → 统一登记、定级、派发、关闭
```

- [禁止] 在 feature worktree 修改 `issues.md` / `backlog.md`。
- **台账为只读投影**（change ledger-event-store）：事实 = `dev-notes/ledger/events/` 事件流，两本 md 由 `ledger.py render` 生成；一切事实修改 [必须] 经 `ledger.py append`（唯一写入口），[禁止] 直接编辑投影 md（checker 以「投影 ≡ render」对拍守卫）。写动作判据唯一权威：`./skills/aind-workitem-register/references/ledger-standards.md` §九-§十。
- 一条待登记项 [必须] 有去向：承接 change、`暂缓(<复议触发点>)`、或关闭依据。
- 登记前查重（同证据 / 同影响面合并）；编号稳定、不复用、不重排。

## 三、生命周期（交接面）

```text
发现 / 提出
  -> 查重
  -> 定级（评分 + 档位，按 AGENTS-priority §七）
  -> 派发 / 暂缓     ← 派发动作锚：`aind-workitem-dispatch`（流程，门=人工确认）
  -> 关闭（移入索引，写关闭依据与日期）
```

- **定级与台账门禁口径**：唯一权威 = `./norms/core/AGENTS-docs.md` §1.8「常驻台账页」条（不参与准出 / 准入门禁），本文件不复述。
- `暂缓` [必须] 写可判定复议触发点；`P0 + 暂缓` 非法（F-34 裁决）。
- **派发**（`已派发(<change>)` / `已立项(<change>)`）：「去向」[必须] 记三段承接 `承接: <迭代>/<worktree>/<branch>`，三段均为**真实值**（迭代名在派发时按批次派生，[禁止] 占位值）；一次派发可锁**一批**（N 条同一迭代 / 同一工作树），锁定（提交已推送）先于建树，判据 `./skills/aind-workitem-register/references/ledger-standards.md` §八。格式判据由两本台账 checker 断言，本文件不复述。
- 关闭 **归口** 到 `aind-feature-admit`（口径唯一权威 = `./norms/core/AGENTS-docs.md` §1.8「常驻台账页」条，本文件不复述）；本 skill 执行面 = 归档该 change 时按承接反查关闭其派发的台账项（幂等）。
- **决策反转可追溯**：已拒绝行被后续交付改判时，双方依据列 [必须] 双向注记——拒绝行注记「改判：<编号> + <change>」、交付行注记「改判来源：<编号>」。注记由两个通道承载：① close / reject payload 带「关联台账」键（逗号分隔的台账编号），关闭时在索引行依据列留下正向关联；② 终态注记通道——update 事件作用于已关闭行，变更键限「依据（change / 理由）」/「关闭依据（change / commit）」，关闭后补写改判指向。压缩与投影重建 [必须] 保全两通道产出；注记写入口仍为 `ledger.py append`（[禁止] 直改投影，同上）；机制细则不复述（单源 = `./skills/_shared/scripts/ledger/ledger.py`）。

## 四、交接缝（S2 治理 ↔ 交付）

| 输入 | 输出 | 责任 |
|---|---|---|
| harvest 分析报告「候选 + 证据 + 建议类型」 | 新 `F-xx` / `D-xx`（最终判型 + 查重） | `aind-workitem-register` |
| qualify 报告「实施发现 + 待登记清单」 | 新 `F-xx` / 更新既有行 | master 侧 |
| admit 收口「未合并原因 / 异常」 | 新 `F-xx` 或更新 | admit |
| tidy / discard 执行发现 | 新 `F-xx` 或更新 | tidy / discard |
| 需求（方向 / 能力缺失） | `D-xx` | master 侧 / 人 |
| **dispatch 出口** | `已派发` / `已立项` 行（含三段承接，一批 N 条同迭代）+ 就绪 worktree（批次共用一棵） | ledger `dispatch` |
| **admit 关闭出口** | 承接指向本迭代的行移入索引段（依据 = change + merge SHA + 归档路径 + 日期） | `aind-feature-admit`（存在承接行时执行，幂等） |

- **落库义务**：台账写动作 [必须] 经 `ledger.py append` 完成——事件落盘即自动提交（`docs(ledger): <type> <id>`，committer = ledger CLI）+ 领先即 push；[禁止] 并入收口提交，[禁止] 手工编辑投影后补提交。义务正文唯一权威：`./skills/aind-workitem-register/references/ledger-standards.md` §九。

- 下游 [必须] 逐条核对：已登记 / 合并 / 暂缓（复议点）；[禁止] 静默丢。
- 台账登记结果 [必须] 在收口 / 治理报告里留痕（编号 + 评分 + 去向）。

## 五、校验

| 检查 | 权威 |
|---|---|
| 问题台账结构 / 记法 / P0 状态 | `./skills/_shared/tests/check_issue_ledger.py` |
| 需求台账结构 / 记法 | `./skills/_shared/tests/check_demand_backlog.py` |
| 投影 ≡ render(events) 全量对拍 | 两 checker 内嵌（事件流存在即生效） |
| 定级判据 / 校准锚 | `./norms/flow/AGENTS-priority.md` §四-§十 |

## 六、边界

- 本契约不做代码修复，不做门禁判定。
- 本契约不定义列 schema；schema 在台账文件头。
- 跨台账分数不可比；只在同一台账 / 同一迭代内排序。

**最后更新**：2026-12-13
**版本**：2.5
**相关文件**：`./dev-notes/issues.md`、`./dev-notes/backlog.md`、`./norms/flow/AGENTS-priority.md` §七、`./skills/_shared/tests/check_issue_ledger.py`、`./skills/_shared/tests/check_demand_backlog.py`、`./skills/_shared/scripts/ledger/ledger.py`
