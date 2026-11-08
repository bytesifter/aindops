# Design: adjust-iteration-batch-granularity（迭代批次粒度细化到日）

## Context

- 迭代层布局（`norms/AGENTS-docs.md` §1.8）：一次迭代一个目录 `dev-notes/<YYYY.MM>-<feat_dir>/`，前缀为受理月批次；目录名是纯投影，身份权威 = 迭代 `README.md` 页脚 `**分支**` 全 ref（fail-closed）。批次由人建目录时写入，入口与门禁 [禁止] 自行发明（会与受理时刻漂移）。
- 引擎两处硬编码：`dev_notes_layout.py` `_ITER_RE`（`^(?P<batch>\d{4}\.\d{2})-(?P<feat>.+)$`）与 `worktree_merge_check.py` `RE_FOOTER_BATCH`（`\*\*批次\*\*\s*[：:]\s*(\d{4}\.\d{2})`）；入口侧 `deploy.sh` `iter_dir()` 有独立 shell 解析。pytest 断言与三模板骨架、规范措辞、`agents-defaults.yaml`、`dev-notes/README.md`、`openspec/config.yaml` 均引用月粒度口径。
- 本 change 与 `add-async-test-verbs` 同分支承载（用户裁定）；必须在 rebase 取齐 master（含 `2d6125a`）后实现（引擎文件为该提交新建，rebase 前实现产生 add/add 冲突）。

## Goals / Non-Goals

**Goals:**

- 批次格式统一为 `YYYY.MM.DD`（受理日），引擎 / 入口 / 规范 / 模板 / 测试断言一次改齐，不留双口径。
- 契约套件补 `iter_dir` 解析的最小场景覆盖（布局提交遗留零覆盖）。
- 存量 2 个，已迁移：月粒度目录实际采纳 2 个（`allow-verification-mutations`、`restore-executor-quota-and-dash-idle-semantics`），2026-11-08 admit 已按受理日命名完成存量改名（提交 `310189a`）；本条原文的低估系写作时点的事实误判，特此更正。

**Non-Goals:**

- 不改迭代身份权威机制（页脚全 ref + fail-closed 判定原样）。
- 不引入「月为准 + 冲突时可选日段」的异质格式（见 D2 否决记录）。
- 不迁移任何旧布局树（`dev-notes/requirements|proposals|test-plans/<change>/` 维持原貌）。
- 不动 add-async-test-verbs 的动词异步化实现（另一 change，本分支先后承载）。

## Decisions

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 批次语义改「受理日批次」：受理时刻快照，不随迭代时长漂移；仍由人建目录时写入，入口/门禁照旧 [禁止] 自造 | 保留原批次设计两约束（非版本号、不随时长漂移）——受理日与受理月同为受理时刻快照；与收口报告日编号（`T2 20261108-0`）、工件日戳口径对齐 | 「按完成日回写」否决——完成时刻事后才能确定，违背「受理时刻」语义且门禁无法自造 |
| D2 | 两处正则精确收紧为 `\d{4}\.\d{2}\.\d{2}`（`_ITER_RE` 批次组 + `RE_FOOTER_BATCH`）；格式单一 | 单一权威 / 命名规则可陈述、可扫描；异质格式是自造复杂度 | 「月为准 + 可选日段」否决——同一层目录两种命名规则，最难陈述与扫描，与本仓单一权威哲学相悖 |
| D3 | `deploy.sh` `iter_dir()` shell 快路径同步识别日粒度；页脚确认与 fail-closed 逻辑不动 | 入口与引擎解析口径一致（否则入口回落根路径误报缺迭代目录）；身份判定层零改动 | 「入口解析交给引擎子进程」否决——入口薄基线 [禁止] 引 python 依赖，shell 侧自含解析是既定形态 |
| D4 | 存量边界条款补一句：月粒度目录无迁移规则，新迭代一律按日粒度建（原判有误——实际存量 2 个，2026-11-08 admit 已按受理日命名迁移并在此更正） | 把「为什么不设迁移」写成事实声明，防后人误补迁移代码 | 「预写迁移脚本」否决——一次性存量以 `git mv` 机械改名即可，无需为已迁完的存量留运行时代码 |
| D5 | 契约套件补 `iter_dir` 最小场景组（日格式命中 + 页脚确认 + 页脚不符 fail-closed / 缺迭代目录回落根路径并报缺） | 布局提交对 `iter_dir`/`evidence_root` 零契约覆盖（已核实 grep 无命中）；本 change 恰好触碰解析逻辑，顺带补齐最小面 | 「只靠 pytest」否决——入口 shell 函数是契约面（证据落点六处消费），桩模式离线可测且与既有 (1)-(7) 组同构 |
| D6 | 本 change 与异步 change 同迭代三件套承载：异步迭代迁移目录时以 R-8 / D 增行覆盖本 change，systest 表态理由改写（engine 变化使 pytest 进义务面）；admit 两 change 一并归档 | 同分支双 change 各建迭代目录违反「一次迭代一个目录」；三件套覆盖分支实际改动面是门禁语义 | 「独立 worktree 承载本 change」被用户否决——开销大于 prose 级 change 的收益 |

## Risks / Trade-offs

- **[在途 add-async-test-verbs 的实现轮延后]**：本 change 插入 rebase 与异步实现之间——代价已知且小（prose 级 + 2 正则 + 1 shell 函数 + 测试），换取批量改期前的低位迁移成本（更正：原文的存量判断与实际不符，月粒度存量 2 个已于 2026-11-08 admit 改名迁移）。
- **[双 change 单分支的门禁口径]**：`worktree_merge_check.py` 的 task_completeness 按 `--change` 报数，admit 需对两 change 分别确认任务完整后一并归档；若 admit 流程对多 change 分支有未预期行为，收口时以 and-feature-admit skill 现场裁决。
- **[受理日锚定的既有工件]**：异步迭代的 R/D 项与红名单留痕已写「2026-11-08 实测」日期——目录前缀用受理日 `2026.11.07`（spike 执行日）不与工件内日期冲突（前者是受理时刻，后者是验证时刻），迁移时在测试计划留痕一句说明。
