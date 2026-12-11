---
name: aind-worktree-audit
version: 0.6.0
description: "aind-worktree-audit 在途价值看板（单产品）：以双层看板直接回答「什么还在途、值不值得、下一步」——主表按现场立目（现场会话标题作人话索引 | 在做什么 | change / 进度 | 活跃（14 天政策线）| 建议下一步），一个现场多 change 行内并列；无现场在途（B 分支承载 / C master 登记）单列入附表，避免覆盖丢失；在途 = 未完成 × 活跃，零在途即可空头条；非在途残留（E1-E4 / ns / 镜像）只入证据附录「对账清单」，不进结论页。输入为项目（经 master worktree 入口锚定，元数据经盘点引擎按宿主源链只读取数，失败逐级降级记因），输出为面向人的盘点报告（结论页 5 秒扫读 + 证据附录可复核，地址只入附录，结论页与证据附录同文件落盘）。反触发：环境收敛 / 回收 / 会话闲置回收（走 aind-env-tidy）、受控废弃（走 aind-feature-discard）、feature 侧准出（走 aind-feature-qualify）、master 侧准入收口（走 aind-feature-admit）。"
metadata:
  requires:
    bins: [python3, git, openspec, opencode]
---

# aind-worktree-audit 项目工作现场只读在途盘点

本 skill 对项目**全部工作现场**（全部 worktree，含 master 执行入口；全部关联会话）做一次**只读在途盘点**：以**双层看板**直接回答「什么还在途」（主表行键 = 现场、现场会话标题作人话索引；在途形态三分 A 现场承载 / B 分支承载无现场 / C master 登记未开工——B/C 无现场在途入附表；值得？/ 可以？双轴与建议下一步），非在途残留进对账清单（E1-E4 + L2.5 证据预消化）。本 skill 只盘点，[禁止] 执行任何收敛 / 回收 / 废弃动作。

**执行入口 vs 操作对象**：执行入口 = **master worktree**（与 aind-env-tidy 口径一致）；操作对象 = 同项目全部 worktree 与会话（含其他现场，只读触碰）。
**标准权威源**：`references/audit-standards.md`（在途定义、双层看板与双轴判据、E1-E4 清单判据、合成口径（活跃取源映射 + L2.5 预消化分类）、报告口径（结论页 = 人读面 + 证据附录 = 交接面，结构唯一权威 = `_shared/templates/worktree-audit-report.md`）——skill 内部唯一权威，随 skill 分发）。

## 执行入口

- [必须] 在 **master worktree**（checkout 在 master 的执行入口）执行；[禁止] 在 feature worktree 或游离态执行，入口不符即停。
- 输入为**项目**：以入口目录的 canonical 由盘点引擎按**宿主源链**解析完整 projectID（opencode 经 `project` 表匹配 `project.worktree`；dsh 经会话首帧 `identity.cwd` 反向命中 mangled 目录），[禁止] 路径目录名前缀；源链失败逐级降级，仍失败跳过宿主侧对象并记 `project_id_source` 原因（契约见 `./skills/_shared/references/inventory-contract.md`）。
- 输出为面向人的盘点报告（简体中文正文；路径、命令、JSON 字段名保留英文），对话内呈现 + 依 `references/audit-standards.md` §七 / §八 的现行口径落盘。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `inventory` | 能力 | 环境 | observe→assess | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 残留对账面（只入附录）

本 skill 是环境线 `observe/assess` 的唯一能力。结论页只答「在途 / 值得 / 下一步」；残留对账面 [必须] 落证据附录：

- **残留对象**：worktree / 分支 / 会话 / ns / 镜像 / Job（只读，不删除）只入附录「对账清单」，[禁止] 出现在结论页。
- **候选清单**：交 `aind-env-tidy` / `aind-feature-discard` 消费；逐条带尖端 SHA / ns / tag，`R#` 编号，不要求结论页回指。
- **报告分节**：结论页（头条 / 只读声明 / 动词要点）+ 证据附录（在途证据 / 对账清单 / 待人工确认 / 口径与记因）；本 skill [禁止] 执行处置。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| master worktree 目录 | 可选 | 当前项目入口 | 路径 | skills/_shared/worktree_inventory.py --master-dir | 取声明默认 |
| projectID（可选） | 可选 | 无 | 编号 / 清单 | skills/_shared/worktree_inventory.py --master-dir | 取声明默认 |

- master worktree 目录：执行入口（锚定 projectID 与全部 git 取数）
- projectID（可选）：完整 40 位 id；仅为宿主源链解析失败的回退

无其他入参：盘点范围恒为「全部 worktree（含 master）+ 全部关联会话」，[禁止] 增设「只盘某分支」之类的过滤参数（范围裁剪属人工解读，不属采集面）。


## 安全红线（永久 · 不随分类放宽）

- **只读不自动修**：对**被盘对象**（被审计的现场）[禁止] commit / merge / 删对象 / 切换 worktree / 写目标机 / 修改任何现场状态（替代守护：无动作路径可卡 → 显式禁止 + 报告留痕供人工覆核）；本 skill 自身报告的落盘与提交是产物必达（`references/audit-standards.md` §八），不属现场状态变更。
- **元数据取数走宿主源链只读口径**：会话与 worktree 元数据 [必须] 经 `./skills/_shared/worktree_inventory.py` 按宿主源链只读取数（opencode：`project` / `session_v2` / `worktree` 三表 SELECT；dsh：`session.v4.jsonl.zstd` 首帧 + 投影 JSON + `workspace.json`），失败按互斥源逐级降级并记因；[禁止] 以 sqlite3、直接文件读取或任何方式绕过引擎打开 / 读写宿主库；[禁止] 执行非只读语句（写 / DDL）。
- **git 锁定**：全部 git 命令 [必须] 显式 `git -C <目录>` 锁定，[禁止] 依赖进程当前工作目录。
- **证据留痕**：每条判定 [必须] 附证据指针（文件路径 / 提交号 / 取数字段 / 脚本 JSON 字段）；[禁止] 无证据的判定。

## 义务

- **[义务] 五层流水线**（顺序关乎安全 / 正确，[禁止] 跳层或倒置）：
  1. **L0 采集**（脚本）：`python skills/_shared/worktree_inventory.py --project <id> --master-dir <入口目录> --json`，[禁止] 传过滤参数（扫描型须全量发现能力，收窄只属处置型），元数据由引擎按**宿主源链**取数（opencode：`project` / `session_v2` / `worktree` 三表 SELECT；dsh：首帧 + 投影 + workspace），失败按互斥源逐级降级并记因（`*_source` / `source_reasons` / `db_probe` 原值）；取四类对象、关联与扩展字段（领先提交主题 / ahead-behind / 逐 worktree change 任务完成度 / 在途活跃感知 `last_activity` + `stale_days` / `changes_registry` 含 `branch_tasks` 分支侧进度 / 会话标题与 `time_idle` / E3 双向表差集 `orphan_records` 与 `unregistered_worktrees`）。
  2. **L1 状态排除**（机械）：按 `references/audit-standards.md` §四 E1-E3 判据排除已并入干净 / detached 旧 master / 幽灵记录与孤儿，产出对账清单。
  3. **L2 核销与镜像判定**（脚本）：对携带 change 的现场跑 `worktree_archive_reconcile.py`（master 归档双判据核销）；对 dirty 现场跑 `worktree_mirror_check.py`（滞后镜像四态）；两脚本结论 [禁止] 被 AI 语义覆盖，存疑入待人工确认区。
  4. **L2.5 证据预消化**（只读机械层）：对 L1/L2 产出的 mismatch 清单按 `references/audit-standards.md` §5.3 四分类（冲突标记 / 过期副本 / 死路径残影 / 真未知），仅「真未知」进待人工确认区，残影 / 过期副本类附定谳证据留对账节；分类 [禁止] 触发任何处置动作。
  5. **L3 双层看板与价值判定**（AI 推理）：按 `references/audit-standards.md` §三组装**双层看板**——主表按现场立目（会话标题作人话索引）、无现场在途（B/C）入附表，行内带在途形态三分 + 生命周期分组 + 值得/可以双轴；主要内容按 §5.1 三层分工合成（领先提交主题 + change proposal Why/What 为主；会话标题为**索引信号**，[禁止] 单独充当主要内容）。
- **[义务] 存疑纪律**：任一判据拿不准 [必须] 入报告「待人工确认区」，[禁止] 静默归类、[禁止] 双结论并立（base-definition 价值序：安全 > 可追溯 > 效率 > 便捷，默认保守）。
- **[义务] 报告**：按 `references/audit-standards.md` §七报告口径产出——先机械转录证据附录（在途证据 / 对账清单 / 待人工确认 / 口径与记因），后撰写结论页（头条计数 / 只读声明 / 动词要点）逐条 `#` 编号回指；对账清单 `R#` 只入附录，[禁止] 结论页出现残留计数 / 残留动作词 / 对账表；[禁止] 引入严重度 / 优先级排序（象限与动作词表是处置分类）、[禁止] 词表外动词。
- **[义务] 时效记因**：报告头部 [必须] 记录盘点时刻与 master tip 指纹（`git -C <入口> rev-parse master`）；消费前核对 tip 是否已移动（并发收口会话在飞时结果即刻过期）。
- **[义务] 失败留痕**：采集 / 核销任一环节失败 [必须] 记因进报告（失败也是证据），[禁止] 假装缺数对象不存在。

## 停止纪律

- 入口不符（非 master worktree）→ 停，不执行。
- 宿主源链逐级降级**全败**且 projectID 不可解析 → 会话面缺失可继续（inventory 契约的 skip 语义记因），但若 **git 侧亦不可得**（非 git 仓库 / master 分支不可达）→ 停，交人。
- 盘点中发现「需要写操作才能继续」的结论（如想固化 / 想回收）→ 停止盘点动作，把处置建议写进报告并交接对应 skill，[禁止] 越界执行。
- L2 核销双判据失配（多归档 / 归档未全勾 / tasks.md 缺失）→ 不臆断，入待人工确认区后继续其余现场；若失配面大到无法形成结论 → 停，交人。

## 标准驱动

- 在途与双轴判据 / E 清单 / 合成口径（活跃取源映射 + L2.5 分类）/ 报告口径 / 提交义务 [必须] 运行时引用 `references/audit-standards.md`（skill 内部唯一权威），本文件不复述其正文。
- 运行时未被写死处的裁决依据：`./skills/_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）；安全地板见 `./skills/_shared/references/safety-redlines.md`。
- E3 对账处置语义 [必须] 指针引用 `./skills/aind-env-tidy/references/governance-standards.md`，[禁止] 复述其正文。
- **宿主能力判据**（sessions / worktrees / app-state × opencode / dsh）[必须] 指针引用 `./skills/_shared/references/inventory-contract.md` 的能力登记表；能力缺失记 `N/A（<宿主> 不支持 <能力>）` 并引导人工，读取失败 fail-closed（红）。

## 反触发

- 环境收敛 / 固化 / 回收 / 清理审计 / 会话闲置回收 → `aind-env-tidy`。
- 受控废弃（对未合并现场执行删除）→ `aind-feature-discard`。
- feature 侧开发后准出 / 合入 master → `aind-feature-qualify`。
- master 侧准入收口 / 归档 → `aind-feature-admit`。
- 机器域供给 / 修复 / 观测 → `aind-machine-provision`；openspec change 上游审计 → `aind-project-audit`；规范体系审计 → `aind-project-audit`。

## 与共享模块的协作边界

| 模块 | 用途 | 边界 |
|------|------|------|
| `./skills/_shared/worktree_inventory.py` | L0 采集（四类对象 + 关联 + 扩展字段：领先面 / 在途活跃感知 / 逐站与分支侧 change 进度） | 唯一数据面；[禁止] 绕开它另写采集 |
| `./skills/_shared/worktree_archive_reconcile.py` | L2 master 归档核销（三态） | 机械结论，AI 不覆盖 |
| `./skills/_shared/worktree_mirror_check.py` | L2 滞后镜像判定（四态） | 机械结论，AI 不覆盖 |
| `./skills/_shared/worktree_branch_changes.py` | 经 inventory 间接复用（逐 worktree openspec shim 兼容调用） | 不直接编排 |
| `./skills/_shared/worktree_classify.py` / `worktree_ops_gate.py` | 不依赖 | tidy / gate 的处置与门禁语义不进本 skill |

- 本 skill 与 aind-env-tidy **共享采集引擎但动作语义分离**：tidy 的处置判定（solidify / cleanup / recycle / keep）不进本 skill 的分类体系，反之亦然（口径差异见 `./skills/_shared/references/classify-contract.md`）。

## 执行流程

1. **Step 0 前置检查**：确认执行入口 checkout 在 master；确认依赖可用（python3 / git / openspec，及宿主 CLI：opencode 或 dsh）；记录入口目录与开始时刻，并记下宿主版本（报告头部「口径与指纹」行取用；宿主 CLI 版本不可得记 `N/A`）。
2. **Step 1 L0 采集**：运行 `worktree_inventory.py`（命令见义务节），元数据由引擎按宿主源链取数、失败逐级降级记因；拿到四类对象 + 关联 + 扩展字段（含在途活跃感知、`changes_registry`、会话标题与 `time_idle`、E3 双向表差集）；`*_source` / `source_reasons` / `db_probe` 记因字段原样带入报告。
3. **Step 2 L1 排除**：按 E1-E3 机械判据分流（`references/audit-standards.md` §四）；产出对账清单与剩余待判现场集。
4. **Step 3 L2 核销与镜像**：对携带 change 的现场跑 `worktree_archive_reconcile.py --master-dir <入口> --change <name>...`；对 dirty 现场跑 `worktree_mirror_check.py --dir <wt> --master-dir <入口>`；reconciled / mirror 记 E4 候选，undecidable 入待人工确认区。
5. **Step 4 L2.5 证据预消化**：对 L1/L2 产出的 mismatch 清单按 `references/audit-standards.md` §5.3 四分类；仅「真未知」入待人工确认区，残影 / 过期副本类附定谳证据留对账节。
6. **Step 5 L3 双层看板与判定**：按 §三组装双层看板（主表现场行 + B/C 附表 / 在途形态三分 / 生命周期分组 / 值得/可以双轴）并合成主要内容（会话标题只作行标识）；每行附证据指针。
7. **Step 6 证据附录转录**（机械层）：按 L0-L2.5 脚本 JSON 逐对象转录判据字段投影与复跑命令、落「口径与记因」节，AI [禁止] 改写字段值（组装顺序见 §七）。
8. **Step 7 结论页与落盘**：据附录 `#` 编号撰写结论页（头条计数 / 只读声明 / 动词要点），对账清单留在附录；记录 master tip 指纹；落盘与提交按 §八现行口径执行；交接建议（值得且可以 → qualify / admit；可以不值得 → 人工裁决 or discard；疑似弃坑与 E 类 → tidy / discard）写明对应 skill，[禁止] 代为执行。

## 版本记录

- 2026-11-06：初版（四层流水线 / 存疑纪律 / 报告口径指针；判据正文随 `references/audit-standards.md` 演进）
- 2026-11-06：红线消歧——commit 禁令作用域改为**被盘对象**，自身报告的落盘与提交按 §八承担产物必达义务（对齐 audit-standards §八定稿）
- 2026-11-07：0.2.0——编排层换代对齐 audit-standards 0.3 → 0.4（判据换代）：四层流水线 → 五层（插 L2.5 证据预消化步，判据指针 §5.3，编排层只持指针不写死判据）；L0 扩展字段与报告口径指针同步（在途看板可空头条 / 非在途残留对账 / 待人工确认仅真未知）；A-D 档位语义退出编排（值得/可以双轴 2×2 替代）
- 2026-11-07：0.3.0——报告口径换代对齐 audit-standards 0.5：§七 两面结构（结论页 + 证据附录，`#` 编号回指为唯一桥），原 Step 6 拆两步（Step 6 机械转录证据附录 → Step 7 撰写结论页与落盘）；排版禁令与受控动作词表随 §七 承载（本文件只持指针不复述）；义务·报告指针同步；判据层五层流水线与 §八 提交义务零改动
- 2026-11-07：0.4.0——身份与数据面换代对齐 audit-standards 0.6：安全红线改宿主 SELECT 只读口径（[禁止] sqlite3 / 文件直开 / 非 SELECT），元数据取数明确各级互斥源逐级回退并记因；L0 义务补「引擎一审 + 回退记因」与新增字段（会话标题 / `time_idle` / E3 双向表差集 / `source_reasons` / `db_probe`）；Step 0 记宿主 CLI 版本、Step 1 口径同步、Step 5 改双层看板（主表现场行 + B/C 附表）；执行入口与入参的 projectID 解析改 `project` 表 + `project.worktree`；frontmatter description 提及双层看板与会话标题人话索引；判据正文仍只持 §三 / §5.1 / §5.2 指针，[禁止] 复述 §七 正文
- 2026-11-08：0.4.1——两面措辞正典化为受众三面（`norms/core/AGENTS-writing.md` §11.1）：description 与标准权威源 / 义务·报告句同步；报告结构唯一权威迁 `_shared/templates/worktree-audit-report.md`（编排层指针同步）；触发语义词与反触发句不动
- 2026-12-05：0.6.0——在途价值看板收敛为单产品：结论页三块（头条 / 只读声明 / 动词要点），删除残留清单；E1-E4 / ns / 镜像只入附录对账清单（`R#` 与 `#` 编号分立）；「环境盘点扩面（2.x）」改写为「残留对账面（只入附录）」（change converge-audit-value-board / D-10）
- 2026-11-21：0.5.1——L0 采集补红线「[禁止] 传过滤参数」（扫描型须全量发现，收窄只属处置型；口径见 `./skills/_shared/references/inventory-contract.md`「范围过滤与分片输出」§消费侧分工）

**相关文件**：`references/audit-standards.md`（判定标准唯一权威）、`./skills/_shared/references/inventory-contract.md`（采集契约）、`./skills/_shared/references/base-definition.md`（运行时裁决基础）、`./skills/aind-env-tidy/references/governance-standards.md`（E3 对账判据指针）
