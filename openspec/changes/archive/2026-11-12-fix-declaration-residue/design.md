# Design：fix-declaration-residue

## Context

- 本仓装配面已迁到 `.dsh/`（`andops.yaml` + `machines/` + 技能副本）。在 `.dsh` 面检出里，`.opencode/` 根本不存在——任何把「当前项目面」写死为 `.opencode` 的测试都会直接悬空。
- 声明面解析已有单一权威：`skills/_shared/declaration_root.sh` 的 `ad_declaration_root <project_dir>` 同时认 `.opencode/andops.yaml` 与 `.dsh/andops.yaml`，两面并存时 fail-closed（退出 2）。`skills/_shared/tests/test_declaration_root.py` 已覆盖双面与分裂。
- 机器域的运行时实现已经接上它：`common.sh` 的 `am_host_dir` 就是 `ad_declaration_root` 的薄封装；`<声明面根>/machines/active` → `<声明面根>/machines/<名>.env` 的读取链是通用契约。
- 残余的是**调用方**：`registry-ui-surface.test.sh` 直接拼 `${ROOT}/.opencode/machines`；`owner-gate.test.sh` 读真实仓 `${REPO}/.opencode/machines/101.env`。另有若干注释 / 失败文案沿用了旧面。
- 三处自包含夹具（`and-env-ready` 的 read-face、machine 的 host-baseline / ingress-probe）在 `mktemp` 仓里**自建** `.opencode/` 面，作为测试输入；它们不读真实仓，保留即保留 opencode 宿主兼容覆盖。
- 本 change `skip_specs: true`；解析实现不改，只修调用点与文案。

## Goals / Non-Goals

**Goals：**

- 依赖**真实仓**的测试在 `.opencode` 与 `.dsh` 两种面下都能跑通，不靠改项目面去迎合测试。
- 过期文案不再把某一种面写成「唯一面」；本仓具体面以声明为准、示例可辨。
- 关闭 F-19 时有一张「缺陷 / 文案 / 合法兼容」判定表作证据，而不是「全仓 grep 归零」。

**Non-Goals：**

- 不清光 `.opencode`：它是受支持宿主（`cli/` 分发、`cli/templates`、`.gitignore` 规则、自包含夹具都依赖它）。
- 不重写 `ad_declaration_root` / `am_host_dir` 的实现。
- 不动 `skills/_shared/tests/test_worktree_merge_check.py:1603` 那种「`.opencode` 声明面」兼容用例。
- 不动 F-13 暂缓行的证据指针（快照语义）。

## Decisions

### D1 两处功能点都复用现成 resolver，不另造解析

`registry-ui-surface.test.sh`：

```bash
. "${ROOT}/skills/_shared/declaration_root.sh"
host="$(ad_declaration_root "${ROOT}")" || { echo "FAIL 声明面不可解析"; fail=1; }
MACHINES_DIR="${AM_RUI_MACHINES:-${ROOT}/${host}/machines}"
```

`owner-gate.test.sh`（已 source `common.sh`）：

```bash
host="$(am_host_dir "${REPO}")"
# 真实仓读面：${REPO}/${host}/machines/101.env
# off 夹具同面：${OFFROOT}/${host}/machines/101.env
```

**否决**「在测试里复制一份 `.opencode` / `.dsh` 探测循环」：解析规则正文的唯一权威在 `declaration_root`（`base-definition.md` §六），测试另抄一份必然漂移；也否决「测试里读 manifest 猜宿主」，manifest 是安装登记面、不是声明面。

### D2 `AM_RUI_MACHINES` 覆盖口保留

`registry-ui-surface` 的负向自调用（`AM_RUI_UI` / `AM_RUI_CHECK` 注入）仍需要能指定 machines 目录，因此解析只发生在「覆盖未设」时；覆盖设了即用覆盖值，不解析。这样夹具能力不变，默认路径不再写死。

### D3 `owner-gate` 的 off 夹具跟真实仓同面

`OFFROOT` 的用途是「构造一个摘除 `OWNER_GATE` 的临时仓库根」。它 [必须] 与真实仓同一宿主面，否则 provision 在 `--repo OFFROOT` 上的解析路径与真实仓不同，测到的不是同一套读取链。实现上把 `host` 变量贯穿两处：读真实面、写夹具面。

### D4 自包含夹具保留，并写入判定表

判定依据：测试输入 ≠ 执行面。`read-face-contract` / `check-host-baseline` / `check-ingress-probe` 建的是 `mktemp` 下的**被测迷你仓库**，用 `.opencode/` 面可以覆盖 opencode 宿主兼容；改成 `.dsh` 只是把覆盖换成另一种，反而丢了双宿主的一半证据。**否决**全仓替换：会同时误伤 `cli/` 的 opencode 分发面与 `.gitignore` 的双面规则，且没有减少任何当前失败。

判定表（design 附录，随 change 存档）：

| 类别 | 位置 | 处理 |
|---|---|---|
| 缺陷 | `registry-ui-surface.test.sh:26`、`owner-gate.test.sh:142-144` | 改按声明面解析 |
| 文案 | `deploy/project.yaml:5`、`.dsh/machines/{101,115}.env:2`、`observe-readonly.test.sh:119` | 面中立化 |
| 合法兼容 | `read-face-contract.test.sh:27`、`check-host-baseline.test.sh:36`、`check-ingress-probe.test.sh:37`、`test_worktree_merge_check.py:1603`、`cli/*`、`.gitignore`、`docs/roadmap.md` F-13 / F-17 / F-18 行 | 不动 |

### D5 验收以「真实仓面 + 目标机」为准

本机 `bash` 落到未安装的 WSL，shell 侧不能本机取证。验收拆两层：

- 静态：`rg 'ROOT}/\.opencode/machines|REPO}/\.opencode/machines' skills/*/tests` 0 命中（只查「以 ROOT / REPO 拼真实面」的形态，不查 `mktemp` 夹具）。
- 动态：目标机 `test --layer systest` 的这组套件转绿（整体 28/28，至少 registry-ui + owner-gate + 三个夹具套件无回归）。

## Risks / Trade-offs

- [下游 `.opencode` 项目跑本 skill 测试] → 解析结果就是 `.opencode`，与修复前等价；修复只让 `.dsh` 项目不再失败。
- [解析失败时的行为] → 与运行时一致：`ad_declaration_root` 退出 1 / 2 时测试显式 FAIL，不静默回落 `.opencode`。
- [文案改「声明面根」后不够具体] → 本仓具体面在 `deploy/project.yaml` 里给出示例（当前 `.dsh/`），既中立又可读。
- [目标机被在飞 change 占用] → systest 排在 `close-async-evidence` 真机轮之后，避免同机并发。
