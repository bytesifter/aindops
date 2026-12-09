# 一致性核对报告：admission-trigger-signals

- 核对时刻：2026-12-09（qualify 闭环步骤 4）
- 核对对象 = 前置门禁口径的 change 列表（本步重取）：`audit-norm-meta-injection` / `add-trigger-mechanical-signals` / `define-openspec-admission-criteria`
- 核对方式：只读（对照 change 工件与代码 diff；openspec 无 `verify` CLI 子命令，逐 change 人工比对）
- 判定口径：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判停下；其余 finding 记账继续

## 一、`audit-norm-meta-injection`

| 声明（proposal / design） | 代码事实 | 判定 |
|---|---|---|
| §六 二分：读者遵守面留常驻、写作细则迁出 | `norms/core/AGENTS-norm-authoring.md` 新增（§一 准入三问 / §二 事实纪律 / §三 引用方向 / §四 元数据 / §五 增删流程） | 一致 |
| §六.1–§六.10 编号与 `Q1/Q2/Q3` 字母锚冻结 | 根 `AGENTS.md` §六 十条条目齐全，`Q1/Q2/Q3` 仍在 §六.8；`check_norms` 锚解析 0 error；`§六.8 Q1` 6 处引用可解析 | 一致 |
| Q2 中间档落点裁决 = 触发型文件 | 新文件 §1.2 含「中间档落点裁决」段，明确钩子表不适用 | 一致 |
| §六.2 版本分派不迁（由 F-112 承接） | §六.2 保留原句，未改措辞 | 一致 |
| 不动审计面 | 未改 `aind-norm-audit` 任何文件 | 一致 |

findings：无。CRITICAL（带位置证据）：0。

## 二、`add-trigger-mechanical-signals`

| 声明 | 代码事实 | 判定 |
|---|---|---|
| `triggers:` 段落 `norms/agents-defaults.yaml` | L469 起 12 条映射，覆盖 skills/deploy/openspec/dev-notes/articles/cli/norms 七类 | 一致 |
| 新守卫 `check_trigger_load.py`（advisory，非硬门禁） | 输出 `{matches, expected, declared, missing}`；`missing` 空 → rc=0；不做阻断 | 一致 |
| 覆盖 D-34 承接面 | `AGENTS.md` 与 `norms/**/AGENTS-*.md` → `AGENTS-norm-authoring.md` 两行齐备 | 一致 |
| 收口链消费 | `verify-standards.md` §九、`integration-standards.md` §十 各含「触发面加载清单」模板行 | 一致 |
| 不接宿主 hook / 不做已读锚硬判 | 代码无 hook 调用、无「已读」判定逻辑 | 一致 |

findings：无。CRITICAL（带位置证据）：0。

## 三、`define-openspec-admission-criteria`

| 声明 | 代码事实 | 判定 |
|---|---|---|
| `admission:` 段落 `agents-defaults.yaml` | L499 起：白名单 `docs/` `articles/` `dev-notes/`、排除台账四册 + `dev-notes/ledger/`、`max_files=3`、`max_changed_lines=60`、`trailer=Lightweight-Channel` | 一致 |
| 守卫取硬判（四项） | `check_lightweight_channel.py`：trailer / 白名单 / 阈值 / 行为契约面各报 finding，rc=1 阻断 | 一致 |
| §一 追加负向面 / 阈值 / 免开通道 | `AGENTS-workbench.md` §一 四条齐备，含 `Lightweight-Channel` 与守卫指针 | 一致 |
| §5.3 补「开发工作」定义并互指 | `AGENTS-project.md` §5.3 含定义句 + 指向 `./norms/flow/AGENTS-workbench.md` §一 | 一致 |
| 白名单不含 `norms/` `skills/` `cli/` `deploy/` | `paths` 仅三目录，行为契约面前缀在 checker 中单独硬判 | 一致 |

findings：无。CRITICAL（带位置证据）：0。

## 四、结论

- 三 change 的声明与代码事实全部一致，**无带 `<file>:<lines>` 证据的 CRITICAL**。
- 记账项：`openspec` 无 `verify` CLI 子命令（工具面缺口，已在验证报告登记建议）。
- 本报告仅作记账，[禁止] 作为 `aind-feature-admit` 门禁输入。

**最后更新**：2026-12-09
