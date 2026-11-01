# Design

## Context

动机见 `proposal.md` - Why，行为契约见 `specs/and-host-govern/spec.md`，本文件只写「怎么做」。

**当前状态**：清理侧已有一版实现（`skills/and-host-clean/**`，未提交、23/24 任务完成），覆盖观测 / 清理 / 风险门 / 证据产物 / 建议箱全链路，并在真机跑通过一次 `report-only`。本 change 在这版之上做三件事：**改名 + 扩动作轴 + 补可靠性**，不推倒重来。

设计依赖的现行事实与约束：

- **形态先例**：`and-machine-manage` 是「能力单元 + 观测 / 执行 + 不变量地板，判断交 AI」的非 workflow skill，其机制闭集含 `fs / service / package / runtime / cluster / git` 六类、风险靠 G1–G7 护栏分档而非拆 skill；`and-env-tidy` 是「收敛到目标态 + 报告即契约」。本 skill 取两者之长：机制闭集与护栏分档来自前者，证据化运行与建议回路来自后者。
- **规范约束**：`./norms/AGENTS-skill.md` §二（`and-<对象>-<动作>`、多动作取伞动词、改名四面纪律）、§四（脚本 vs LLM 边界、不变量 / 流程 / 手段三分）；`./norms/AGENTS-openspec.md` §二（tasks 组织）；`./norms/AGENTS-language.md`。
- **运行约束**：agent 独跑（无 GUI、最小依赖、机读输出）；`[禁止] 自动触发`；v1 只实现 Windows，机制层须可移植；`distribute: false`（仅本仓）。
- **本机实测（2026-10-31，仅供校准判据，不定义范围）**：C 已用 140.2 GB / 可用 99.8 GB，D 已用 359.4 GB / 可用 354.2 GB；`WinSxS` 12.92 GB、`%TEMP%` 9.11 GB、用户与包管理器缓存约 1.5 GB。
- **可靠性事故（同日）**：4 个 `powershell` 孤儿进程各私有内存 12–13 GB，合计约 52 GB 提交，把提交内存顶到 86.1 / 86.8 GB，分页文件涨到 50 GB，C 盘 `% Disk Time` 冲到 294%。同一条命令事后复现只需 3 秒、峰值 82 MB——说明病态不在常态路径，而在**异常路径 + 无超时 + 无遍历上限**。这是 D19 的直接来源。

## 上游引用（细化链）

按 `./norms/AGENTS-project.md` §6.3 逐层对齐；缺层显式标注：

- **愿景层**：[`docs/roadmap.md`](../../../docs/roadmap.md) —— **无对应条目（显式标注缺层）**。本 change 只对齐其「能力以规范 + skill + 证据落点三件闭环」闭环红线，不为愿景新增条目（愿景变更另立 change）。
- **架构层**：[`docs/architecture/business.md`](../../../docs/architecture/business.md) §3 能力地图（新增一行并同步计数）、[`docs/architecture/application.md`](../../../docs/architecture/application.md) §5 编排面（本能力无交接契约，**不进**治理环编排图，仅在能力清单侧出现）。
- **技术方案层**：[`docs/technical/skill-system/README.md`](../../../docs/technical/skill-system/README.md) §2 范围（skill 计数）、[`docs/technical/skill-system/entry-matrix.md`](../../../docs/technical/skill-system/entry-matrix.md) §2 矩阵（新增执行入口 × 操作对象行）；`governance-loop.md` **不适用**（不属治理四件套交接链）。
- **行为标准层**（本 change 新建）：`skills/and-host-govern/references/cleanup-standards.md` 与 `migration-standards.md`，随 skill 分发，是本能力行为契约的唯一权威源。

## Goals / Non-Goals

**Goals:**

- **一条 charter、两个动作、一套证据**：清理与迁移共用声明边界、风险门、提权门、账本与建议箱；差异只落在机制族与执行段。
- **任意 Windows 主机价值一致**：catalog 覆盖整个 Windows 开发机生态，换机器不改 skill；缺项 no-op、无提权降级、未安装工具不报错。
- **门即不变量**：边界 × 机制门 × 年龄 / 风险 / 提权门，过门即执行，单次运行内全自动（迁移默认不执行，见 D15）。
- **迁移可回退**：每笔迁移都留下「源 / 目标 / 重定向类型 / 回滚结果」，失败不留在半迁移状态。
- **可自进化**：证据自动沉淀成建议，声明与阈值只由人改写。
- **异常不失控**：任何遍历都有界，任何子进程都有超时。

**Non-Goals（设计层边界，补充 proposal 的非目标）：**

- 不做分区调整 / 磁盘扩容 / 卷管理。
- 不做网络盘、跨机、云盘迁移（回滚与性能语义完全不同）。
- 不在迁移前自动关闭用户进程（只报告占用，交人处理）。
- 不实现事件 / 定时触发（只留触发源 seam）。
- 不实现 darwin / linux 适配器（只定契约）。
- 不做跨机器汇总视图 / 分发到下游项目。
- 不接管系统级运维（系统还原、驱动回滚）。

## Decisions

**D1. 形态：能力 / 循环型（非 workflow）**

无交接契约、产出不是其它 skill 的输入、本质是「机制闭集 + 观测 / 执行 + 地板」的维护回路。后果：SKILL.md 用「机制闭集 + 观测 / 执行 + 判断委托 + 不变量地板」骨架，不设交接契约章；唯一写死的顺序是「观测 → 执行 → 留痕」。备选「workflow 型」被否：会硬编码与安全无关的步骤。

**D2. 机制闭集两族：清理四机制、迁移三机制，互不重叠**

```
clean   : age-sweep | official-cmd | admin-gated | special
migrate : config-redirect | move-link | official-relocate
```

两族**语义不同、不可互换**：清理的失败面是「少删一点」，迁移的失败面是「东西搬走了但程序找不到」。因此不能共用一个执行器，但**共用同一套门**（边界 / 风险档 / 提权 / deny-list）。这与 `and-machine-manage` 用六类机制共用一个 charter 是同构做法。

备选：①「迁移也复用 `official-cmd`」被否——迁移的官方入口是"搬移"而非"清理"，混在同一机制里会让机制门失去可判定性；②「清理与迁移两个 skill」被否——重复建设声明面、账本、建议箱，且与 D1 的循环型形态冲突。

**D3. catalog 按 OS 分表，且按动作分文件**

```
locations/win.clean.tsv    列: domain | target | mechanism | param | risk | scope | elevated | note
locations/win.migrate.tsv  列: domain | source | mechanism | param | destination | verify | rollback | risk | scope | elevated | note
```

分表而非扩列：清理行若共用迁移表会空出 5 列，且 `verify` / `rollback` 对清理无意义。共享的是**域 / scope / 风险 / 提权 / 边界判定**这一层逻辑，提到公共层。

缺项视作 no-op。备选「单文件混 OS」被否：新增 OS 无法隔离；「按本机实测裁剪」被否：过拟合。

**D4. 边界 = 声明边界；观测自由**

删除与搬移只发生在「当前 OS catalog ∪ 机器声明」内；观测可读任意位置。备选「全盘扫描 + AI 临场判断」被否：不可机器复核。

**D5. 门即不变量：清理全自动，不逐条确认**

清理侧白名单 × 年龄 / 机制门即不变量，过门即清。先例：`and-env-tidy` 的会话回收同样过门自动执行。备选「报告 → 人工确认批次 → 清理」被否（用户已选全自动）；「两段式回执」被否：那是环境级破坏的量级，对 temp 文件过重。

**D6. 年龄判据 = 子树最大最后写入时间，且删除前复验**

目录自身 `LastWriteTime` 不随子文件写入更新，直接读目录时间会误删活跃目录；判据取子树内文件的最大 `LastWriteTime`，删除时刻再算一次。备选「读目录 mtime」（本机 opencode 目录即反例）、「`LastAccessTime`」（Windows 上常被禁用）。

**D7. 系统域禁裸删 + 提权降级 + 风险档默认**

系统域只许 `official-cmd` / `special`；执行前判提权，无提权 → 只报告；`high` 默认只建议，需显式开启。备选「统一 age-sweep」被否（系统存储有内部一致性）；「无提权直接报错」被否（破坏"任意机器可跑"）。

**D8. deny-list 强制地板 + 单目标失败容错**

deny-list 命中即跳过（即使误入 catalog）；单目标失败记账后继续，不中止整轮。与 `and-env-tidy`「单对象停、其余继续」先例一致。

**D9. 自进化：建议自动写、声明只人写、未知永不删、执行不读建议箱**

每次运行追加 `ledger.jsonl` 并生成 `suggestions.json`；五类信号各带证据。建议箱不是门参数，执行侧 `[禁止]` 读它。备选「自动改 catalog / 自动调阈值」被否（等于绕过门即不变量）；「自动删未知目录」被否（边界不变量）。

**D10. 证据产物与落点**

`dev-notes/host/<hostname>/` 下 `result.json`、`<ts>.md`、`ledger.jsonl`、`suggestions.json`，均提交入库。备选「对话即焚」被否（违反决定留痕）；「落 `dev-notes/governance/`」被否（那是项目治理记录，混放会污染）。

**D11. 参数解析链与档位**

`action`、`profile`、`age_days`、`deny_list`、`extra_paths` 按「本次输入 > `.opencode/andops.yaml` 的 `skills.and-host-govern.*` > 内置兜底」解析。备选「只认命令行」被否：自进化的「声明生长」无处落笔。

实现约束：Windows PowerShell 5.1 收件箱**无 YAML 解析器**，最小依赖禁止引入第三方模块 → 自实现最小 YAML 子集（仅缩进映射 + `键: 标量` + 简单列表），越界结构降级为「未声明 + 提示」而非报错退出。脚本接受 `-CatalogPath` / `-DataRoot` / `-Now` / `-Action` 等注入参数，使门判定可确定性复现。

**D12. 脚本 / LLM 边界与测试载体**

机械层（扫描、大小、年龄、搬移、账本、报告渲染）交 PowerShell；判断层（未知候选的生态级 / 本机特有归类、建议生成中的语义判断）留 AI。测试与被测同载体：`tests/*.test.ps1`，`powershell -NoProfile -ExecutionPolicy Bypass -File` 执行。

**D13. 平台适配契约**

机制语义 OS 无关；新增 OS = 新增适配器 + 对应 catalog，机制语义一行不改。迁移机制在 Linux 上同样是 `config-redirect`（`~/.config`）/ `move-link`（`ln -s`）/ `official-relocate`（发行版工具），只是动词实现不同。

**D14. 命名：`and-host-govern`**

对象段 `host`（本地执行主机）、动作段 `govern`（伞动词，覆盖 clean / migrate）。依据 `./norms/AGENTS-skill.md` §二「多动作能力取其伞动词」。

备选与否决判据：

- `and-win-govern` 被否：**OS 已经是本 skill 唯一的扩展轴**（`locations/<os>.*.tsv` + 适配器），把已有参数提升为身份；一旦覆盖第二个 OS 就要再付一次改名成本（四面 + 旧名台账 + 合并后终检）。判据：只有当机制闭集出现「Windows 独有且无跨 OS 概念对应」的机制（注册表 / WMI / 服务控制 / 计划任务 / DISM 组件）时，平台才成为真对象，`win` 才诚实——本 change 的七个机制全在「文件系统对象 + 官方入口」概念族内，不满足该判据。
- `and-host-manage` 被否：`machine` / `host` 是近义词，与 `and-machine-manage` 在 L1（只加载 name + description）区分度不足。
- `and-disk-govern` 被否：对双动作最精确，但把未来的治理面锁死在磁盘。
- `and-host-tidy` 被否：`tidy` 在本仓已绑定「环境收敛」（`and-env-tidy`），同一动词两个对象会污染选择。

**D15. 动作轴：单次运行单一动作**

```
调用 -> action（默认 clean）
          |
          +-- clean   : scan -> gate -> delete -> ledger/report
          +-- migrate : precheck -> move -> reconcile -> (rollback) -> ledger/report
```

不提供 `all`：一次运行同时删和搬会让账本归因失真，失败时无法判断是哪一类动作引入的。两条腿要跑两次，`ledger.jsonl` 仍在同一文件（靠 `action` 字段区分），因此跨动作的历史信号（尤其回涨）仍可算。

`migrate` 默认不执行的理由：删除是「可再生内容的丢失」，迁移是「路径语义的改变」，后者错误代价更高且回滚有窗口期，不应跟随默认值。

**D16. 迁移三段式与机制优先级；不设全局默认目标盘**

```
预检   空间 >= 源 x 1.1 | 目标不在源子树内 | 源无进程占用 | 目标盘存在且非网络盘
执行   config-redirect: 改工具配置      move-link: 搬移 + 建目录联接      official-relocate: 厂商入口
对账   目标字节数 == 源 | 原路径可达（链接可解析 / 配置生效）
失败   回滚：删重定向 -> 搬回 -> 复验 -> 记「已回滚」
```

`config-redirect` 优先：不产生链接，升级器 / 卸载器 / 备份工具仍认自己的配置；`move-link` 是「工具不支持改配置」时的兜底，代价是卸载器可能失败、备份可能把链接展开成实体目录。

目标盘**不设全局默认**，必须由条目声明 `destination`：默认盘会让一台机器的布局假设泄漏到另一台。

**D17. `scope` 轴与 `domain`、`elevated` 正交**

三轴分别回答三个不同问题，不能互推：

```
domain   这是什么对象       user / pkg / system / special
scope    影响谁              user（账户级）/ machine（机器级）
elevated 能不能做            yes / no（当前进程是否有管理员权限）
```

现有 catalog 已证明三者不能合并：`pkg` 域里 pip 缓存是账户级、`%PROGRAMDATA%\Microsoft\VisualStudio\Packages` 是机器级且需提权；`special` 域里回收站是账户级、`hiberfil.sys` 是机器级。`elevated` 也不能当 scope 的代理——机器级路径可能因 ACL 对当前用户可写。

新增 `scope` 的直接用途：迁移的**回滚责任**按 scope 判定（机器级回滚可能影响其他账户，报告中必须显式标注）。

**D18. 产物 schema 标识跟随能力名**

`and-host-govern/result/1`、`and-host-govern/ledger/1`、`and-host-govern/suggestions/1`。

探索阶段曾倾向中性标识（如 `andops/host-result/1`）以抵御未来改名，但实际只有 1 条未跟踪的账本行，理论风险为零；而为一个 skill 新造命名空间会引入第二个命名权威。**改名成本在"从未进 master"的窗口内为零，之后才需要中性化**——这个判断随首次提交而失效，届时若再改名，应重新评估。

**D19. 可靠性加固：遍历有界、子进程有超时**

事故链（见 Context）说明两类失控：**遍历无界**（目录环 / 重定向环把队列撑成无限）与**子进程无超时**（父进程异常中止后子进程变孤儿）。

```
扫描侧  Get-HostCleanSubtreeStat 增加:
          已访问集合（按规范化长路径去重，防 junction / 重定向环）
          目录数上限 + 墙钟上限（超限记「未判定」，不硬算、不静默截断）
测试侧  所有调用入口的测试改 System.Diagnostics.Process + 超时强杀
          （Start-Process -PassThru 的 ExitCode 在本机 PS 5.1 回空，弃用）
          断言退出码与产物存在，失败不留后台进程
```

备选「只加超时」被否：超时能杀掉失控进程，但杀不掉等待超时的那段时间里对机器的压力；两侧都要有界。

**D20. 行为标准按动作拆两份**

`references/cleanup-standards.md`（机制 / 年龄门 / 风险档 / 证据产物）与 `references/migration-standards.md`（三机制 / 三段式 / 禁区 / 回滚）。SKILL.md 标准驱动章分别指针。备选「合一份」被否：单文件继续膨胀，且两个动作的读者与复核场景不同。

## Risks / Trade-offs

- **[全自动删错]** → 门即不变量 + deny-list 地板 + `high` 默认只建议 + 报告证据；首轮 `[推荐]` 以 `report-only` 试跑复核。
- **[系统官方命令副作用]**（如 DISM 组件清理削弱回滚能力）→ 标 `high`，默认只建议。
- **[迁移后应用找不到路径]** → 优先 `config-redirect`；`move-link` 后必须对账原路径可达；报告记录重定向类型供人工复核。
- **[卸载器 / 升级器不认链接]** → 该风险归 `move-link` 固有代价，故仅在「工具无配置项」时使用，并在报告中标注该条目走的是链接而非配置。
- **[备份工具把链接展开成实体目录]** → 迁移条目必须声明 `rollback`；回滚后原路径恢复为实体目录，报告记「已回滚」。
- **[半迁移状态]** → 对账失败必须回滚；回滚失败单列为 `failed` 并保留现场，不静默吞掉。
- **[建议噪声]** → 未知候选需重复出现 + 阈值；单次建议数上限；低置信度只进「观察中」。
- **[账本膨胀]** → JSONL 每行数十字节级；按 N 次运行归档摘要。
- **[多机混账]** → 按 `<hostname>` 分目录隔离。
- **[大目录年龄判据成本]** → 观测根与扫描深度受限；子树遍历设上限，超限记「未判定」。
- **[AI 自算 / 绕过声明]** → 声明与建议箱分离；执行侧输入边界可静态断言（不读建议箱）。
- **[误把活跃目录当垃圾]** → 子树最大 mtime + 删前复验；deny-list 覆盖已知活跃目录。
- **[改名后旧名残留]** → 四面（目录 / `name` / 命令 / 副本）由 `check_skill_contracts.py` 机械校验；旧名从未进 master，故不入 `retired-names.yaml`，改为断言「活跃面 0 残留」。

## Migration Plan

1. **改名**（与实现同步）：`skills/and-host-clean/` → `skills/and-host-govern/`；`SKILL.md` 的 `name`；`.opencode/commands/and-host-govern.md`；`.opencode/skills/and-host-govern/**` 由 `local_copy_sync.py` 再生；脚本 `@component` 头、`schema` 串、`skills.and-host-govern.*` 声明路径、测试内硬编码名与临时目录前缀一并替换。
2. **catalog 分表**：`locations/win.tsv` → `win.clean.tsv`（补 `scope` 列）+ 新建 `win.migrate.tsv`。
3. **标准拆分**：`cleanup-standards.md` 保留清理语义并补「扫描有界与防环」；新建 `migration-standards.md`。
4. **首轮验证**：`report-only` 各跑一次 `clean` 与 `migrate`，人工复核画像 / 候选 / 建议后再考虑 `apply`。
5. **回滚**：删除 `skills/and-host-govern/` 与副本目录；无数据迁移、无外部依赖。旧名下若已存在账本行，视为格式升级——不迁移历史行（当前仅 1 行且位于未跟踪目录）。
6. **文档**：`entry-matrix.md` 增行、`skill-system/README.md` 与 `business.md` 计数、`ops-skills-manual.md` 运行者视角、根 `README.md` 提及。

## Open Questions

- 建议置信度的具体数值阈值（重复次数、回涨比例、单次建议上限）可在实现期以首轮真实画像校准，不影响 spec / 方案 / 任务分解。
- 账本归档周期与保留策略可在实现期按实际运行频率确定。
- `win.migrate.tsv` 的首批条目范围（哪些包管理器缓存原生支持配置改道、哪些只能 `move-link`）需在实现期逐工具核实，属 catalog 内容而非机制设计。
