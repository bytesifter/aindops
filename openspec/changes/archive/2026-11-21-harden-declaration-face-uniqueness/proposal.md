# Proposal

## Why

声明面分裂**复发**（F-18 复发）：`.opencode/andops.yaml` 于 2026-11-13 12:56 再次出现（旧 `andops.yaml` + 空 `machines/` + skills 镜像），`python .dsh/skills/_shared/declaration_root.py .` 退出 2 阻断准入，经用户授权删除（证据 `dev-notes/governance/20261113-145709/report.md`「声明面分裂处置」；问题台账 F-39，64 [5,2,3,2,3] / P1，已派发，承接 2026.11.20-skill-input-hardening）。后果是每遇复装 / 追加宿主即 fail-closed，准入必须人工删目录。

结构成因不是「缺少一条规则」——`base-definition.md` §六 已规定「命中两个 → 声明面分裂，fail-closed，[禁止] 自动删除」，CLI 也已有 `init` 拒绝双面 / `update` 只更新既有面的守卫（`cli/src/commands.ts:339-398`）。真正的缝在**候选目录清单的多副本**：同一份「`.opencode` / `.dsh` + `andops.yaml`」清单散落在至少 6 处——`skills/_shared/declaration_root.py:15`、`skills/_shared/declaration_root.sh:12`、`norms/AGENTS-*.md` 的 §六 正文、`cli/src/hosts.ts` 的 `HOST_PROFILES`、`cli/src/commands.ts:327-328` 的 `HOST_DIRS_INIT` / `HOST_DIR_TO_TARGET`、`cli/src/opencode.ts:69` 的 `candidates`。任一处漏改（加宿主 / 改宿主目录名 / 引入第三个装配面）就会让「探测面」与「写入面」看到不同的世界：探测说「只有一个」，写入却落到第二处。

## What Changes

- 候选目录清单**收敛为单一权威**：落 `norms/agents-defaults.yaml` 新段（`hosts.dirs` + `hosts.marker`），`declaration_root.py` / `declaration_root.sh` / CLI 的 `hosts.ts` 与两处内联副本 [必须] 从该段取值或由其派生，[禁止] 各脚本内联第二份清单；
- `base-definition.md` §六 正文的候选集改为**指针**（「候选集取 `../agents-defaults.yaml` 的 `hosts` 段」），保留「一命中 / 双命中 / 零命中」三态语义不变（`AGENTS.md` §六.5 默认值分离）；
- 新增**清单一致性断言**（守卫）：全仓「`.opencode` + `.dsh` 成对字面」的清单副本与 defaults 段逐一比对，漂移即红；分发副本与文档样例走白名单 + reason；
- 新增**写点白名单断言**：`andops.yaml` 的**写**调用只允许经唯一写点（CLI 的声明面计划 + 单写函数，`cli/src/opencode.ts:62-81` → `:858`）；新增写点 [必须] 进白名单带 reason，[禁止] 直接 `path.join(hostDir, "andops.yaml")` 写入；
- 分裂处置保持 fail-closed，但 [必须] 给出**可执行处置三要素**（保留哪一份 / 依据 / 删除命令），[禁止] 自动删除（与 §六 明令一致）；`and-env-diagnose` 配置面把退出 2 的原始文案升级为带处置建议的红项；
- **复现路径回填**：定位 2026-11-13 12:56 的写点（哪个入口 / 哪个 CLI 版本写出了第二份），结论落 design；若现行代码仍可复现则补回归用例，若属老版本残留则记「结构性防漂移」已覆盖。

不改：声明面三态语义（一命中 / 双命中 / 零命中）；`[禁止] 自动删除` 红线；CLI `init` / `update` 的现有守卫语义；宿主 profile 表结构（`hosts.ts`）。

不新增 spec：本仓不设 specs（根 `AGENTS.md` §六.9），本 change 已声明 `skip_specs: true`。

## Capabilities

### New Capabilities

（无——本 change 已声明 `skip_specs: true`（`.openspec.yaml`）：本仓不承载 specs（根 `AGENTS.md` §六.9），交付面为 defaults 段 / 探测原语 / CLI 读源 / 守卫断言，无 spec 级行为变化，本小节留空。）

### Modified Capabilities

（无——同上；声明面规则未变（§六 语义保留），只把候选集改为指针 + 加机械断言，不建 spec delta。）

## Impact

- `norms/agents-defaults.yaml`：新增 `hosts` 段（`dirs` 列表 + `marker` 文件名），作为候选清单唯一权威（§六.5 默认可迭代值集中于此）；
- `norms/AGENTS-skill.md` / `skills/_shared/references/base-definition.md` §六：候选集字面改指针（语义不动）；
- `skills/_shared/declaration_root.py` / `declaration_root.sh`：清单读 defaults（保留无 defaults 时的内置兜底同值，避免单点硬依赖）；两面判定逻辑不变；
- `cli/src/hosts.ts` / `cli/src/commands.ts`（`:327-328`）/ `cli/src/opencode.ts`（`:69`）：内联清单副本收敛到 defaults 读取或由 `HOST_PROFILES` 派生；
- `cli/src/opencode.ts:62-81` → `:858`：写点收口为唯一函数并进白名单（读点不受限）；
- 守卫：`skills/_shared/tests/` 新增清单一致性 + 写点白名单断言（就近并入 `check_skill_contracts.py` 或新建 `check_declaration_uniqueness.py`）；
- `skills/and-env-diagnose/SKILL.md`：配置面红项补处置三要素；
- 副本：`skills/_shared/local_copy_sync.py` 同步；`SKILL.md` 行为正文变更提升 `version`；
- 上游：`dev-notes/issues.md` F-39 行（状态推进归 master 侧台账单写者，不在本 change 任务内）；上游缺层——无独立技术方案文档，上游 = 台账行（F-39）+ `base-definition.md` §六（声明面根规则唯一权威）+ F-18 原始治理记录（`dev-notes/governance/20261113-145709/report.md`）；
- 边界：F-103（localenv 声明键名统一）/ F-104（退役名单扫描面）对象不同，不并入。
