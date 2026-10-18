# Design

## Context

- 机器域就绪判定的**视点**一律是目标机**回环**（`check.sh`：registry `127.0.0.1:5000/v2/`、监控端口 `127.0.0.1:9090|9100|3000`）。机器域没有「浏览器视点」的判定能力。
- 现状 `configure-runtime.sh`：registry 容器只设 `REGISTRY_STORAGE_DELETE_ENABLED`（**无 CORS 头**）；UI 容器设 `REGISTRY_URL="http://${REGISTRY}"`（**直连模式**）+ `SINGLE_REGISTRY=true`。UI 的 nginx **不代理 `/v2/`**（实测 `GET :5001/v2/_catalog` → `404`），其 `index.html` 内嵌 `registry-url="http://<NODE_IP>:5000"`，由**浏览器**跨源拉 API。
- 实测 `101`：registry `/v2/` 带 `Origin` 请求返回 `200` 但**无 `Access-Control-Allow-Origin`** → 浏览器丢弃响应 → UI「不能访问」。UI 步骤为**尽力而为**（`|| true` + 「镜像不可得即跳过」），`check` **无 UI 项**，收尾却**无条件播报** UI 地址。
- 机器域能力形态：能力单元（`capabilities.tsv`，带 `pre` + 幂等）+ 只读判定（`check`）+ 行为标准（`references/`）。对照面「监控」四环齐备（`MONITOR` 声明 → `ensure-monitor` 单元 → `check` 服务/端口项）。
- 约束：`and-machine-manage` 为**仅本仓** skill；行为标准唯一权威为 `references/machine-standards.md`；`and-machine-manage` spec 为**指针式**（行为正文不同步 spec，仅采用范围枚举变化才产生 delta）。权威源索引见 `proposal.md`。

## Goals / Non-Goals

**Goals:**

- 把 registry UI 从「未声明表面」转正为与「监控」**同档**的正式面：声明开关 + 能力单元 + 判定项 + 条件播报。
- 以**同源代理**构造，使该面的可用性可在**机器本机视点**判定（消除「必需浏览器视点」这一构造性缺陷）。
- 该面可复现：镜像**入机器镜像清单并 pin**，不再依赖运行期公网 `latest`。
- 补一条**不变量 + 确定性守卫**，使同类「未声明表面」不再复发。

**Non-Goals:**

- 不把跨源模式补成合法（不加 CORS 头）：见 D1。
- 不解决「对端可达性」类（客户端防火墙 / 绑定面）——本设计只根除**正确性类**（跨源契约）。该类的判定缺口在监控面同样存在，属另一主题，不并入本 change。
- 不改 registry 容器功能 / 数据；不触碰 registry 内容与镜像清理（归入口）。
- 不改项目侧 `deploy/`。

## Decisions

### D1 · 构造模式：**同源代理**（`NGINX_PROXY_PASS_URL`），[禁止] 退回直连

UI 自身 nginx 代理 `/v2/` 到 registry，浏览器与 API 归于**同一源**（`<NODE_IP>:5001`）→ 跨源契约不存在。

**替代**：(a) 给 registry 加 CORS 头——保留跨源破例、把判定推回「模拟浏览器」（发 `Origin` 断言 `ACAO`），且在一个**零跨源面**的域里新开跨源面；(b) 浏览器插件 / 文档说明——治标且不可判定。
**理由**：同源使判定**折回本机回环**，落回机器域已有能力；且与既有事实标准一致——**grafana 同为浏览器面却从不假绿，正因其单进程同源**。选择「消除契约」而非「补齐契约」。

### D2 · 容器 → registry 的连接：**复用声明面 `REGISTRY`（宿主 IP）** 作上游地址

`NGINX_PROXY_PASS_URL="http://${REGISTRY}"`（即 `<NODE_IP>:5000`），不新建网络对象。

**替代**：(a) 用户定义 nerdctl 网络 + 容器名（`http://registry:5000`）——语义更纯，但需创建/清理网络、且 nerdctl 用户网络的容器名解析依赖版本行为；(b) 容器 IP 直连——最脆。
**理由**：复用**已声明**值，零新生命周期对象、零 DNS 依赖；且**规避 nerdctl/joxit 的已知坑**——上游按**名字**解析时，registry 容器重建后 nginx 仍持旧 IP（joxit README FAQ 明载）；宿主 IP 不随容器重建漂移。

### D3 · 判定项：以**功能性**判定（同源代理下回环即等价消费方）

`check` 增 `registry-ui` 项：判定服务活性 **且** `curl 127.0.0.1:${REGISTRY_UI_PORT}/v2/_catalog` 能取到目录。

**替代**：(a) 仅判「容器 `Up`」——正是本次盲区（历史 e2e 即以 `Up` 当作就绪）；(b) 模拟浏览器发 `Origin` 断言 `ACAO`——与 D1 冲突。
**理由**：同源后，本机回环判定与消费方判定**等价**；判定项与播报使用**同一端口常量**，杜绝「播报与判定脱节」。

### D4 · 能力单元拆分：新增 `ensure-registry-ui`（`pre=ensure-runtime`）

UI 段从 `configure-runtime.sh` 移入新的 `configure-registry-ui.sh`，登记为独立能力单元。
**替代**：保留为 `configure-runtime` 的匿名子步（正是「未声明」的成因）。
**理由**：与「监控」同档，使该面可**整体 no-op**（声明 off）、失败可**独立判定**、顺序由 `pre` 表达（偏序，不固化为全序）。

### D5 · 声明开关：机器 env 增 `REGISTRY_UI=off|on`（缺省 `on`）

在 `.opencode/machines/<id>.env` 声明，语义对齐 `MONITOR`。
**理由**：声明面是**护栏锚**（`machine-standards.md` §三）；把「尽力而为」的隐式语义改为**显式声明**——要么按声明供给并判定，要么显式关闭。

### D6 · 失败语义：镜像**入机器镜像清单并 pin**；不可得即 **FAIL**（[禁止] 静默跳过）

UI 镜像（`joxit/docker-registry-ui`）纳入 `lib/baseline.env` 的镜像清单，由 `prepare-*` 随制品预取；版本 **pin**（不用 `:latest`）。
**替代**：维持「镜像不可得即跳过（不影响 registry）」——与本 change 的目标直接冲突（静默 → 假绿 → 未声明表面）。
**理由**：与其余声明镜像（calico 等）**同档**：声明面的镜像属机器镜像源，缺失即真失败并**停止收敛**（`单步失败即停`），不再有「看似绿实则无面」。能力不可得的出口是**声明 `REGISTRY_UI=off`**，而非运行期静默降级。
**代价**：供给在 UI 镜像不可得时**会失败**（原为静默通过）。见 Risks 的回落选项。

### D7 · 纪律与 spec 的边界：不变量入 `references/`，spec 仅扩采用范围枚举

- 不变量入 `references/machine-standards.md`（**skill 策略标准**，落点见 `norms/AGENTS-skill.md` §六）：机器域 **[禁止] 未声明表面**——任何对外可达端点 [必须] 四闭合；人面向表面 [推荐] 同源构造。
- spec delta **仅** MODIFIED 采用声明（供给范围枚举纳入人面向浏览器表面），**不复述行为正文**。
**替代**：新增「对外端点四闭合」行为 requirement——与本 spec 自身场景「行为标准变更不同步 spec」及指针式定位冲突。
**理由**：行为规则单一权威在 `references/`；spec 承载「采用了什么能力面」。故本 change **不设 `skip_specs`**。

### D8 · 守卫的诚实边界：**实例级确定性守卫** + 通用规则交 AI 裁决

新增离线 `tests/declared-surface.test.sh`：断言（a）构造为**同源代理**（含 `NGINX_PROXY_PASS_URL`、**不含** `REGISTRY_URL=`）；（b）`check` 含 `registry-ui` 判定项；（c）**播报地址与判定项同源**（同一端口常量）；负向用例（注入跨源构造 / 删判定项）须失败。
**理由**：`AGENTS-skill.md` §四 要求每条 `[必须]/[禁止]` 配确定性校验，且 [禁止] 规则增生。守卫覆盖**已声明面实例**的回归；泛化判据（「还有没有别的未声明面」）不追条款，交 AI 依 `base-definition`（单一归属 / 可追溯）裁决。**这是本设计已知的覆盖边界，不是遗漏。**

## Risks / Trade-offs

- **容器 → 宿主 IP 路径在个别 CNI 配置下可能不通** → 判定项在供给末段**直接暴露**（红，不静默）；兜底切换 D2 替代 (a) 用户定义网络 + 容器名。此风险**有界且可观测**。
- **D6 使供给在 UI 镜像不可得时失败**（原为静默通过，语义收紧）→ `REGISTRY_UI=off` 为显式出口；`am_dl` 保留「经代理失败回落直连」。若镜像源长期不可得，回落选项为「保留 best-effort 但改为**显式 SKIP + 原因**且不播报」（仍满足四闭合，不假绿）——作为验收时的备选，不预先实施。
- **拆分单元后 `provision-dag.test.sh` 期望变化** → 随任务一并更新期望（新增 `ensure-registry-ui` 依赖边），避免假失败。
- **双份副本漂移**（`skills/` 源 vs `.opencode/skills/` 挂载）→ 由 `and update` 同步并以 `diff -rq` 断言 IDENTICAL。
- **【上游/文档口径】** 架构与手册的机器初始化产物枚举需同步，否则文档落后于实现（§6.3 上游同步）。

## Migration Plan

1. **构造**：新增 `configure-registry-ui.sh`（同源代理 + 幂等重建），从 `configure-runtime.sh` 移出 UI 段；`capabilities.tsv` 增 `ensure-registry-ui|ensure-runtime|configure-registry-ui`。
2. **声明面**：`101.env` 增 `REGISTRY_UI=on`；`lib/baseline.env` 镜像清单纳入并 pin UI 镜像；`prepare-runtime` 预取。
3. **判定**：`check.sh` 增 `registry-ui` 功能性判定项，与播报同源；`SKILL.md` 脚本表 / 义务同步。
4. **纪律**：`machine-standards.md` 补不变量（禁未声明表面 / 人面向面同源构造）。
5. **守卫**：新增 `tests/declared-surface.test.sh`（含负向用例）；更新 `provision-dag.test.sh`。
6. **上游 / 文档**：`norms/AGENTS-deploy.md` §二 供给枚举；`docs/architecture/README.md`；`docs/ops-skills-manual.md`。
7. **`101` 验收**：重跑供给（幂等：二次执行为 no-op）→ `check` 的 `registry-ui` 为绿 → 同源取目录成功；再以 `REGISTRY_UI=off` 验证 `no-op + 不播报`。
8. **回滚**：`git revert`（无状态迁移——registry 数据在 bind mount `/srv/registry`，不动；UI 容器可删可重建）。

## Open Questions

- UI 镜像 **pin 到哪个具体 tag** 随验收时可得版本确定（不影响构造 / 判定 / 任务分解）。

**最后更新**：2026-10-16 ｜ **版本**：1.0
