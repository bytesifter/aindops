# Design

## Context

- 规则现状（唯一权威）：`skills/_shared/references/base-definition.md` §六（`:45-52`）——声明面根 = 项目内含 `andops.yaml` 的宿主目录，候选集 `.opencode/` 与 `.dsh/`；一命中 → 该目录；双命中 → **声明面分裂，[必须] fail-closed，[禁止] 自动删除**；零命中 → 未安装；**「首个 target 决定落点；加装第二个宿主 [禁止] 迁移声明面，只追加技能镜像」**（`:52`）。
- 探测原语：`declaration_root.py:15`（`HOST_DIRS = (".opencode", ".dsh")`，`:23-27` 三态）、`declaration_root.sh:12`（`for _adr_d in .opencode .dsh`）、装配面副本 `.dsh/skills/_shared/declaration_root.sh`（分发副本，由 `check_skill_copy_sync.py` 守护）。
- CLI 守卫现状（已存在，非本 change 新增）：`commands.ts:339-398`——`declaredHostFaces()`（`:343` 判 `path.join(targetDir, host, "andops.yaml")`）、`resolveInitTarget()`（双面 → `throw`；换宿主 → fail-closed）、`update` 只更新已存在的面。
- 清单副本（本 change 的靶点，至少 6 处）：`declaration_root.py:15`、`declaration_root.sh:12`（+ `.dsh` 分发副本）、`base-definition.md` §六 正文、`cli/src/hosts.ts`（`HOST_PROFILES` 的 `hostDir`）、`cli/src/commands.ts:327-328`（`HOST_DIRS_INIT` / `HOST_DIR_TO_TARGET`）、`cli/src/opencode.ts:69`（`candidates = [".opencode", ".dsh"]`）。
- 写点：`cli/src/opencode.ts:62-64` `declarationPath(targetDir, target)` = `path.join(targetDir, profile.hostDir, "andops.yaml")` → plan 的 `declaration.targetPath` → `:858` `fs.writeFile(...)`。其余 `"andops.yaml"` 字面出现在 `:74`（读）、`:370`（声明项清单，读面）。
- 事故：F-39 复发实例（2026-11-13 12:56 出现第二份 `.opencode/andops.yaml`），处置记录 `dev-notes/governance/20261113-145709/report.md`；F-18 是更早的同型实例。

## Goals / Non-Goals

**Goals:**

- 候选清单只有一处权威，任何「加宿主 / 改目录名 / 引入第三装配面」只需改一处，且漏改会被**机械拦下**。
- 写点收敛：`andops.yaml` 的写调用可白名单化，新增写点必须显式登记。
- 分裂时人拿到的不是「退出 2」，而是「保留哪一份 + 依据 + 删除命令」。
- 复现路径有结论（老版本残留 or 现码可复现），不留悬空。

**Non-Goals:**

- 不改三态语义、不改 `[禁止] 自动删除` 红线（自动仲裁是另立议题）。
- 不重构 `hosts.ts` 的 profile 表结构（只让它成为 `hostDir` 的派生源或读 defaults）。
- 不重写 CLI 的 init / update 守卫逻辑（已有守卫不动，只把清单来源收敛）。
- 不并入 F-103 / F-104。

## Decisions

### D1 清单单一权威落 `norms/agents-defaults.yaml`

```yaml
hosts:
  dirs: [".opencode", ".dsh"]   # 声明面候选宿主目录（含 andops.yaml 者为声明面根）
  marker: "andops.yaml"          # 声明面标记文件名
```

- 归属理由：这是**可迭代默认值**（加宿主会变），按 `AGENTS.md` §六.5 集中到 defaults；规则语义（三态 / fail-closed / [禁止] 自动删）留在 `base-definition.md` §六，不复制进 defaults。
- 两侧读源：Python（`declaration_root.py`）与 POSIX shell（`declaration_root.sh`）直接读该 YAML（轻量解析：`dirs` 行内列表 + `marker`）；任一侧解析失败 → 回落内置兜底同值（`(".opencode", ".dsh")` + `"andops.yaml"`）并 `stderr` 记因，[禁止] 静默用别的值。
- CLI（TS）：`cli/src/hosts.ts` 的 `HOST_PROFILES` 保持 profile 表，但 `hostDir` 与候选清单 [必须] 由 defaults 读入或由 profile 表派生（二者不得各写一份字面）；`commands.ts:327-328` 与 `opencode.ts:69` 的内联字面删除，改为派生。
- 替代方案（否决）：① 只加守卫断言、不收敛清单——断言能拦住漂移，但每加一个宿主仍要人肉改 4 处，复发概率不降；② 把清单放进 `openspec/config.yaml` context——那是项目放置规则面，不是跨项目默认值，且 Python/shell 不宜读 openspec 配置。

### D2 清单一致性断言（守卫）

- 扫描面：全仓 `*.py` / `*.sh` / `*.ts` / `*.md`（排除 `openspec/changes/`、`dev-notes/`、`node_modules/`、`cli/dist/`，与 `check_skill_contracts.py:88-98` 同源）。
- 判定：文本中出现「`.opencode` 与 `.dsh` 成对候选清单」形态（即同时含两目录名字面且处于同一行 / 同一列表 / 同一 `for` 循环）→ 该处 [必须] 由 defaults 读入或标白名单；白名单 = 分发副本（`<宿主装配面>/skills/**`，由 copy-sync 守护）、`norms/agents-defaults.yaml` 自身、文档样例（带 reason）。
- 红判据：新增 / 改动任一处清单副本未登记白名单 → 红；defaults 段被删或被改成非 `.opencode` / `.dsh` 而消费方未跟进 → 红（用夹具验证）。
- 先例对齐：白名单机制与 `norms/retired-names.yaml` 的 `allow` + reason 同款（I2 断言的形态）。

### D3 写点白名单断言

- 判定面是**写**不是读：`fs.writeFile` / `fs.copyFile` / `writeFileSync` / `echo >` 等写调用，其目标路径表达式含 `andops.yaml`（含经中间变量间接构造，如 `declarationPath()`）。
- 允许的唯一写点：`cli/src/opencode.ts` 的声明面计划写函数（`:858`）——它经 `declarationPath()` 用 `profile.hostDir` 定位，天然受 init / update 守卫保护。
- 新增写点 [必须] 进守卫白名单带 reason；[禁止] 在别处 `path.join(hostDir, "andops.yaml")` 直接写。
- 理由：分裂的**唯一物理成因**是「有人往外写了第二份 bytemark 文件」；读面副本漂移只是让探测看不到它。断言写点比断言清单更接近根因，两条一起收才闭环。

### D4 双面处置：fail-closed 保留，处置升级为可执行

- 现状：`declaration_root.py:39-45` 输出「请删除多余的一份（本工具不自动删）」+ 退出 2 —— 方向正确但缺判据。
- 升级（[必须] 三要素）：保留哪一份（候选：`machines/` 非空 / `.andops-manifest.json` 完整 / 修改时间较新，三条给依据）、为什么、删除命令（`rm -rf <目录>` 形态，明确 [禁止] 自动执行）。
- `and-env-diagnose` 配置面：把退出 2 的原始文案升为带三要素的红项（诊断只读，不删）。
- [禁止] 本 change 内实现自动仲裁 / 自动删除（与 §六 `:50` 明令冲突，且属「有损动作需授权」范畴）。

### D5 复现路径回填（先查后改）

- 任务：`git log -S "andops.yaml" -- cli/` 与 `git log --all -S` 定位 2026-11-13 12:56 前后哪次提交 / 哪个版本写出了 `.opencode/andops.yaml`；核对当时该版本是否已有 `resolveInitTarget` 守卫。
- 三种结论及处置：① 老版本残留（守卫后置）→ 记「结构性防漂移已覆盖」，本 change 的断言面即为回归网；② 现码可复现（如 `--target` 绕过 / 装配面副本被手写）→ 补回归用例并修写点；③ 手写 / 人工操作导致（非入口）→ 记「入口外写点无机械面」，以 D3 白名单 + diagnose 巡检兜住。
- [禁止] 未核实就断言「老版本残留」（`AGENTS.md` §六.6）。

### D6 边界

- F-103（`and-localenv-*` 声明键名统一：`andops.yaml` 的 `skills.*` 键）：对象是声明**内容**的键名，本 change 是声明面**文件位置**的唯一性；不并入。
- F-104（退役名单扫描面扩到 `deploy/` / 声明面根）：对象不同。
- F-39 自身：本 change 即 F-39 的落地载体。

## Risks / Trade-offs

- **多语言读同一 YAML**：shell 侧解析 YAML 有脆弱性。对冲 = 轻量行解析（只认 `dirs:` 行内列表与 `marker:`）+ 解析失败回落兜底同值并记因；[禁止] 引入第三个 YAML 解析库到 shell。
- **断言误报**（文档里成对提到 `.opencode` / `.dsh` 就红）：对冲 = 白名单 + reason 机制，且判定收窄到「同一行 / 同一列表 / 同一 for 循环」形态，散文叙述不触发。
- **写点间接构造漏判**：路径经多层变量传递时静态扫描可能漏。对冲 = 白名单只放行一处已知写点，其余写调用一旦目标表达式含 `andops.yaml` 字样即红；漏判风险以 D5 结论 + diagnose 巡检兜第二层。
- **改 defaults 影响下游**：defaults 是分发文件，下游项目更新后读到新段；因为只是把已存在的字面搬进默认值，行为不变，但 `and check` 类消费方若自写清单仍会漂移——由 D2 断言在本仓兜住，下游留待其自身守卫。

## Open Questions

- CLI 从 defaults 读清单的具体形态（编译期读入 vs 运行时读 `repoRoot/norms/agents-defaults.yaml`）：倾向运行时读（与 `and init` 读 templates 同源），但需确认 `and update` 在目标项目内能否定位到 repoRoot 的 norms（若不能，退路是 `hosts.ts` 作为派生源、由 D2 断言反向校验其与 defaults 一致）。
- 分发副本（`.dsh/skills/_shared/declaration_root.sh`）是否也改为读 defaults：它运行在目标项目的装配面内，目标项目也装 norms（`and init` 分发 norms/），故可读；但若某目标项目缺 norms，需要兜底路径——实现前定。
- `and-env-diagnose` 的处置三要素放「红项文案」还是 `references/` 内部标准：倾向文案（因为它是执行期输出，不是规则正文）。
