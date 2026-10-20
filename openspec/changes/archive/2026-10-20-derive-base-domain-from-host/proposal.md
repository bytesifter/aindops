# Proposal

## Why

`BASE_DOMAIN` 被定义为**可独立声明的机器事实**，物理落点是各仓 `.opencode/machines/<machine>.env`（相对路径、随分支版本化）。一台机器被多项目共享时即有 N 份副本；机器域仅在 andops 执行且[禁止]读其他项目仓，入口与消费方又只读本仓副本，**没有任何角色被允许发现两份值不一致**。

该缺陷已实际发生：同一台 101 上，andops 的机器面已是 `192.168.56.101.nip.io`（机器据此供给 `*.<该域>`），mynewapi 的机器面仍是 `m101.lo`（入口据此渲染 `<ns>.m101.lo`）。项目渲染出的 host 不可达，而两侧就绪读面全绿——入口冒烟用 `Host` 头直连机器地址（`deploy.sh:657-659`），刻意绕开解析；解析结果按 §1.1 又属界外。

根因不是"少了一次同步"，而是**把同一个事实的两种编码当成了两个可独立声明的值**。`<HOST>.nip.io` 与 `HOST` 之间是纯函数关系；一旦允许另行声明，就必然出现"声明的值 ≠ 由 HOST 决定的值"。上一轮切换 change（`switch-base-domain-to-host-ip-nip-io`）的承接项写作"mynewapi 重部署 ingress，基域名仍从机器声明面读取"——而那份副本没被改、且 andops 无权改，承接项**自身不可执行**，所以漂移留到了今天。

## What Changes

- **BREAKING** `BASE_DOMAIN` 退役为**派生量**：`BASE_DOMAIN = <HOST>.nip.io`。[禁止] 在机器声明面另行声明；[禁止] 以 `--base-domain` 覆盖为任意值。
- 机器域供给改为**从 `HOST` 派生**基域名，仍写泛解析配置；并在目标机固定路径发布**机器寻址清单**（`{host, base_domain, served}`），作为机器对自身已供给配置的只读观测。
- 供给与就绪判定 [必须] 校验清单存在且与派生值一致；**清单缺位 = fail-closed**（不就绪 + 原因），[禁止] 降级为 advisory。
- 入口与消费方在无运行时参数时**从 `HOST` 派生**基域名（不再读 `BASE_DOMAIN` 键），并与机器清单核对；派生值不一致 → 不就绪 + 原因（含两个值）。
- 删除"命名域"形态（如 `m101.lo`）：`norms/agents-defaults.yaml` 的 `base_domain` 由"空默认值"改为派生模板；`AGENTS-deploy.md` §4.1 与 `machine-standards.md` §4.10 同步。
- 下游承接：`mynewapi` / `myagent` 删除各自机器面的 `BASE_DOMAIN`、重部署 ingress、清理旧 `*.m101.lo` 规则（不在本仓实现，登记为承接项）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-machine-manage`：①「外部入口基域名的泛解析供给」改为**由 `HOST` 派生**，并新增"发布机器寻址清单 + 清单缺位 fail-closed"；②「外部入口基域名的自指一致性」被**派生一致性 + 清单核对**取代（原约束在派生模型下恒真，退役）。

## Impact

- **规范**：`norms/AGENTS-deploy.md`（§4.1 派生与清单核对、§九 无参默认源、§197 适用范围澄清）、`norms/agents-defaults.yaml`（`machine.base_domain` 语义与清单落点默认值）。
- **skill 行为正文与脚本**：`skills/and-machine-manage/references/machine-standards.md`（§4.10）、`scripts/lib/addressing.lib.sh`（派生 / 清单 / 守卫）、`scripts/provision/configure-addressing.sh`（发布清单）、`scripts/checks/check.sh`（就绪读面）、`tests/addressing.test.sh`。
- **机器声明面**：`.opencode/machines/101.env` 删除 `BASE_DOMAIN`；`.opencode/skills/**` 自装副本同步（`check_skill_copy_sync.py` 守护）。
- **spec**：`openspec/specs/and-machine-manage` 两条 requirement 的 delta。
- **外仓承接（不在本仓实现）**：`mynewapi` / `myagent` 的机器面、入口取值、ingress 重部署与旧 host 清理。
- **校验**：`skills/_shared/tests/check_norms.py`、`check_skill_copy_sync.py`、`check_declaration_keys.py`、`openspec validate derive-base-domain-from-host`。
