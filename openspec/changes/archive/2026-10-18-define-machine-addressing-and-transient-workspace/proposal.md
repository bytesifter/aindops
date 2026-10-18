# Proposal

## Why

部署规范已定义「被部署分支」的三对象（目标机工作树 + `ns` + 镜像 tag）与其落点（`norms/AGENTS-deploy.md` §四 / §五），但对**目标机工作面的另外三件事**没有条款：**一次性的工作产物落在哪**、**环境名（`ns`）怎么归一**、**环境怎么被访问到（外部入口 host）**。实测三条破口（2026-10-17，对目标机 `101` 只读盘点）：

- **一次性产物无处可落 → 落进 home 根**。为验证 `mynewapi` 部署入口，目标机上出现 `/root/probe-mynewapi`（浅克隆、靠 `reset --hard origin/master` 追主干）与其运行产物 `/root/{build,up,warm,build10,up10,smoke10,smoke10b}.log`、`guard-101.sh`、`verify-101.sh`、`objs1.txt`、`objs2.txt`——共 12 项，全部生成于同一轮工作，全部游离于任何声明落点之外。规范只覆盖 git 对象，没有「临时工作面」这一类。
- **环境名无归一规则 → 分支名带 `/` 即不可用**。`ns` 同时是 k8s namespace 与 DNS 名段，两者都只接受小写字母 / 数字 / `-`；而本仓 55 个分支中 51 个含 `/`（清一色 `feature/` 前缀）。实测 `mynewapi` 入口直接拼接 `<项目命名空间>-<分支>`，未做归一；`myagent` 有 `DNS-1123` 归一但当前只截断不防撞——归一后最长者已达 60 字符（上限 63），且 33/55 个分支归一后超过 40 字符，截断发生在区分度所在的尾部。
- **访问地址无派生规则、无供给方**。`myagent` 的入口 host 后缀为 `myagent.lo`（实测 NXDOMAIN，浏览器不可达，只能 `curl -H Host:`）；`mynewapi` 用 `192.168.56.101.nip.io`（可解析，但把机器 IP 写进了项目声明面 `deploy/envs/k8s.env`——与已清出的 `HOST` / `REGISTRY` 同类错位）。两项目各写一套，且无人负责「一条泛解析覆盖全部环境」。

由此还产生一个治理盲区：`mynewapi-master` 的 `ns` 与 ingress 在运行，但其来源不在 `~/.andops/worktrees/` 内，**看管按分支工作树推导环境，看不见它**；同时 `~/.andops` 内已合并分支的工作树仍留存（写面同样有残留）。

## What Changes

- **A1 临时工作面的落点与生命周期**：`AGENTS-deploy.md` 新增「目标机工作面」条款——除既有 `repos` / `worktrees` 外，明确**一次性工作产物**（验证用工作副本、运行日志、临时脚本、临时 env 文件）的落点（按项目的固定子树、且为可整体删除的一次性域），并规定**用后即清**；[禁止] 落在 home 根等无归属位置。
- **A2 `ns` 归一（DNS-1123 单一规则）**：`AGENTS-deploy.md` §四 补 `ns` 归一规则——小写、非 `[a-z0-9-]` 转 `-`、折叠连续 `-`、去首尾 `-`；`feature/align-x` → `feature-align-x`（保留 `feature-` 段，因 `deploy-converge` 与 `feature/deploy-converge` 并存，去前缀会撞）；**超长时留前 54 位 + `-` + 8 位哈希**（[禁止] 硬裁尾部），上限 63。
- **A3 外部入口 host 派生**：`AGENTS-deploy.md` 定义 `host = <ns>.<基域名>`——project 只在 `ns` 内出现一次，`*` 恰好顶一段（无需多级通配）；**基域名归机器声明面**（属机器事实，[禁止] 写入项目 `deploy/envs/`），由消费方经入口运行时参数传入；入口 [必须] 支持该参数并派生 host，缺省可回退项目声明值。
- **A4 基域名的泛解析供给**：机器域供给 [必须] 使目标机提供 `*.<基域名>` → 本机地址的解析（一条记录覆盖该机全部项目与分支的环境名）；基域名进机器声明面键集与机器域默认值集中点。
- **A5 读面：host 可读**：入口**就绪读面** `check --json` [必须] 暴露派生出的 host，使消费方（收口 / 看管）与人可读；环境「叫什么、怎么访问」不再依赖推断。
- **A6 看管兜底口径**：看管巡检 [必须] 将**声明落点之外**的项目副本 / 运行产物纳入只读清单（owner 判定为「入口 / 人 / 未归类」并报告），使 A1 的违规落点可见、可收敛。
- **A7 规范与文档**：`AGENTS-deploy.md` 为规则正文唯一权威（本 change 触及处）；机器面键集表述随 `skills/and-machine-manage/references/machine-standards.md`；消费侧行为正文随各 skill 的 `references/`（收口 `/ 看管`）。
- **非目标**：不改「git 归 skill / runtime 归入口」分工；不改就绪三态；不改机器域与项目域的跨域只读约束；不做 TLS / 证书；不引入多级通配（保持一层）；不清理存量对象本身（清理是一次性动作，不在本 change 的持久行为内）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `and-machine-manage`：新增「外部入口基域名的泛解析供给」——供给 [必须] 使目标机对声明基域名提供泛解析（`*.<基域名>` → 本机），使该机全部环境的 host 在无逐条 hosts 记录时可解析；同时该键进机器声明面键集与机器域默认值集中点。

其余改动不产生 spec delta，依据如下：`and-feature-qualify` 与 `and-env-tidy` 的 spec 均为**采用声明 + 指针**，其**行为正文唯一权威在各自 `references/`**（验证标准 / 看管标准），临时工作面落点与清理、游离物巡检属行为正文变更，[禁止] 在 spec 内复述；`AGENTS-deploy.md` / `agents-defaults.yaml` 属规范内容，其变更按规范体系边界（`norms/AGENTS.md` §六.9）不建行为 spec。

## Impact

- **规范文件**：`norms/AGENTS-deploy.md`（§四 `ns` 归一 · 新增「目标机工作面」与「外部入口 address」小节 · 就绪读面补 host）、`norms/agents-defaults.yaml`（机器段补基域名默认值）
- **skill 行为正文与脚本**：`skills/and-machine-manage/**`（泛解析供给 + 机器面键集 + 默认值集中点 + tests）、`skills/and-feature-qualify/references/verify-standards.md`（临时工作面落点与用后即清）、`skills/and-env-tidy/references/governance-standards.md`（游离物入只读清单）
- **自装副本**：`.opencode/skills/**` 须同步（`skills/_shared/tests/check_skill_copy_sync.py` 守护）
- **spec**：`openspec/specs/and-machine-manage` 1 条 requirement 的 delta
- **外仓承接项（不在本仓实现）**：`myagent` 的 host 后缀由项目名后缀改为机器面基域名；`mynewapi` 的 `ns` 补归一、`INGRESS_DOMAIN` 由项目 env 迁至机器面并支持运行时覆盖、`check --json` 补 host 暴露；记入 `dev-notes/requirements/define-machine-addressing-and-transient-workspace/README.md`
- **关联（同域 in-progress，不硬门控）**：`align-machine-domain-value-flow`（机器面键集与转发点——本 change 的基域名键须落于其键集之上）、`align-deploy-config-attribution`（部署声明面归属，同形不同域）、`align-machine-image-reclaim-guard`（floor 路径归属判定，与本 change 的落点条款需核不重叠）
- **校验**：`skills/_shared/tests/check_norms.py`、`check_skill_copy_sync.py`、`check_declaration_keys.py`、`openspec validate define-machine-addressing-and-transient-workspace`
