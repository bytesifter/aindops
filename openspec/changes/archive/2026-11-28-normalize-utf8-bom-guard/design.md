# Design

## Context

- **现有检查器与消费方式**：准出侧以「六检查器逐个 exit 0」为断言 —— `check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_contracts` / `check_docs` / `check_skill_copy_sync`（见 `dev-notes/feature/2026.11.26-align-norm-four-layers/test-reports/closeout-assertions.md`）。准出门禁的编排权威是 `skills/and-feature-qualify/references/verify-standards.md` §三（现 13 行表）。
- **两种失配方式**：
  - 拒读：`ledger.py:1658` 以 `read_text(encoding="utf-8")` 读事件 JSON，BOM 抛 `Unexpected UTF-8 BOM`（2026-11-27 派发现场复现）。
  - 静默失效：`check_skill_contracts.py:162` 用 `read_text(...).split("---", 2)` 取 frontmatter，首字节 BOM 使首行成 `\ufeff---`，切分失败、`header[1]` 空 → 版本锚与契约校验不生效。
- **读入口不救**：`check_norms.py:118-119` 的 `read_text` 用 `encoding="utf-8"`，Python 不因 BOM 报错，`\ufeff` 静默留在首字符 → 必须在字节层判定，不能指望现有读入口。
- **BOM 存量**（2026-11-27 实测 45 件）：归档工件 24、治理证据 10、迭代 test-reports 9、分发面 2（`check_declaration_keys.py`、`test_worktree_value_fields.py`）。`.dsh/skills/` 镜像同病。
- **消费端口径不一致**（不在本 change）：`worktree_classify.py:514` 用 `lstrip("\ufeff")` 容错；`ledger.py` 拒读。

## Goals / Non-Goals

**Goals**

- 分发面与规范面永久无 BOM，且由机械守卫持续保证。
- 守卫有确定的消费点（准出门禁），不留「交付即终态」的空转工具。

**Non-Goals**

- 不改冻结面 43 件（归档工件 24、治理证据与冻结报告 19）。
- 不改 `ledger.py` / `worktree_classify.py` 等消费端的 BOM 宽容策略。
- 不覆盖 `openspec/changes/`（工作台产物）与 `dev-notes/`（证据面）。
- 不改 `check_skill_contracts.py` 的 frontmatter 解析（BOM 由守卫拦在入口，解析不必容错）。

## Decisions

### D1 新增独立检查器，而非塞进既有 checker

新增 `skills/_shared/tests/check_bom_free.py`。

- 理由：守卫面横跨 `norms/`、`skills/`、`cli/`、`docs/`，塞进 `check_norms.py` 会让「规范一致性检查器」名实不符；塞进 `check_docs.py` 只覆盖 docs。独立脚本可单跑、可被 pytest 直接测。
- 备选：三处各加一段（norms / docs / skills）。否决——同一判据三份实现，回归面翻倍。

### D2 白名单受管面 + 字节级判定

- 受管面（白名单）：`norms/`、`skills/`、`cli/`、`deploy/`、`docs/`、`articles/`、`scripts/`；后缀白名单：`.md` / `.py` / `.sh` / `.yaml` / `.yml` / `.json` / `.ps1` / `.mjs` / `.js`。
- 判定：读前 3 字节，等于 `EF BB BF` 即 finding（`error`，`rc=1`）。
- 采用白名单而非黑名单：新增目录不会默认被扫，避免误伤 `dev-notes/` 证据面与 `openspec/` 工作台；代价是新增受管目录须同轮加入白名单 —— 写进脚本 docstring 作为已知约束。
- 备选：全仓扫描 + 排除清单。否决——排除清单会随目录演进腐化，且误报冻结证据。

### D3 接线点 = `verify-standards.md` §三 新增一行（准出侧）

在 13 行门禁表末尾增第 14 行：`python skills/_shared/tests/check_bom_free.py <仓库根>`，红即停；未触及受管面记「不适用」不成立——该门是全局面，恒适用。

- 理由：`verify-standards.md` §三 是准出门禁的编排权威；接在这里即进入 qualify 的 fail-closed 序列，且 admit 侧 T2 跑的是 qualify 证据，天然继承。
- 备选：改各迭代的 `closeout-assertions.md` 六检查器清单。否决——该文件是迭代产物（每轮生成），不是标准；改它不会传导到下一轮。
- 备选：加进 `check_skill_contracts.py`。否决——覆盖面只有 `skills/`，且会把编码判据混进契约判据。

### D4 清洗分发面 2 件并刷新 `.dsh` 镜像

以「读入 → 去掉首个 `\ufeff` → 以 UTF-8 无 BOM 写回」的方式清洗 `check_declaration_keys.py`、`test_worktree_value_fields.py`，随后跑 `local_copy_sync.py` 刷新 `.dsh/skills/` 镜像，再跑 `check_skill_copy_sync.py` 复核。

- 理由：两文件内容不变，只去首字节；镜像由既有同步脚本处理，不手工编辑副本（副本是生成物）。

### D5 消费端 BOM 宽容不在本 change

`ledger.py` 的拒读与 `worktree_classify.py` 的容错属口径不一致问题，涉 7 处 `read_text` 的逐个裁决，另登记。

## Risks / Trade-offs

- [Risk] 守卫首次运行可能因受管面新增文件而红（例如某处历史文件带 BOM 但不在本次实测集内）→ 缓解：实现后先在当前树跑一遍，逐条确认是「新发现」还是「漏扫」，新发现按本 change 的清洗范围处理；若超出 2 件，停下报告而非扩大清洗面。
- [Risk] 镜像副本在同步前仍带 BOM，导致 `check_skill_copy_sync` 先行报红 → 缓解：按 D4 顺序（清源 → 同步 → 复核）。
- [Risk] 用例需构造真实 BOM 文件，而 Windows 侧写入本身易带 BOM → 缓解：用例用 `bytes` 显式写前缀（`b"\xef\xbb\xbf"`），不依赖 shell 写入。
- [Risk] 白名单漏掉未来新增受管目录 → 缓解：脚本 docstring 明记约束；新增目录须同轮加白名单（属评审检查项）。
- [Trade-off] 冻结面仍留 43 件 BOM → 接受：改写撞历史重写红线与「冻结报告不回改」；守卫白名单不含这些面，不会因此长期红。

## Migration Plan

1. 新增 `check_bom_free.py` + 夹具用例（双向可证伪）；
2. 当前树先跑一遍，确认红项只有分发面 2 件；
3. 清洗 2 件 → `local_copy_sync.py` → `check_skill_copy_sync.py`；
4. `verify-standards.md` §三 增第 14 行；
5. 全量复跑六检查器 + 新守卫，全绿；
6. 台账：F-97 由 admit 阶段关闭；消费端 BOM 宽容另行登记。

回滚：删除检查器与门禁行；两文件字节还原（内容未变，回滚面极小）。

## Open Questions

（无）
