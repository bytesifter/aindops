# Design

## Context

判据现状：`norms/core/AGENTS-docs.md:149` 只规定到 `dev-notes/host/<hostname>/`（「主机治理运行证据，按主机一目录」），**这一层以下的形态无任何约束**；`:142`「每类动作一个目录，每次动作一个子目录，动作实例 [禁止] 平铺顶层」约束的是 `dev-notes/` 顶层与三类非迭代产物的**首层**，对 `host/<hostname>/` 内部是否适用未写明。`norms/agents-defaults.yaml` `layout.dev_notes` 的 `host/` 子树同样只到 `<hostname>/`。

实测（2026-12-09）`dev-notes/host/LAPTOP-54A5IK37/` 内 32 份对象平铺：

```
dev-notes/host/LAPTOP-54A5IK37/
├── 2026MMDD-HHMMSS.md  x23      运行记录（每次治理动作一份）
├── review-20261031.md            治理复盘
├── review-20261101.md
├── review-20261101-file-sweep.md
├── ledger.jsonl                  台账副产物
├── result.json
├── suggestions.json
└── 2 x <时间戳>-<动作>.sql       迁移回滚脚本
dev-notes/host/windows-frontdoor/
└── frontdoor-nginx.md            操作手册（上一轮由 docs/ 迁出）
```

本机 hostname 实测 = `LAPTOP-54A5IK37`（`$env:COMPUTERNAME`），即已有主机目录就是本机的；`windows-frontdoor/` 是主题标签目录。

## Goals / Non-Goals

**Goals：**

- 给 `host/<hostname>/` 补**内部结构判据**，使「该放什么、以什么形态放」可判定。
- 让主机专属文档与主机运行证据**同锚于主机名**，消除 `windows-frontdoor/` 这类主题标签顶层目录。
- 存量归位，且引用断裂有据可查。

**Non-Goals：**

- 不改运行记录、台账副产物、回滚脚本的**内容**（只迁位置）。
- 不为 `dev-notes/` 其他层（`analysis` / `governance` / `feature`）定内部结构（各自自有判据）。

## Decisions

### D1 内部结构采用「一类一个落点」，不采用「每动作一目录」

```
dev-notes/host/<hostname>/
├── runs/<YYYYMMDD-HHMMSS>.md                每次治理动作的运行记录
├── rollback/<时间戳>-<动作>.sql              回滚脚本（实测原本已在此子目录）
├── <主题>.md                                 治理复盘 / 主机专属操作手册（如 review-*.md、windows-frontdoor.md）
└── ledger.jsonl / result.json / suggestions.json   台账副产物（固定文件名）
```

- **理由**：「每次动作一目录」对只含一个 `.md` 的运行记录属过度结构化（会生成 23 个只含单文件的目录），而「一类一个落点」既消解四类混放，又保留 `:142` 的「[禁止] 实例平铺」意图（运行实例全部收进 `runs/`）。
- **替代 A**：纯命名约定分层（平铺 + 靠前缀识别）。否决：目录会持续增长到不可浏览，且「哪份是主题文档哪份是运行记录」靠文件名推断，判据不稳定。
- **替代 B**：每动作一子目录。否决：过度结构化 + 迁移成本翻倍（23 个目录），且主题文档无天然归属。
- **替代 C**：保留 `windows-frontdoor/` 主题目录、放宽规范承认两类。否决：会打开「主题标签目录」的无界口子，`host/` 的按主机寻址口径失效。

### D2 `windows-frontdoor/` 归位而非改名

`dev-notes/host/windows-frontdoor/frontdoor-nginx.md` → `dev-notes/host/LAPTOP-54A5IK37/windows-frontdoor.md`，目录消除。

- **理由**：F-155 的两个候选（改名为主机名 / 放宽口径）都不如「按 D1 结构归位」：改名会把手册埋进四类流水（本 design Context 已证），放宽则破坏寻址口径。归位后既在主机名下、又是可辨识的主题文档。
- **断链处理**：迁移用 `git mv` 保留历史；旧路径引用（若有）在报告留映射表。

### D3 存量迁移范围与顺序

1. 23 份时间戳 `.md` → `runs/`；
2. 2 份 `<时间戳>-<动作>.sql` **零迁移**——实测原本已在 `rollback/` 子目录（此前 `-Recurse` 统计误作平铺），规范落点按实况定为 `rollback/`；
3. `review-*.md` 留在 `<hostname>/` 根（主题文档）；
4. `ledger.jsonl` / `result.json` / `suggestions.json` 留在根（固定名）；
5. `windows-frontdoor.md` 迁入根；
6. 删除空的 `windows-frontdoor/`。

顺序按「先迁子目录、再迁文档、最后删空目录」，每步 `git mv` 以保证可追溯。

### D4 规范与取值面同步

- `AGENTS-docs.md` §1.8 的 host 条补内部结构（D1 的树 + 一句判据：「运行记录进 `runs/`、主题文档与台账副产物在 `<hostname>/` 根」）。
- `agents-defaults.yaml` `layout.dev_notes` 的 `host/` 子树同步同树。
- `dev-notes/README.md` 若列出 host 内部形态则同改。

## Risks / Trade-offs

- **证据面位置变更**：`ledger.jsonl` / `result.json` / `suggestions.json` 若被其他脚本按硬编码路径消费，迁移会断。缓解：迁移前 grep 全仓对这些文件名的引用；本 design 不让它们移动（留根），只有时间戳记录与 sql 进 `runs/`，风险面收窄到「按目录列举」类消费者。
- **旧引用断裂**：任何文档曾写 `dev-notes/host/windows-frontdoor/...` 会失效。缓解：实施项含全仓 grep + 映射表入报告；`AGENTS-docs.md` §1.4 类的冻结文档不回改，只在报告记因。
- **判据与 `:142` 的张力**：D1 允许 `runs/` 内平铺。缓解：§1.8 明写「`runs/` 内以文件名时间戳区分实例，属本层豁免」，把例外写成判据而非沉默。
