# Proposal

## Why

本地 Windows 开发主机的**磁盘空间与布局**长期无主：现有 skill 生态里，`and-machine-manage` 只管 `.opencode/machines/` 声明的**远程测试机**（SSH），`and-env-tidy` 只管**项目环境**（worktree / 分支 / 会话 / 集群派生），本机文件系统没有任何 owner。

实测（2026-10-31，LAPTOP-54A5IK37）：C 已用 140.2 GB / 可用 99.8 GB，D 已用 359.4 GB / 可用 354.2 GB。C 盘大头是三类完全不同的东西——`WinSxS` 12.92 GB（只能官方清理、不可迁移）、`%TEMP%` 9.11 GB（可再生、可删）、用户与包管理器缓存约 1.5 GB（可再生、可改道到 D）。**问题不是「盘满了」，而是「该在 D 的东西长在 C 上，且没有声明、没有账本、没有人复核」。**

方向上也必须变：未来产研环境收敛为「一个给 agent 运行的东西」，主机维护要成为 **agent 可独跑、可自进化** 的能力，而不是依赖人工 GUI 工具（cleanmgr / 设置面板）。因此本 change 不写「只满足当前这台电脑」的脚本，而写一套**机制闭集 + 按 OS 分域声明**的主机治理能力：换任意 Windows 机器、工具链组合不同，缺项 no-op、无提权降级，跑出同样价值。

## What Changes

本 change 取代规划中的 `add-host-clean-skill`（清理单一动作），把能力从「清理」扩为「治理」。

- **新增 skill `and-host-govern`**：本地执行主机（v1 Windows）的磁盘空间与布局治理能力。形态为**能力 / 循环型**（非 workflow），对齐 `and-machine-manage` 的「机制闭集 + 观测 / 执行 + 不变量地板」；`distribute: false`（仅本仓）。
- **命名**（**BREAKING**，相对 `add-host-clean-skill` 的规划）：能力名 `and-host-clean` → `and-host-govern`。对象段 `host`（本地执行主机）不变，动作段由单动作 `clean` 升为伞动词 `govern`；备选与否决判据见 `design.md` D14。
- **动作轴**：`clean`（删除声明边界内的可再生内容）与 `migrate`（把可搬移对象迁到声明目标卷并建立重定向）。单次运行只执行一个动作；`action` 默认 `clean`，`migrate` 仅在显式指定时执行。
- **机制闭集（OS 无关语义，两族互不重叠）**：
  - `clean`：`age-sweep`（年龄门裸删，仅用户域）· `official-cmd`（厂商 / 工具官方命令）· `admin-gated`（提权判定，无提权降级为只报告）· `special`（OS 专有实现，条目指名）
  - `migrate`：`config-redirect`（改工具配置使其写入新位置，不产生链接）· `move-link`（搬移后建立目录联接）· `official-relocate`（走 OS / 厂商官方迁移入口）
- **catalog 按 OS 分表**：`locations/win.clean.tsv` 与 `locations/win.migrate.tsv`，目标不存在视作 no-op。每条携带 `domain`（用户 / 包管理器 / 系统 / 特殊）、`scope`（`user` 账户级 / `machine` 机器级）、风险档（`safe` / `medium` / `high`）与是否需要提权；`domain` / `scope` / `elevated` 三轴相互正交。
- **清理不变量（沿用）**：删除边界 = 当前 OS catalog ∪ 机器声明（观测自由，删除永不越界）；**系统域禁裸删**（只许 `official-cmd` / `special`）；deny-list 强制地板；删前逐条复验年龄；锁文件跳过记账继续；`high` 默认只建议。
- **迁移不变量（新增）**：迁移走「预检 → 执行 → 对账」三段——预检确认目标卷可用空间 ≥ 源 × 1.1、目标不在源子树内、源无进程占用；执行保留 ACL 并记录重定向类型；对账校验目标字节数一致且原路径可达，失败必须回滚并记账。系统目录（`Windows` / `WinSxS` / `System32` / `Windows\Installer` / 驱动存储）禁止迁移。
- **自进化回路（沿用并扩展）**：每次运行追加 `ledger.jsonl`（带 `action` 字段区分动作）并生成建议箱 `suggestions.json`，覆盖未知大头 / 回涨 / 频繁跳过 / 零收益 / 阈值漂移五类信号；「回涨」同时覆盖「迁移后原路径重新增长」。建议只提议、不自改声明；未知目录永不自动删；执行侧不读建议箱。
- **可靠性加固（真机验证暴露）**：调用入口的测试必须可超时强杀，杜绝孤儿进程；子树统计必须带已访问集合与目录数 / 墙钟上限，超限记「未判定」而非硬算。
- **agent 独跑准则**：无 GUI 依赖（CLI 等价物）、JSON 机读 + md 报告、PowerShell 最小依赖、幂等可重入、自描述、证据链。
- **产物**：`dev-notes/host/<hostname>/` 下 `result.json` + `<ts>.md` + `ledger.jsonl` + `suggestions.json`，报告提交入库（唯一证据）。
- **分支规划（非目标，v1 不实现）**：darwin / linux 仅留平台适配契约；事件 / 定时触发 seam 只写入 design、不实现。

## Capabilities

### New Capabilities

- `and-host-govern`: 本地执行主机的磁盘空间与布局治理——清理与迁移两动作、机制闭集（两族七机制）、按 OS 分表与 `scope` 分域的声明式 catalog、系统域禁裸删与迁移禁区、三段式迁移（预检 / 执行 / 对账回滚）、证据化运行与自进化建议回路。

### Modified Capabilities

（无——现有其他能力的行为不变。）

## Impact

- **新增**：`skills/and-host-govern/`（`SKILL.md` + `references/`（清理标准与迁移标准）+ `locations/win.clean.tsv` + `locations/win.migrate.tsv` + `scripts/` + `tests/`）。
- **重命名**：原规划产物 `skills/and-host-clean/**`、`.opencode/skills/and-host-clean/**`、`.opencode/commands/and-host-clean.md` 随能力改名；产物 schema 由 `and-host-clean/*/1` 改为 `and-host-govern/*/1`（旧名下仅存在一条未跟踪的账本行，不迁移历史数据）。
- **装配面**：`.opencode/skills/and-host-govern/**` 部署副本（`check_skill_copy_sync.py` 守卫）；命令面 `.opencode/commands/and-host-govern.md`。
- **声明面**：`.opencode/andops.yaml` 的 `skills.and-host-govern.*`（可选，缺项走兜底）。
- **产物目录**：`dev-notes/host/<hostname>/`（路径中性，不随改名变化）。
- **文档**：`docs/technical/skill-system/entry-matrix.md` 新增一行；`docs/technical/skill-system/README.md` 与 `docs/architecture/business.md` 计数；`docs/user-guide/ops-skills-manual.md` 补运行者视角；根 `README.md` 提及。
- **规范**：不改 `norms/` 正文（能力行为入 spec delta 与 skill `references/`）。
- **风险**：清理侧全自动删除不可逆 → 门即不变量 + deny-list 地板 + 风险档降级 + 报告证据；迁移侧新增失败面（应用找不到路径、卸载器 / 升级器不认链接、备份工具把链接展开为实体目录）→ 三段式 + 对账回滚 + 系统目录禁区 + 默认不执行 `migrate`。
