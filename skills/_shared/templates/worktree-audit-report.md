# worktree 价值盘点报告模板（aind-worktree-audit）

本模板是 **worktree 价值盘点报告结构的唯一权威**（`aind-worktree-audit` 的 `references/audit-standards.md` §七 报告口径只定义规则 / 词表 / 排版禁令，结构以本文件为准）。同一文件落盘：**先转录证据附录**（按 L0-L2.5 脚本 JSON 机械转录，[禁止] 改写字段值 / 归并折算）→ **后撰写结论页**（据已产出的 `#` 编号归纳，[禁止] 引入附录不支持的结论）——先结论后证据会诱发证据合理化。

**受众面**（三面定义见 `norms/core/AGENTS-writing.md` §11.1）：**人读面** = 结论页（头条 / 只读声明 / 动词要点 / 残留清单，5 秒扫读层）；**交接面** = 证据附录（逐对象固定列 + 字段投影，供人工覆核与下游 skill 消费）；机器读面 = 无。两面以 `#` 编号为唯一桥：结论页每条判定 [必须] 回指附录同号条目；附录 [禁止] 出现无结论页回指的孤立新判断（机械字段原值除外）。

```markdown
# worktree 价值盘点报告

## 头部记因（5 行封顶）

- 盘点时刻：<YYYY-mm-dd HH:MM:SS>
- master tip：<`git -C <入口> rev-parse master` 短哈希>
- 执行入口：<master worktree 目录>
- 数据面：<会话与 worktree 记录计数一行；附 `worktree_source` ∈ db / api / cli / git，`git` 宿主无注册表时 E3 记 N/A>
- 口径与指纹：<口径版本 + 宿主标识与版本（opencode / dsh；不可得记 N/A）+ 命中数据面（opencode 记表名 project / session_v2 / worktree；dsh 记 session_source=dsh 与投影 / 目录来源）>

## 结论页

- `<N> 个在途，已完成待落地 <a> / 实施中 <b> / 探讨中 <c>｜残留 <x> 条｜待人工确认 <y> 条｜tip <短哈希>`（N = 0 直书「零在途」）
- 只读声明：<本轮对被盘对象零写操作一行>

### 动词要点

- <一行一判定，写调用形式（人下一步要说的那句话），分组呈现，行尾附 # 编号；动作词取 standards §七 词表>

### 残留清单

| # | 对象 | 它是什么 | 处置 | 交谁 |
|---|------|---------|------|------|
| <n> | <现场会话标题 / HEAD 提交主题> | <合成口径一句（§5.1）> | <词表内动词> | <下游 skill / 人工> |

## 证据附录（覆核层，不限长）

| # | 判据 | 对象 | 字段投影 | 复核 |
|---|------|------|---------|------|
| <n> | <E 编号 / 双轴 / L2.5 分类与标准标注> | <地址（目录 / 分支）+ 主会话标题> | <实际引用字段原值> | <可粘贴复跑命令> |

### 待人工确认

| # | 存疑点 | 双方证据 | 建议问法 |
|---|--------|---------|---------|
| <n> | <脚本 reason 原文> | <双方证据> | <人可原样发问决策的一句> |

### 口径与记因

- <API 恢复 / 关联伪影 / 只读边界细节 / `*_source` 原值 / `source_reasons` / `db_probe` 明细 / 历史轮对照指针——解释性记因唯一落点>
```

## 填写规则

- 结构与列语义以本文件为准；判定标准、在途定义、动作词表、排版禁令、象限 / 标注分类以 `aind-worktree-audit/references/audit-standards.md` 为唯一权威，[禁止] 在本模板复述。
- 在途行以现场会话标题为标识（无会话以 HEAD 提交主题兜底并标「信号弱」）；被盘现场的目录、分支名、提交短哈希与可粘贴复核命令只入证据附录（地址下沉细则见 standards §七.2）。
- 头部记因 5 行封顶，其余解释性记因落附录「口径与记因」（细则见 standards §七.2）。
- **取值枚举**（权威在 `../../references/inventory-contract.md`，此处只列报告可见值）：`worktree_source` ∈ `db` / `api` / `cli` / `git`；`idle_source` ∈ `file-mtime` / `table` / `unknown`；`session_source` ∈ `db` / `dsh` / 降级值。宿主能力缺失 → 记 `N/A（<宿主> 不支持 <能力>）` 并引导人工；能力存在但读取失败 → 红（fail-closed）。
- **DSH 记因**：`worktree_source=git` 时 E3 记 `N/A`（[禁止] 空表差集）；`session_reasons` 记 `dsh-projcache` / `dsh-dir-scan` / `cache-miss` / `ambiguous` / `format-unknown` 等原值；头部无 opencode 版本 / 表名记 `N/A`。
- 结论页与附录不一致时 [禁止] 落盘——以附录机械字段为准修正后重校。

## 版本记录

- 2026-11-08：初版（从 `aind-worktree-audit/references/audit-standards.md` §七 抽出分区结构与列语义；原两面措辞改写为受众三面声明——结论页 = 人读面、证据附录 = 交接面，`#` 编号回指桥保留）
- 2026-11-14：DSH 宿主口径同步——头部「口径与指纹」行放宽为宿主标识与版本 + 命中数据面（dsh 记 `session_source=dsh` 与投影 / 目录来源，版本 / 表名不可得记 `N/A`）；「数据面」行补 `worktree_source` 四值与 E3 `N/A` 判据；填写规则补取值枚举（`worktree_source` / `idle_source` / `session_source`）与 DSH 记因值
