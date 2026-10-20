# Design

## Context

现状与约束（动机见 `proposal.md`）：

- `BASE_DOMAIN` 是可独立声明的机器事实，声明面为各仓 `.opencode/machines/<machine>.env`（相对路径、随分支版本化）。机器域仅在 andops 执行且[禁止]读其他项目仓（`machine-standards.md` §一/§三）；入口与消费方只读本仓副本（`deploy.sh:138-146`、`verify-standards.md:88`）。
- 已实际漂移：andops 面为 `192.168.56.101.nip.io`，mynewapi 面仍 `m101.lo`；机器只供给 `*.nip.io`，项目渲染 `*.m101.lo`。两侧读面全绿，因为入口冒烟用 `Host` 头直连机器地址（`deploy.sh:657-659`），而解析结果按 §1.1 属界外。
- 规范边界：§二「只约束缝」；§1.1「配置在界内、结果在界外」；§197「[禁止] 做跨面一致性校验」；`machine-standards.md` §三「[禁止] 读其他项目仓」。规范变更走 `skip_specs`，只有 skill 行为进 spec。
- 代码锚点：`scripts/lib/addressing.lib.sh`（声明守卫 / 内容生成 / 就绪判定）、`scripts/provision/configure-addressing.sh`（写 dnsmasq + resolved drop-in）、`scripts/checks/check.sh`（就绪读面）、`skills/and-env-ready/scripts/checks/check.sh:290-292`（裸 `check --json`）。

## Goals / Non-Goals

**Goals:**

- 消除「同一事实多处独立声明」：基域名成为 `HOST` 的纯函数，不再可被独立声明或覆盖。
- 机器发布**寻址清单**（机制中立），入口与消费方以 fail-closed 方式核对。
- 保持 §三 裸 `check --json` 可用：能取得值时仍输出 `host`，不一致时 `overall=fail` + 原因 + 两个值。

**Non-Goals:**

- 不改 host 形状 `<ns>.<基域名>`、`ns` 归属与分支生命周期。
- 不引入跨仓读、跨仓下发或共享存储通道。
- 不改机器域 / 项目域 / 应用 runtime 的写权分工。
- 不保留「命名域」形态（`m101.lo` 一类明确删除）。
- 不把「客户机能否解析」纳入判据（§1.1 边界不变）。

## Decisions

### D1 派生而非跨仓下发

选**由 `HOST` 派生**，不选「清单 + 成员校验（保留命名域）」，也不选「机器域向下游下发」。

- 理由：派生把「可漂移的独立值」直接消除；下发需要一条跨仓通道，且要正面违反 `machine-standards.md` §三「[禁止] 读其他项目仓」；成员校验仍保留一个可被显式声明覆盖的旋钮。
- 代价：失去命名域（企业域名 / `m101.lo`）。该形态已在 `switch-base-domain-to-host-ip-nip-io` 中被判定为不可达并降级为离线镜像，删除属收敛而非功能回退。

### D2 唯一派生点在机器侧，入口只核对身份

派生只实现一次：机器域供给时由 `HOST` 得出 `base_domain = <HOST>.nip.io`，写入解析配置与清单。入口**不重复实现派生模板**，而是读清单并核对 `manifest.host == 本机面 HOST`，采用 `manifest.base_domain` 合成 host。

- 理由：若入口也实现模板，`<HOST>.nip.io` 这个协议常量就出现两处，正是本 change 要消除的形态；入口只需回答「我是不是在我以为的那台机器上、这台机器是否已发布寻址」。
- 备选（拒绝）：入口自行派生并在清单缺失时仍可工作——会让清单变成可选项，fail-closed 失效。

### D3 清单是机器的只读观测，不是第二份声明

清单落点固定（协议常量，默认 `/etc/andops/addressing.json`），内容 `{schema_version, host, base_domain}`，由**同一次供给写入**，[禁止] 人工另填。就绪判定要求「清单 `base_domain` ≡ 同次写入的解析映射」，不一致即供给失败。

- 理由：清单若可独立编辑，就变成第二个真相；绑定到同次写入与内容比对，才能既是观测又不引入漂移。

### D4 清单缺位 fail-closed

未发布清单（旧机器未重新供给）→ 不就绪 + 可操作原因，[禁止] advisory。

- 理由：advisory 会留一个静默口，与本 change 的目的相反。
- 代价：上线存在「全红窗口」。用顺序消除：**先**落机器侧并跑一次供给（清单落盘），**再**启用入口 / 消费方校验（见 Migration Plan）。

### D5 `BASE_DOMAIN` 键退役为硬错误

机器面出现 `BASE_DOMAIN` 时，供给与就绪判定报「该键已退役，基域名由 `HOST` 派生」，[禁止] 静默采用其值。入口侧同样不读取该键。

- 理由：静默忽略会让旧副本看起来「还在生效」，重演漂移；硬错误使残留立即可见。

### D6 边界澄清（规范必须写明，否则会被打回）

- 清单核对**不是** §197 的「跨面一致性校验」：§197 约束两个**声明面**之间；清单是机器对自身配置的观测，不是声明面。
- 清单核对**不触碰** §1.1：比较的是两份**配置内容**（机器已供给的名字 / 项目要用的名字），不是解析结果。
- 因此新增规则不构成对既有边界的例外，只是把「配置内容」一侧的缝补上。

### D7 消费方同源核对，覆盖未升级的下游

`and-env-ready` 在 M0 环境就绪读面之外，增加一步：将入口 `check --json` 的 `host` 基域名后缀与机器清单 `base_domain` 比对；不一致 → M0 FAIL（原因含两个值）。

- 理由：入口侧核对要等下游升级；消费方核对由 andops 掌握，能立即覆盖存量下游（含 mynewapi）。
- 边界：仍为只读；仅在能驱动入口（目标机本地）时执行，否则按既有「位置态」跳过。

## Risks / Trade-offs

- [全红窗口] 未供给的机器上清单缺位 → 所有环境不就绪。→ 严格按 Migration Plan 顺序；先在 101 上跑一次供给并验证清单落盘，再启用校验。
- [下游入口未升级] 仍读 `BASE_DOMAIN`、不读清单。→ D7 的消费方核对兜底；承接项逐仓登记「删键 + 入口改读清单 + 重部署 + 清旧 host」。
- [协议常量复制] `<HOST>.nip.io` 与清单路径可能出现在规范 / skill / 下游入口多处。→ 运行时唯一来源是清单；`addressing.test.sh` 守护「清单 ≡ 派生 ≡ 解析映射」；规范只声明协议常量，不声明每台机器的值。
- [nip.io 依赖公网 DNS] 离线网络无法解析。→ 机器 dnsmasq 仍作离线镜像；解析结果继续只作 advisory，不影响就绪。
- [HOST 漂移] 某仓分支钉了旧 `HOST`。→ 清单 `host` 核对使其失败；且 SSH / registry / kubectl 会更早、更响地失败。
- [回滚成本] 键退役后回滚需同时回退规范、skill、清单与下游入口。→ 回滚按 change 整体回退，不做半程回滚；在 `design` 与 tasks 中记明。

## Migration Plan

1. **机器侧先行**：实现派生 + 清单 + 就绪校验；`addressing.test.sh` 覆盖「缺清单 / 清单与派生不一致 / 清单与映射不一致 / 一致放行」。
2. **本仓止血**：`.opencode/machines/101.env` 删除 `BASE_DOMAIN`；在 101 上执行一次供给，确认 `/etc/andops/addressing.json` 与解析映射一致。
3. **规范与默认值**：`AGENTS-deploy.md` §4.1/§九/§197 澄清、`agents-defaults.yaml` 的 `base_domain` 改为派生说明、`machine-standards.md` §4.10 同步。
4. **消费方**：`and-env-ready` 增加清单比对（D7）。
5. **下游承接（外仓，不在本仓实现）**：`mynewapi` / `myagent` 删 `BASE_DOMAIN`、入口改读清单、重部署 ingress、清旧 `*.m101.lo`。
6. **回滚**：整体回退本 change；若已删键，需恢复旧声明面并重跑旧供给，同时回退下游入口（不支持半程回滚）。
