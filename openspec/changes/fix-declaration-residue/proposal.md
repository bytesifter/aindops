# Proposal：fix-declaration-residue

## Why

宿主编译面已从 `.opencode/` 迁到 `.dsh/`（由 `migrate-self-host-face-to-dsh` 关闭 F-17 / F-18），但**执行面**的测试与文案仍把旧面写死：`registry-ui-surface.test.sh` 在 `.dsh` 仓里解析不到机器声明面，systest 1/28 失败（master 集成报告 T2 的 red 项即此）；`owner-gate.test.sh` 读真实仓 `${REPO}/.opencode/machines/101.env`，在 `.dsh` 仓只能读到空文件。声明面解析实现本身已支持双面（`ad_declaration_root` 同时认 `.opencode/` 与 `.dsh/`），缺的是**调用方没有用它**。

## 三条问题（已核验）

| 编号 | 现象 | 证据（短指针） | 后果 |
|---|---|---|---|
| F-19-a | `registry-ui-surface` 默认机器声明面写死 `.opencode/machines` | `skills/and-machine-manage/tests/registry-ui-surface.test.sh:26` | `.dsh` 仓解析不到 `machines/active` → 守卫失败（systest 1/28） |
| F-19-b | `owner-gate` 读真实仓的旧面机器 env | `skills/and-machine-manage/tests/owner-gate.test.sh:142-144`（`${REPO}/.opencode/machines/101.env`） | 读到空文件，机主闸门 off 桩语义失真 |
| F-19-c | 过期文案仍指旧面 | `deploy/project.yaml:5`；`.dsh/machines/101.env:2`、`.dsh/machines/115.env:2`；`skills/and-machine-manage/tests/observe-readonly.test.sh:119` | 后人按旧面找机器声明，迁面残留继续扩散 |

**另有「看似同类、实非缺陷」的三处自包含夹具**：`read-face-contract.test.sh:27`、`check-host-baseline.test.sh:36`、`check-ingress-probe.test.sh:37` 在 `mktemp` 仓内自建 `.opencode/` 面——它们是**测试输入**并显式覆盖 opencode 宿主兼容，不是本仓执行面的解析点。本 change 保留它们并在 design 记明判定依据，[禁止] 用「清光 `.opencode`」的方式误删兼容覆盖。

## What Changes

- **依赖真实仓的解析点改按声明面**：两处测试经 `ad_declaration_root`（`skills/_shared/declaration_root.sh`）解析当前宿主面，再拼 `machines/`；`AM_RUI_MACHINES` 覆盖口保留（夹具仍可注入）。
- **过期文案面中立化**：项目声明、机器声明面注释、测试失败文案统一改「声明面根 / `machines/`」，本仓具体面以声明为准。
- **判定表入 design**：逐条列出「缺陷 / 文案 / 合法兼容覆盖」三类，关闭 F-19 时以该表作证据，不再靠「全仓 grep 归零」。
- **route map 记账**：`docs/roadmap.md` §7.1 的 F-19 行状态改 `已派发(fix-declaration-residue)`，去向同名。

## Capabilities

本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。行为面不新增契约——解析实现已存在（`ad_declaration_root`），本 change 只把调用方接上，属测试 / 文案修复。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 测试 | `skills/and-machine-manage/tests/registry-ui-surface.test.sh`、`owner-gate.test.sh`、`observe-readonly.test.sh` | 3 文件 |
| 实现面（只读复用） | `skills/_shared/declaration_root.sh`、`skills/and-machine-manage/scripts/lib/common.sh`（不修改） | 0 |
| 文案 | `deploy/project.yaml` 头注、`.dsh/machines/{101,115}.env` 头注 | 3 文件 |
| 台账 | `docs/roadmap.md` §7.1 F-19 行 | 1 行 |
| 不在本 change | `read-face-contract` / `check-host-baseline` / `check-ingress-probe` 的自包含 `.opencode` 夹具（保留）；`cli/` 分发模板（opencode 宿主合法）；F-13 暂缓行证据指针（快照不动） | — |

**上游引用（细化链）**：愿景 = `docs/roadmap.md` §7.1 F-19（本 change 即其「去向」）；架构 = `docs/architecture/business.md`（装配面 / 声明面分工，本修复后与架构一致，无需改架构）；技术方案 = `docs/technical/` 无机器域测试夹具 topic，按 `norms/AGENTS-project.md` §6.3「常规修正允许显式标注该层不存在」处理。

## 风险

- **下游 opencode 兼容**：解析逻辑对两种面都成立；自包含夹具保留 `.opencode` 覆盖，下游 `.dsh` 项目不再被写死面卡住，下游 `.opencode` 项目也不回归。
- **本机无 bash**：此 Windows 主机 `bash` 落到未安装的 WSL，shell 侧红转绿只能由目标机 systest 取；本机只跑 Python 侧守卫。
- **systest 归零依赖目标机**：若目标机被在飞的 `close-async-evidence` 占用，验收排在其后，不与真机轮并行。
