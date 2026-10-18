# Design

## Context

现状与约束见 `proposal.md` - Why（三个断裂的实测证据）。设计需同时满足下列既有约束：

- **归属编码已存在**：`skills/and-machine-manage/references/machine-standards.md` 以路径前缀编码归属（`~/.andops/worktrees/*` = 分支域；`~/.andops/repos/*` = 机器域，仅 `decommission` 清），`floor` 判定依赖这套编码。
- **缝已存在**：`norms/AGENTS-deploy.md` §二 分工（git 归 skill / runtime 归入口）、§九 两个输入（机器由消费方选定并读机器面，环境由入口 `--env` 取）；入口以自身工作目录定位源码（§三），因此**入口位置不可强制**，只能靠约定 + 读面。
- **机器面键集与转发点正在补齐**：`align-machine-domain-value-flow`（未合并）已把机器域默认值集中到 `norms/agents-defaults.yaml` 的 `machine:` 段，并把机器域键补进两个转发点（`am_pipe_payload` 与 `provision.sh` 的 `AM_EXPORT`）。本设计的机器面域名键须落在该键集之上。
- **`ns` 双身份**：`ns` 同时是 k8s namespace 与 DNS 名段，字符集与长度约束（`[a-z0-9-]`、≤63）两者一致。

## Goals / Non-Goals

**Goals:**

- 目标机上的对象**有归属**：一次性工作产物有固定、可整体删除的落点，「在哪」可从规范一条读出来。
- 环境名**可推导且唯一**：`ns` 由归一规则从分支纯函数派生，跨机器、跨项目不撞。
- 环境**可访问**：`host = <ns>.<基域名>`，且基域名有唯一归属方与唯一供给方。
- 环境**可读**：「叫什么、怎么访问」由入口读面给出，不靠人推断。

**Non-Goals:**

- 不改变「git 归 skill / runtime 归入口」分工，不改变就绪三态语义。
- 不引入新对象类型：验证用工作副本复用**既有分支工作树**机制，不新造「沙箱 / 夹具」对象。
- 不做 HTTPS / 证书 / 多级通配。
- 不在本 change 内清理存量对象（`probe-mynewapi`、双份缓存、已合并分支的残留工作树）——属一次性动作。

## Decisions

### D1 落点保持「域优先」，只新增一个一次性域

```text
~/.andops/repos/<项目>.git              机器域（退役时清）        既有
~/.andops/worktrees/<项目>/<分支>        分支域（分支生命终点清）  既有
~/.andops/tmp/<项目>/                   一次性域（用后即清）      新增
```

**理由**：域优先的编码已被 `machine-standards.md` 与 `floor` 判定消费，改形状会牵动归属判定（且与 in-progress 的 `align-machine-image-reclaim-guard` 相撞）。人的可发现性问题由两条解决：① 一次性域与项目一一对应（`tmp/<项目>/`，删一个项目 = 删一棵子树）；② A5 读面把「在哪、叫什么」显式给出，不再依赖目录浏览。

**备选（app-first：`~/.andops/<项目>/{repo,worktrees,tmp}`）**：对「人找得到」更好，但要求重写归属编码与 `floor` 路径判定，改动面与风险不成比例。**决议**：本 change 采域优先；app-first 作为独立候选另议。

**关键约束**：`~/.andops/tmp/<项目>/` 必须同时进 `machine-standards.md` 的归属编码（明确为**一次性域**，看管可整体清），否则会被 `floor` 误判为应用域。

### D2 验证用工作副本复用分支工作树，不新造对象

`/root/probe-mynewapi` 这种「追主干的验证副本」本质就是**分支工作树**（`master` 也是分支），既有落点与既有创建 / 移除机制（skill 侧 `git worktree add/remove`）完全覆盖。**决议**：不新增「验证装置」对象类型；要验证就在 `~/.andops/worktrees/<项目>/<分支>` 检出一份，用完由 skill 移除；`repos`（base clone）幂等创建。

**推论**：这同时修掉治理盲区——只要副本在 `worktrees` 下，`ns` 与其来源就重新「同生共死」，看管能看见 `mynewapi-master`。

### D3 `ns` 归一是单一规则（DNS-1123），超长补哈希

```text
ns = <项目>-<分支>
  → 转小写
  → 非 [a-z0-9-] 转 -
  → 折叠连续 - · 去首尾 -
  → 若长度 > 63：取前 54 位 + "-" + 8 位哈希（哈希取自归一前原串）
```

**理由**：① `feature/` 段**必须保留**——本仓 `deploy-converge` 与 `feature/deploy-converge` 并存，去前缀即撞名（实测）；② 归一后最长者已达 60/63（实测 `myagent-feature-add-andops-roadmap-and-architecture-overview`），33/55 个分支超过 40 字符，**硬裁发生在区分度所在的尾部**（`feature/align-*`、`feature/add-*` 系列），故超长必须带哈希。

**备选**：硬裁 63（实现最简，撞名风险实测不可接受）；去 `feature/` 前缀（已证撞名）。

**已知取舍**：`feature/a-b` 与 `feature-a/b` 归一后同名（实测无此组合）；接受，规范记明，真撞时升级为全局哈希后缀。

### D4 `host = <ns>.<基域名>`，单层通配

**理由**：`ns` 已含项目段，project 只出现一次；host 在基域名之前**恰好一段**，一条 `*.<基域名>` 即覆盖该机全部环境（已由两个项目实测验证：`myagent-master.m101.lo`、`mynewapi-master.m101.lo` 同一条记录）。

**备选**：`<分支>.<项目>.<基域名>`（两层）——需要 `*.*` 或后缀匹配型解析，且项目名重复；不采。

### D5 基域名归机器面，经消费方运行时参数进入口

- **归属**：基域名是机器事实（技能需要在多台机上同名可用），进 `.opencode/machines/<machine>.env` 与 `agents-defaults.yaml.machine`；[禁止] 写进项目 `deploy/envs/`。
- **通路**：消费方（收口 / 看管）选定机器后读机器面，以**入口运行时参数**传入（与既有 `--ingress-host` 运行时覆盖同型）；入口据此派生 host。
- **缺值行为**：开启外部入口而基域名缺失 → 入口**不就绪**并给原因（与 `mynewapi` 现有「缺 `INGRESS_DOMAIN` 即不就绪、[禁止] 渲染 catch-all」同型），[禁止] 回落到项目声明值。

**备选**：项目 env 声明（现状，把机器 IP 写进项目面，与已清出的 `HOST` / `REGISTRY` 同类错位）；机器面值让入口自读（跨面读取，违反 §九）。均不采。

### D6 泛解析由机器层供给，只约束结果

机器层供给 [必须] 使 `*.<基域名>` → 本机地址（一条记录 / 一条规则），幂等 + 就绪可校验；**机制**（本地解析服务、DNS 记录、路由器下发）不进规范，只写结果与不变量（见 spec delta）。

### D7 一次性产物的生命周期：先归档，后清理

skill 驱动的验证在目标机产生的日志 / 脚本 / 临时 env 文件落 `~/.andops/tmp/<项目>/`；**用后即清**，但清理前 [必须] 先把需要的证据归档进测试报告（失败排查优先于清理）。[禁止] 落 home 根或任何无归属位置。

### D8 读面暴露 host

入口 `check --json` [必须] 增 host 字段（键名待定，见 Open Questions），使「环境叫什么、怎么访问」可读；消费者与人不再推断。

## Risks / Trade-offs

- [落点条款改变归属编码 → floor 误判] → 新增 `tmp/<项目>/` 必须同步进 `machine-standards.md` 的域编码，并核 `align-machine-image-reclaim-guard` 的 floor 判定用例不重叠。
- [与 `align-machine-domain-value-flow` 并行 → 键集 / 转发点冲突] → 本 change 的机器面域名键落在其键集之上；两者未合并时，交付验收须以「键集并集 + 两个转发点均含新键」为准，不硬门控。
- [归一改变存量环境名] → 归一仅对含 `/` 的名字产生变化；落地前先清点现存 `ns` 清单（当前仅 `myagent-align-ns-derivation-rule`、`mynewapi-master`、`myagent-master` 量级），逐个确认是否需重建或保留别名。
- [`.lo` 是老挝 ccTLD] → 内网自用可行但借他人域名；规范只约束**形状**，域名字面由机器面声明，可随时改为 `.test` / `.internal`，无代码改动。
- [host 无 TLS] → 本 change 只做 HTTP；HTTPS 证书（通配）另议，不影响本设计的形状。
- [「用后即清」与排查冲突] → D7 的先归档后清理为强制顺序。

## Migration Plan

1. 机器面：加基域名键（声明面 + `agents-defaults.yaml.machine`），供给侧加泛解析 + 就绪校验（`and-machine-manage`）。
2. 规范：`AGENTS-deploy.md` 落条款（工作面 / `ns` 归一 / host 派生 / 读面）。
3. 消费侧行为正文：收口（临时物落点与清理）、看管（游离物入只读清单）。
4. 外仓承接：`myagent` 换后缀；`mynewapi` 补归一、迁域名到机器面、`check --json` 补 host。
5. 存量收敛（一次性）：`/root/probe-mynewapi` 迁为分支工作树或删除；`/root` 游离物清理；双份缓存归一。

**回滚**：基域名键可缺省（回退到「不启用外部入口」）；项目侧保留旧后缀直至新后缀验证通过；`~/.andops/tmp/` 为空即无残留。

## Open Questions

- 一次性域目录名：`tmp` / `scratch` —— 不影响行为与任务分解。
- `check --json` 中 host 的键名 —— 不影响行为与任务分解。
