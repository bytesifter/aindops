# change↔代码一致性核对报告 align-language-norm-mechanisms

> 本报告由 `and-feature-qualify`（标准 `references/verify-standards.md` §三 / §六）在 `openspec-verify-change` 只读核对后落盘。
> **本报告 [禁止] 作为 `and-feature-admit` 合并门禁（G3）的输入**——G3 只消费分层证据的 `summary.json`。

## 结论

| 项 | 值 |
|----|----|
| **可复核 CRITICAL 数** | **0** |
| 停止判定 | 不停止（无带 `<file>:<lines>` 证据的 CRITICAL）→ 继续验证闭环 |
| 档位（profile） | `delivery` |
| 核对对象（本步重取） | `align-language-norm-mechanisms`（来源 `branch`，24/24 任务，`verdict=complete`） |
| 核对工具 | `openspec-verify-change`（`openspec status` / `openspec instructions apply` / `openspec validate --all`） |
| 代码基线 | HEAD `21d65ce`，代码指纹 `a078a9605e4d8b5c1588e21c54452f5d6e0eee509a994bbd91fa4bc75c53359d` |

## 记分卡

| 维度 | 状态 |
|------|------|
| Completeness | 24/24 任务完成（`progress.remaining = 0`，`state = all_done`） |
| Correctness | **Not applicable**（`skip_specs: true`，`artifactPaths.specs.status = skipped`：本变更不产生 spec 层行为增量，无 ADDED / MODIFIED / REMOVED / RENAMED 条目可核） |
| Coherence | design 8 项决策（D1–D8）全部落地；**2 WARNING**（字段名措辞 / `check --json` 静默）+ **2 SUGGESTION** |

## CRITICAL（必须归档前修复）

无。

## WARNING（建议修复）

### W1 `design.md` / `tasks.md` 的字段名写作 `fingerprint`，实现与规范用 `code_fingerprint`

- 判定依据：`openspec/changes/align-language-norm-mechanisms/design.md:61` 写 `字段 {name, unit, cmd, rc, fingerprint, ts}`；`openspec/changes/align-language-norm-mechanisms/tasks.md:35` 写「补 `fingerprint`」。而实现产出的是 `code_fingerprint`（`deploy/deploy.sh:341`、`skills/_shared/worktree_merge_check.py:478`），规范正文也是 `code_fingerprint`（`norms/AGENTS-test.md` §4.4）。
- 影响：同一段 design 文本内 D3 前半句就写「寻址与新鲜度复用现有 `code_fingerprint`」，两处并存；照 design 字面实现的项目会写出 `fingerprint` 键，门禁读到 `None` 判 `stale`（视同未执行），是一次假红。
- 建议：把 `design.md:61` 与 `tasks.md:35` 的 `fingerprint` 改为 `code_fingerprint`（纯文档更正，不动代码与证据）。

### W3 `check --env <env> --json` 静默无输出（参数解析顺序导致）

- 判定依据：`deploy/deploy.sh:740` 的参数解析循环把 `--layer|--env|--app|--ns` 判为 `break`（留给动词子解析器），于是 `AM_JSON` 仍为 `0`、`"$@"` 以 `--env` 打头；`deploy/deploy.sh:402` 的判据是 `AM_JSON=1` 或 `$1 == --json` 二者之一，此时两者皆不成立 → 既不打印 `{"overall":...}` 也不报错，退出码仍为 0。
- 实测：目标机 `bash deploy/deploy.sh check --env test --json` → **无任何 stdout**、`RC=0`；`bash deploy/deploy.sh check --json` → `{"overall":"pass"}`。
- 影响：本 skill §五 要求「探 `check --env <活跃环境> --json`」。按此字面调用者拿不到就绪信号也拿不到失败信号（静默），会把「未探到」误当「已就绪」。本条为**存量缺陷**（非本变更引入），本变更未改参数解析。
- 建议：动词子解析器（或解析循环）统一消费 `--json`，或让 `verb_check` 扫描全部入参而非只看 `$1`；修好后可归并本条的 `--json` 前置写法。
- 本次处置：记账继续；就绪探针改以 `check --json`（`{"overall":"pass"}`）取值，未改代码（改则证据指纹失效）。

## SUGGESTION（可后置）

### S1 `design.md` 的 `static_checks` 示例仍用本仓不存在的 `scripts/` 路径

- 判定依据：`openspec/changes/align-language-norm-mechanisms/design.md:107` 示例为 `cmd: bash -n scripts/*.sh`；实际声明是 `deploy/project.yaml:48` 的 `bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh`（本仓无 `scripts/` 目录，任务 5.1 已按实际路径更正并留痕）。
- 建议：示例同步为实际 `cmd`，或标注「示例，实际以项目声明为准」。

### S2 `static_checks_for` 以 TAB 分隔三字段，`cmd` 内含 TAB 会被静默截断

- 判定依据：`deploy/deploy.sh:136`（以 `name<TAB>unit<TAB>cmd` 回传）与 `deploy/deploy.sh:684`（`IFS="$(printf '\t')" read -r c_name c_unit c_cmd`）。解析段未拒绝含 TAB 的 `cmd`，而 `AGENTS-deploy.md` §10.1 只禁了锚点 / 流式 / 折叠。
- 影响：当前 `cmd` 无 TAB，不构成实际缺陷；但声明面允许的输入会得到截断后的命令（少跑一段而不报错）。
- 建议：后续在 `static_checks_for` 与 `static_checks_of` 解析处对含 TAB 的 `cmd` fail-closed，或改用长度前缀 / JSON 传递。

## 核对明细（D1–D8 逐条）

| 决策 | 落点证据 | 判定 |
|------|---------|------|
| D1 复用所属单位 `carrier`，不新增层 | `deploy/deploy.sh:673`（`static)` 分支）、`:687`（从 `test_units` 取载体）、`:700`（`job_image_for unit "${c_unit}"`）；`norms/AGENTS-test.md` §4.4「执行载体」段 | 遵循 |
| D2 声明驱动：缺键只进 `notes` | `skills/_shared/worktree_merge_check.py:816`（取声明）、`:822`（缺键记 notes）、`:852`（`per_check` 进返回）；反向验证见任务 6.2 | 遵循 |
| D3 检查证据独立成文件、不并入 counts | `deploy/deploy.sh:327`（`evidence_emit_check`）、`:478`–`:488`（容器侧 `/out/checks/*`）；`norms/AGENTS-test.md` §4.4「产物形态」段明写 [禁止] 并入 `counts`（W1 仅涉字段名） | 遵循（字段名见 W1） |
| D4 目录模型「单位 × 层 + 三级优先序」 | `norms/AGENTS-test.md:78`–`:84`（三级优先序）、`:86`（默认值不是强制）；`norms/agents-defaults.yaml` `layout.test`（标题与三级注释） | 遵循 |
| D5 包管理器 / 测试运行器 / 版本源三事分家 | `norms/AGENTS-code.md:98`–`:99`（包管理器 Bun + 运行器独立指针）、`norms/AGENTS-test.md:198`（vitest + `bun run test`）、§三 六节版本接线（`toolchain.` 出现 9 次 ≥ 6） | 遵循 |
| D6 证据适配列（三值） | `norms/AGENTS-test.md:198`–`:203`（六行均非空）、`:205`（值域三值定义） | 遵循 |
| D7 `static_checks` schema | `norms/AGENTS-deploy.md:264`（位置 / 形状 / `unit` 须存在于 `test_units` / `cmd` 工作目录 `/work` / `[]` 与缺键语义 / 受限解析 fail-closed）、`:84`（入口 `test --layer static` 契约） | 遵循 |
| D8 andops 成为首个消费者、首检选零配置项 | `deploy/project.yaml:45`–`:48`（`shell-syntax` 绑 `andops`）、`deploy/deploy.sh:136` / `:673` / `:701`（声明 → 执行 → 落证据）；证据 `latest/checks/shell-syntax.json`（`rc=0`，指纹 `a078a96…`） | 遵循 |

**Non-Goals 核对**：

- `toolchain.*` 值未改——`git diff master -- norms/agents-defaults.yaml` 仅 `layout.test` 块变化。
- `check_*.py` 薄封装未从 unit 层迁出——`test_check_norms.py` / `test_check_skill_contracts.py` 等 6 个文件仍在 `skills/_shared/tests/`。
- 未新增 lint 工具配置——仓内无 `pyproject.toml` / ruff 配置，首个检查为零配置的 `bash -n`。

## 留痕与偏离

- **停止判据**按 `verify-standards.md` §三：仅「引用了具体 `<file>:<lines>` 的 CRITICAL」判停。本核对 0 条 CRITICAL，故不停止；W1 / W3 / S1 / S2 均记账继续。
- **工具偏离**：本机（Windows）上 `worktree_branch_changes.py` 以裸名 `openspec` 调用会命中一个失效的 shim（报 `Cannot find module 'C:\Users\nixgn\node_modules\@fission-ai\openspec\bin\openspec.js'`），导致任务数读成 `total=0` → `verdict=undecidable`。本步按该脚本既有的 `--openspec` 入口显式指向 `D:\Program Files\nodejs\openspec.cmd` 重跑，得 `verdict=complete`（24/24）。属执行机工具解析问题，非 change 状态问题；建议后续在 `and-env-ready` 配置层统一（skill 标准禁止各自按名探测）。
- **核对只读**：本步未修改任何代码或 change 产物；仅新增本报告。

## 验证执行留痕（步骤 6–11）

档位 `delivery`。目标机 `101`（`192.168.56.101`，机器声明面 `.opencode/machines/active`），部署环境 `test`（`deploy/envs/test.env`），`env: auto`。

| 步 | 动作 | 结局 |
|----|------|------|
| 6 检出 | base clone `~/.andops/repos/andops.git` 已存在 → `fetch origin feature/align-language-norm-mechanisms` → 复用迭代分支工作树 `~/.andops/worktrees/andops/feature/align-language-norm-mechanisms` → `reset --hard 21d65ce` | 执行（git 归 skill） |
| 7a ensure-ready | `check --json` → `{"overall":"pass"}`（kubectl 可用 + registry 有 `runner-python` / `runner-node`） | 执行 |
| 7b 静态检查 | `test --layer static --env test --branch …` → `shell-syntax` `rc=0`（`unit=andops`） | 执行 |
| 7c 单元 | `test --layer unit --env test --branch …`：`unit/andops` `pass`（184 例）、`unit/cli` `pass`（100 例，2 skipped） | 执行 |
| 8 构建/部署 | 入口未暴露 `warm` → 预热「不适用」；`build` → 「生产镜像清单为空（零工作负载项目），幂等成功、零镜像产出」；`up` → 幂等确保 ns `andops-feature-align-language-norm-mechanisms` | 执行（零工作负载，无对象） |
| 9 系统内 | `test --layer systest --env test --branch …`：`systest/andops` `pass`（17 例） | 执行 |
| 9' 端到端 | 计划表态段 `e2e: not_needed`（纯规范与门禁判定变更、无部署行为变化） | 不适用（事前豁免，不产生证据义务） |
| 10 证据 | 目标机产出并回传 `latest/{checks,unit,systest}` + `runs/20261104-2034*`、`runs/20261104-203543` | 执行 |
| 11 提交推送 | 本报告 + 新证据提交进分支后再次 `push` | 执行 |

**门禁复核（本机 `worktree_merge_check.py`）**：`allowed=true`、`reasons=[]`、`notes=[]`、`per_layer={unit:pass, systest:pass, e2e:skipped}`、`per_check={shell-syntax:pass}`、`task_completeness=24/24`、`evidence_source` 三份均指向本 change、`plan_source=align-language-norm-mechanisms`。

**指纹一致性**：三份 `summary.json` 与 `latest/checks/shell-syntax.json` 的 `code_fingerprint` 均为 `a078a9605e4d8b5c1588e21c54452f5d6e0eee509a994bbd91fa4bc75c53359d`，与本地代码树一致（证据仅在非证据提交之后产出，本报告落在 `dev-notes/test-reports/` 排除区内，不改变指纹）。

**其他记账**：入口信息 `check --env <env> --json` 静默无输出见 W3（本次以 `check --json` 取值，未改代码以免指纹失效）。

