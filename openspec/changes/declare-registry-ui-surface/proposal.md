# Proposal

## Why

机器域供给会在目标机建一个**人面向的浏览器表面**——本地 registry 的 UI（`<NODE_IP>:5001`）。但它**不在任何声明面**：不在 `AGENTS-deploy.md` §二 的机器供给枚举、不在机器 env 声明、不是能力单元、不在 `check` 的判定项里，却在 `configure-runtime` 收尾**无条件播报其地址**。实测 `101`：UI 页面 `200`、容器 `Up`、`check` 全绿，但浏览器打不开目录——UI 用**直连模式**（`REGISTRY_URL`）把 registry API 暴露成**跨源**调用，而 registry 不回 `Access-Control-Allow-Origin`，浏览器按同源策略丢弃响应。

根因**不是少一个响应头**，而是这个面被造成了**机器域无法判定的形状**：它的可用性取决于「浏览器视点」（跨源契约），而机器域的就绪判定一律以目标机**回环视点**执行（`check.sh` 对 registry / 监控端口皆用 `127.0.0.1`），没有也不该有浏览器视点。视点不在能力范围内 → 该面必然**假绿**；且 `provision` 重跑会原样复发。

对照面：**监控**（`MONITOR` 开关 + 能力单元 `ensure-monitor` + `check` 的 3 服务 / 3 端口）四环齐备，故能绿能红。**grafana 也是浏览器面**，却从不假绿——因为它**单进程同源**（UI 与 API 同一个源），回环判定即有效。**同源构造已是机器域的事实标准**，registry-ui 是唯一的破例者。本次把它收编回该标准。

## What Changes

- **构造同源化（缺陷类消除）**：把 UI 从**直连模式**（`REGISTRY_URL=<NODE_IP>:5000`）改为**同源代理**（`NGINX_PROXY_PASS_URL`，UI 自身 nginx 代理 `/v2/`）。浏览器与 registry API 归于同一源，跨源契约消失；[禁止] 退回直连模式（不得以「补 CORS 头」替代——那会固化跨源破例，并把判定推回不可回环的浏览器视点）。
- **转正为正式面（四闭合）**：
  - **声明面**：机器 env 增 `REGISTRY_UI=on/off` 开关（对齐 `MONITOR` 语义；off 时该面整体 no-op）。
  - **能力单元**：从 `configure-runtime` 内拆出独立单元 `ensure-registry-ui`（`pre=ensure-runtime`），带幂等与「已满足即 no-op」语义；[禁止] 继续以匿名子步存在。
  - **判定项**：`check` 增 `registry-ui` 项，判定其**功能性**（同源代理下，本机回环即可判定「UI 能否取到目录」），而非仅「容器 Up」的活性。
  - **播报**：UI 地址**仅在判定通过后播报**；未通过时标「未就绪 / 未验证」，[禁止] 无条件播报。
- **纪律（防复发）**：机器域行为标准补不变量——**机器域 [禁止] 未声明表面**：任何对外可达端点 [必须] 四闭合（声明 + 能力单元 / 构造 + 判定 + 条件播报）；人面向表面 [推荐] **同源构造**，使判定可落在机器本机视点内。配**确定性守卫**（离线）：断言构造为同源、判定项存在、播报与判定同源一致；负向用例须失败。
- **归属与上游同步**：`AGENTS-deploy.md` §二 的机器供给枚举纳入该面；`docs/architecture/README.md`（A 线机器初始化产物）与 `docs/ops-skills-manual.md`（运行者视角）同步。

## Capabilities

### New Capabilities

无 —— 本次不引入新的对外能力，只把一个**已存在但未声明**的面转正并加持判定。故不新建 capability。

### Modified Capabilities

- `and-machine-manage`：**采用声明的供给范围枚举**扩展——纳入人面向浏览器表面（`registry-ui`），与既有「监控」并列；**行为正文不复述**（维持本 spec 指针式，遵循其自身场景「行为标准变更不同步 spec」）。

> 故本 change **不设 `skip_specs`**（采用范围枚举变化 → 产生 spec delta）。

## Impact

- **skill 源**：`skills/and-machine-manage/scripts/provision/configure-runtime.sh`（移出 UI 段）、新增 `scripts/provision/configure-registry-ui.sh`、`scripts/provision/capabilities.tsv`（新增单元）、`scripts/checks/check.sh`（增判定项 + 与播报对齐）、`references/machine-standards.md`（补不变量）、`SKILL.md`（脚本表 + 义务）、`tests/`（新增确定性守卫 + 负向用例，并核对 `provision-dag.test.sh` 期望）。
- **部署副本**：`.opencode/skills/and-machine-manage/**`（由 `and update` 同步，须 IDENTICAL）。
- **机器声明面**：`.opencode/machines/101.env`（增 `REGISTRY_UI`）。
- **规范 / 文档**：`norms/AGENTS-deploy.md` §二；`docs/architecture/README.md`；`docs/ops-skills-manual.md`。
- **目标机验收（`101`）**：`REGISTRY_UI=on` 重跑供给后，浏览器（或等价的同源请求）能取到 registry 目录；`check` 的 `registry-ui` 项为绿；关掉开关时该面 no-op 且**不播报**；重复执行幂等。
- **非目标**：不改项目侧 `deploy/`；不引入应用制品处理（registry 内容 / 镜像清理归入口）；**不解决「对端可达性」类**（客户端防火墙 / 绑定面）——本次只根除**正确性类**（跨源契约）；不改 registry 容器自身的功能与数据；不处理 `101` 上的历史残留（收敛后自然消除）。
