# Design

## Context

规范体系把「规则正文」与「可迭代取值」分置：规则住 `norms/**/AGENTS-*.md`，取值住 `norms/agents-defaults.yaml`。当前三处越界：① 内容面闭集在 AGENTS-docs 与 closeout 两份、互相回指；② 轻量通道的取值（`docs/` · `articles/` · `dev-notes/`、`files ≤ 3`、`lines ≤ 60`）在 workbench §一 写死，`admission.lightweight` 另有一份；③ host 内部结构在 AGENTS-docs 与 `layout.dev_notes.host` 双写。`check_norms.py` 本次跑出 0 error / 12 warning（既有 advisory，未新增）。

## Goals / Non-Goals

**Goals:**

- 每类规则只有一个维护点：内容面闭集 = closeout §三；host 结构 = defaults layout；轻量取值 = defaults admission；trigger 段 = §二 的机械投影。
- 消除 `:12` / `:13` 的互斥：负向面「不论规模免 change」优先，阈值只作用于其余改动。
- 删 norm-authoring §四 对 §六.2 的重复必填句，保留其文件尾细则增量。
- `check_norms` 0 error；核心快照 / 镜像 0 不一致。

**Non-Goals:**

- 不改任何流程行为、不改 checker 实现、不改 `admission` / `triggers` 的取值本身。
- 不重排 `AGENTS-docs.md` §1.8 的其它条款；不把内容面表迁进 AGENTS-docs（反向迁移同为第二份维护）。
- 不处理 `check_norms` 的 12 条既有 advisory（属 F-178 / F-169 族，另批）。

## Decisions

### D1 内容面闭集归 closeout §三

closeout §三 是审计路由的执行标准，取值与审计能力天然同处；AGENTS-docs §1.8 只负责「迭代页脚必须声明内容面」与调用时机。把「唯一权威」写进 closeout §三，AGENTS-docs 保持单向指针（既有句已如此），环解除。

### D2 host 结构归 defaults layout

`layout.dev_notes.host` 已列四类落点与命名规则，规范再抄一份只会漂移。AGENTS-docs §1.8 改为指针，保留「每次动作一个子目录」的豁免语义（那是规范判断，不是取值）。

### D3 轻量通道：流程归 workbench，取值归 defaults

workbench §一 保留「什么算小改、怎么走通道、负向面」的流程判据；白名单 / 阈值 / 排除面全部引用 `admission.lightweight`。`:12` 补「不论规模均免 change」一句，`:13` 改为「**其余**改动」——负向面与阈值不再作用于同一集合，互斥消失。`check_lightweight_channel.py` 本就读 defaults，无需改代码。

### D4 trigger 段是投影，不是权威

根 `AGENTS.md` §2.3 已写明「本表仍是加载条件的唯一权威，§六.1；信号只出应加载清单，不阻断」。本 change 只在 `triggers:` 段头加同义注记，让取值面读者不必回翻根文件才能判断归属；不改 §六.1 正文（避免重复声明）。

### D5 norm-authoring §四 去重

§六.2 已定义「最后更新 / 版本」的必填义务与语义；norm-authoring §四 只保留「禁重复行 / 可选项 / 文件尾细则」增量，必填句改指针。这与 §四 标题「承接 §六.2 的非版本部分」一致。

## Risks / Trade-offs

- **指针断链**：AGENTS-docs → defaults 的路径为 `../agents-defaults.yaml`（`norms/core/` 起算），与既有 `./norms/...` 仓根基址混用；本 change 用本节相对路径（`../`）以符合「文件所在目录」解析，`check_norms` 的 norm-ref-direction advisory 不新增。
- **closeout 快照**：`closeout-orchestration.md` 是核心契约，必须走 `sync_core_snapshot.py` 再生；手改快照会被 `--check` 打红，已在任务中固化。
- **负向面「不论规模」**：可能被用来把大改伪装成措辞修订；`check_lightweight_channel.py` 的「无行为契约变更」项与 `Lightweight-Channel` trailer 仍兜底。
