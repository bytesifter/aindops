# Tasks

## 1. §1.8 台账口径回写（F-134 第 1 落点）

- [x] 1.1 改 `norms/AGENTS-docs.md` §1.8 常驻台账页条：committer = skill → 事件流事实面 + 两本 md 为 `ledger.py render` 只读投影 + 写动作经 `ledger.py append` 落事件即提交（committer = ledger CLI）+ [禁止] 直接编辑投影；措辞对齐源 = `ledger.py` `doc_header` 与 `ledger-standards.md` §九-§十；不触碰「台账四 skill」枚举段。验证：`check_norms.py .` rc=0，且该行 grep 含「只读投影」与「ledger CLI」。
  - 实施记因（2026-11-23）：并发会话（session-1b9f9969）曾重写 :142 后被回滚至 HEAD 基线；经用户裁决由本会话按工件 design 措辞重做（converge 1.1 关闭归口语义点一并恢复），五项 grep 判据全 True、check_norms rc=0。
- [x] 1.2 `norms/agents-defaults.yaml` `layout.dev_notes` 树图补 `ledger/`（事件流按月 JSONL 分片）与 `raw/`（外置原件 + `manifest` 指针面）两节点及一行注释。验证：YAML 解析通过（`python -c "import yaml,io;yaml.safe_load(io.open('norms/agents-defaults.yaml',encoding='utf-8'))"`）且 grep 含两节点。
  - 实测：yaml ok；`ledger/` / `raw/` 节点均 True（2026-11-23）。

## 2. 随包标准降指针（F-135）

- [x] 2.1 `skills/and-env-tidy/references/governance-standards.md` :68 段删除与 `norms/AGENTS-deploy.md` §八 逐句对应的三句红线复述，替换为 §八 指针（带 §锚），保留治理轮执行面（测量器调用 / 报告小节）。验证：grep 该文件不再含「filter-repo」复述句，且含 `AGENTS-deploy.md` §八 指针。
  - 实测：filter-repo 复述残留 False、`../../../norms/AGENTS-deploy.md` 指针 True、check_norms rc=0（2026-11-23）。段标题同步改「体积预算软监控（治理轮执行面）」。

## 3. 模态闭集恢复（F-136）

- [x] 3.1 `norms/AGENTS-priority.md` :61 `[可]` → `[推荐]`。验证：`norms/` 全仓 grep `[可]` 命中 0 处，`check_norms.py .` rc=0。
  - 实测：norms 全仓 `[可]` 残留 0、check_norms rc=0（2026-11-23）。

## 4. 集成复核

- [x] 4.1 全量守卫复跑：`check_norms.py .`、`ledger.py precommit`（两本台账投影对拍）全绿；F-134 / F-135 / F-136 关闭材料留痕（关闭行引用本 change 与证据指针）。
  - 守卫实测：check_norms rc=0、ledger precommit ok（2026-11-23）。
  - 关闭材料预置（admit 归档按承接消费）：F-134 一句话「§1.8 回写台账投影口径（committer = ledger CLI）+ layout 补 ledger/ raw/ 图」、依据 = 本 change + `AGENTS-docs.md:142` + `agents-defaults.yaml layout.dev_notes`；F-135 一句话「governance-standards 瘦身红线复述降 `AGENTS-deploy.md` §八 指针」、依据 = 本 change + governance-standards.md §四 体积预算条；F-136 一句话「AGENTS-priority.md 模态 `[可]` 复位 `[推荐]`，闭集恢复三档」、依据 = 本 change + `AGENTS-priority.md` §4.2 复发计数锚条。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
