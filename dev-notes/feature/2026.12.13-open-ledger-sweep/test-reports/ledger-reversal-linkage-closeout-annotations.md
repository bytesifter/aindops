# ledger-reversal-linkage 收口注记证据（tasks 5.1 / 5.2）

- 执行时刻：2026-12-13（master 侧，单写者面）
- 执行形态：PWD = master worktree（`D:\code\andops`，入口纪律满足）；引擎 = 分支 `feature/open-ledger-sweep` 新版 `ledger.py`（终态注记通道为本 change 实施产物，pre-merge 自举执行）；`--root .` 落 master，写动作全部落在 master 侧 git 与投影
- 通道语义：update 作用于已关闭行 = 依据列**整格覆写**（ledger.py replay :2067-2079），故两笔事件 payload 均为「投影现状格原文 + 注记」拼接，原文零丢失

## 事件与结果

| 事件 | 提交 | push | payload 要点 |
|------|------|------|--------------|
| update D-06（stage=governance，actor=ledger-reversal-linkage） | `docs(ledger): update D-06` | pushed | 依据格 = 原 2026-11-18 成本侧拒绝理由全文 + 「；改判：D-20（split-skills-single-mode，2026-11-19 交付一 mode 一 skill 拆包 17→28），本行 2026-11-18 成本侧裁决被交付事实证伪——反转链经 change ledger-reversal-linkage 终态注记通道补写（2026-12-13）」 |
| update D-20（同上） | `docs(ledger): update D-20` | pushed | 依据格 = 原 close 依据全文 + 「；改判来源：D-06（2026-11-18 成本侧拒绝，被本行交付证伪）——反转链经 change ledger-reversal-linkage 终态注记通道补写（2026-12-13）」 |

## 对拍复核

- 注记在位：`dev-notes/backlog.md` D-06 行含「改判：D-20」×1、D-20 行含「改判来源：D-06」×1（Select-String 计数 1 / 1）
- `check_issue_ledger.py` / `check_demand_backlog.py`（新引擎，positional root=master）：双 **rc=0**（投影 ≡ render；replay 无「未登记」finding）
- master `ahead=0`（全部已推送）

## 关联

- 机制来源：ledger-contract.md §三「决策反转可追溯」条款 + 终态注记通道（本 change 引擎三处之一）
- 关闭交接：F-206 关闭注记交 admit 复核；下轮 aind-project-audit 复审 C2 / C9 格

**最后更新**：2026-12-13
**版本**：1.3.0
