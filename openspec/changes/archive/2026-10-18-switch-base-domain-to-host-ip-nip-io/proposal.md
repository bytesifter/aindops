# Proposal

## Why

外部入口 host 的形状（`host = <ns>.<基域名>`）与归属（基域名属机器事实）已由前一个 change 确立，但机器面取值选了 `m101.lo`，由目标机 dnsmasq 供给。在真实消费场景——**开发/测试环境由人经浏览器打开**——这条路不可达：实测编排机（Windows）与目标机（101）对 `probe.m101.lo` **均 NXDOMAIN**，且目标机 dnsmasq 从未供给（`/etc/dnsmasq.d` 不存在）；同一时刻 `*.192.168.56.101.nip.io` 在两侧均解析到本机地址。另 `.lo` 是老挝 ccTLD，属借他人域名（前一个 change 已记为风险）。

即：**基域名的取值形态决定"谁能解析"**。名字型基域名（`m101.lo`）只可能由本机供给，因而只能被「把该机当 DNS 用」的客户端解析；地址型基域名（`<HOST>.nip.io`）由公共通配服务解析，任何能查公网 DNS 的客户端都可达，恰好对齐开发/测试环境的消费者。

## What Changes

- **A1 机器面取值切换** **BREAKING**：`.opencode/machines/101.env` 的 `BASE_DOMAIN` 由 `m101.lo` 改为 `192.168.56.101.nip.io`（`<HOST>.nip.io` 形态）。规范中的形状（单段通配、`<ns>` 在基域名之前恰好一段）与消费侧（收口 / 看管）透传口径**均不变**；但该机**全部环境的 host 字面随之改变**，下游项目 ingress 需重部署、旧链接一次性失效。
- **A2 新增「自指一致性」不变式 + 守卫**：基域名若编码了机器地址（以点分 IPv4 打头，如 `<HOST>.nip.io`），所编码地址 [必须] 与 `HOST` 一致；失配时供给与就绪判定**均非零**并给可读原因（**不是** advisory）。理由：换值后两个键编码同一事实，只改一个会产出「本机解析到新机、外部解析到旧机」的静默错，而该错法的表现恰恰是 `check` 全绿。
- **A3 规范记明解析来源可在界外**：`AGENTS-deploy.md` §4.1 记明——基域名的解析方可为**公共通配服务**，此时机器侧泛解析供给降级为**离线镜像**（其内容仍是 `(BASE_DOMAIN, HOST)` 的纯函数，不是第二份真相）；保障边界不变：解析结果仍只作 advisory，[禁止] 作为就绪判据。
- **A4 示例与测试补齐**：机器域默认值集中点的示例注释改为形态示例；`addressing.test.sh` 新增两条用例（IP 形态一致 → 放行；失配 → 非零且原因含两个值）。
- **非目标**：不撤 dnsmasq 供给（保留为离线镜像）；不改 host 形状、就绪三态、两输入（机器 / 环境）分工；不改消费侧取值口径（仍由机器面读取并作为入口运行时参数传入）；不做 TLS / 证书；外仓（`myagent` / `mynewapi`）的 ingress 重部署不在本仓实现，只登记承接项。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-machine-manage`: 新增「外部入口基域名的自指一致性」——地址型基域名所编码的机器地址与 `HOST` 失配时，供给与就绪判定 [必须] 非零并给可读原因；一致或非地址形态时该约束不生效。

## Impact

- **机器声明面**：`.opencode/machines/101.env`（`BASE_DOMAIN` 取值）
- **规范**：`norms/AGENTS-deploy.md` §4.1（新增 1 条不变式 + 解析来源说明）、`norms/agents-defaults.yaml` 的 `machine:` 段示例注释
- **skill 行为正文与脚本**：`skills/and-machine-manage/scripts/lib/addressing.lib.sh`（声明守卫）、`skills/and-machine-manage/tests/addressing.test.sh`（用例）、`skills/and-machine-manage/references/machine-standards.md`（§4.10 供给前置条件指针）
- **自装副本**：`.opencode/skills/**` 须同步（`skills/_shared/tests/check_skill_copy_sync.py` 守护）
- **spec**：`openspec/specs/and-machine-manage` 新增 1 条 requirement 的 delta
- **目标机动作**：101 上执行一次供给（`configure-addressing`）——当前 dnsmasq 未安装，`check` 的「外部入口泛解析」项为红；换值后仍是红，直至供给执行
- **外仓承接（不在本仓实现）**：`myagent` / `mynewapi` 的 host 随基域名变化 → ingress 重部署；旧 `*.m101.lo` ingress 规则残留（无人解析，无害但脏）；记入 `dev-notes/requirements/switch-base-domain-to-host-ip-nip-io/README.md`
- **校验**：`skills/_shared/tests/check_norms.py`、`check_skill_copy_sync.py`、`openspec validate switch-base-domain-to-host-ip-nip-io`
