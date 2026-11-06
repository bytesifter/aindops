# Design

## Context

`references/machine-standards.md` §4.14 定义 runner 镜像为**测试基础设施平台件**：由供给构建一次推入本地 registry，供各项目测试 Job 作为执行载体；应用 [禁止] 以其为构建基础镜像、[禁止] 进任何项目镜像清单。

现状实现（`prepare-runner-images.sh`）三段式：

1. `in_catalog` 幂等跳过（本地 registry 已有同 tag 即 no-op）；
2. 基座 `nerdctl pull` → `tag` 成本地名 → `push`，使构建期 `FROM` 只认本地源（buildkitd 不读公网镜像源、也不读 `certs.d`）；
3. `nerdctl build`（Dockerfile 内嵌 heredoc，上下文为空目录）→ `push` → 用目录 API 复核 tag 已存在。

新增 Go 栈不需要新机制，只需要在既有三段式里多一个 `build_runner` 调用。

## Goals / Non-Goals

**Goals**

- Go 测试载体在**声明 / 构造 / 判定**三环齐备，且版本与 `toolchain.go` 单点对齐。
- 复用既有幂等、本地源优先、加速镜像源三条纪律，不引入第二套构建路径。

**Non-Goals**

- 不改入口侧的语言选择（`deploy.sh` 的 `job_image_for()`）与 `test_units` schema——见 proposal「刻意不做」。
- 不引入 Java / bun 等其余 `toolchain` 条目的 runner（同形态缺口，按需另立）。
- 不改 §4.14 的「非应用制品」定性。

## Decisions

### D1 基座与 tag 由 `toolchain.go` 派生，不另设版本

`runner_go_base: golang:1.27`、`runner_go_image: andops/runner-go:1.27`，两处版本段都等于 `toolchain.go`。

理由：runner 的工具链版本必须与团队声明的语言版本同源，否则「本机/CI 用 1.27、runner 用 1.26」这类漂移只能靠人记着对齐。测试里加一条**版本一致性断言**（`runner_go_*` 的版本段 == `toolchain.go`），把「记得对齐」变成「不齐即红」。

被否方案：给 runner 单独开版本键（`machine.runner_go_version`）→ 多一个可独立漂移的值来源，与 §六.5「默认值单点」方向相反。基座变体取官方 Debian 默认（`1.27`，无 `-slim` 后缀）：go 官方镜像**不发布 `slim` 变体**（实测 `1.26-slim` / `1.27-slim` 在镜像源均不存在），且 `alpine` 变体是 musl 底座，会改变 cgo / glibc 相关测试的语义，不适合当「与团队声明同源」的执行载体。

### D2 不在镜像内安装 Go

基座自带 Go 工具链，payload 只补测试侧依赖（`bash` / `openssh-client` / `git` / `curl` / `ca-certificates` / `jq`）与 `GOPROXY`（`https://goproxy.cn,direct`，走加速源）。

理由：`apt install golang` 会引入与基座版本不一致的第二份 Go，正是 §4.14 要避免的「同源」破坏。

### D3 判定仍是**一条**判定项

`check` 的「测试runner镜像」保持单条，内部对三个镜像做 tag 级判定，缺任一即 FAIL 并点名缺失项。

理由：三个 runner 是**同一个面**（测试执行载体），拆成三条会让同一面的就绪状态出现多个口径，读者要自己求交；单条 + 点名缺失项既保留可操作性，又只有一处结论。

### D4 供给走窄路径，不碰环境级单元

落地供给用 `--only ensure-runner-images`（依赖 `add-capability-unit-selection`）：其 `pre` 闭包 = `ensure-network` / `ensure-artifacts` / `ensure-buildkit`，**不含** `ensure-k8s`，因此不触发机主闸门、不需要重建集群。

理由：修一个测试载体镜像却要抹掉集群，是 `add-capability-unit-selection` 立项时记录的那种失败模式；本 change 是它的第一个消费方，正好证伪「整集供给是唯一路径」。

## Risks / Trade-offs

- **基座拉取依赖出网**：`golang:1.27` 首次供给要能从公网镜像源拉到（`PROXY_ENABLE=off` 时走直连）。若拉不到，payload 会 `die`（准备段失败不静默，§4.8），供给中止——这是正确方向：宁可红，不要一个「看起来有 go、实际是空壳」的镜像。落地实测：`docker.m.daocloud.io` 对**不存在的 tag** 返回 403（而非 404），排查时须用「同仓库已存在 tag」作对照才能区分「镜像源不可用」与「tag 不存在」。
- **镜像体积**：golang 基座（Debian 变体）约 940MB、单层约 300MB，registry 与 buildkit 缓存占用增加。属机器存活期资产，随机器生命周期存续（§4.14 / §五），不参与应用镜像回收口径；buildkit 缓存侧由 §4.6 的 `maxUsedSpace` 策略自管理（本次落地时缓存一度到 10.12GB > 上限 10GB）。
- **入口未接通**：镜像存在但入口仍按 app 名硬编码选 python/node，Go 项目不会自动用上。已登记为另案，避免本 change 越界到项目部署域。

## Migration

无存量迁移：新增键与新镜像，既有两个 runner 路径一字不改；`check` 在 `runner_go_image` 缺失时 FAIL（fail-closed），故**声明与本 change 必须同批落地**——只改脚本不补 defaults 会让就绪判定转红。
