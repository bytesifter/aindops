# Tasks

> 七组：面迁移（1.1–1.4 必须**同一提交**完成，防「声明面分裂」）→ 去硬编码 → 守卫去重 → 本仓文档 → CLI 的 init 宿主选择 → CLI 的换宿主防护 → 验证收口。

## 1. 面迁移（单提交）

- [x] 1.1 `git mv .opencode/andops.yaml .dsh/andops.yaml`，并把文件内注释里的 `.opencode/machines/` 改为 `.dsh/machines/`；验证：`python skills/_shared/declaration_root.py .` 输出 `.dsh` 且退出 0
- [x] 1.2 `git mv .opencode/machines .dsh/machines`；验证：`.dsh/machines/active` 单行仍为 `101`，`.dsh/machines/{101,115}.env` 均存在且 `git diff --stat` 仅显示重命名
- [x] 1.3 新增 `.dsh/.andops-manifest.json`（`faces.commands` 为空数组、`skills` 全列 14 个 + `_shared`、`declarations: ["andops.yaml"]`、`machines: true`、`agentsMdSha256: null`、`cliVersion: "0.1.0"`、`schema: 1`）；验证：`ConvertFrom-Json` 解析成功且 `faces.commands.Count -eq 0`
- [x] 1.4 `git rm -r .opencode/commands .opencode/skills .opencode/.andops-manifest.json`，删空 `.opencode/`；验证：`Test-Path .opencode` 为 `False` 且 `git status` 无 `.opencode` 残留

## 2. 去硬编码

- [x] 2.1 `deploy/deploy.sh` 的机器指针与 env 路径（现已写死 `.opencode/machines/`）改为**内联双宿主探测**（遍历 `.opencode` / `.dsh`，取含 `andops.yaml` 者；两个都在即 `die`），同步注释；验证：`bash -n deploy/deploy.sh` 通过，且删掉 `.opencode` 后 `MACHINE` 解析为 `101`
- [x] 2.2 `skills/_shared/worktree_merge_check.py` 的 `_machine_pointer` 改用 `declaration_root.detect()`，并同步 docstring / notes 文案（`.opencode/machines/active` 字样清零）；验证：门禁输出 `reverify.machine_pointer = "101"`
- [x] 2.3 `skills/_shared/tests/check_declaration_keys.py` 的 `DECL` 改由 `declaration_root.detect()` 解析，报错文案同步；验证：该守卫退出 0 且文件内 `.opencode` 字面量计数为 0

## 3. 守卫去重

- [x] 3.1 `skills/_shared/tests/check_skill_contracts.py`：`HOST_DIRS` / `COMMAND_HOSTS` / `host_dirs()` 各保留一份；验证：`Select-String 'HOST_DIRS ='` 命中 1 次、`def host_dirs` 命中 1 次，守卫退出 0

## 4. 本仓文档与上下文

- [x] 4.1 `openspec/config.yaml` 的 context「装配面」一句改述为「本仓自用面 `.dsh/`；`.opencode/` 仅在目标项目装 opencode 时存在」；验证：`openspec validate --strict` 通过
- [x] 4.2 `norms/AGENTS-deploy.md` §五「本地工作树由 **OpenCode** 创建与管理」泛化为宿主无关表述（opencode 经其 API 作示例保留、dsh 为 git 原生），保留配套的 `[禁止] git worktree remove` 语义；验证：`check_norms.py .` 退出 0
- [x] 4.3 `cli/README.md` 增一条「源码与全局 `and` 解耦」的操作说明（改 `cli/` 后需重新构建/安装；`--repo` 只提供内容）；验证：文档存在该条且未删除 opencode 目标能力描述
- [x] 4.4 「发现即登记」：在 `docs/roadmap.md` §7.1 增 `F-17`（init 缺省不探测/不显式）与 `F-18`（无换宿主流程致双声明面）两行，状态 `已派发(migrate-self-host-face-to-dsh)`，并同步 `openspec/changes/record-known-issues/design.md` 的 D2 至 18 行；验证：两处行数一致（18）且 `F-17`/`F-18` 的编号/状态/去向逐行相同

## 5. CLI：init 的宿主选择（D7）

- [x] 5.1 `cli/src/args.ts`：`--target` 缺省不再取 `"opencode"`，改为「未显式给出」的空值语义（保留 `targetExplicit`）；验证：`node --test cli/test/args.test.mjs` 通过
- [x] 5.2 `cli/src/commands.ts` 的 `runInit` 增 target 解析：显式 > 目标目录已有宿主面沿用 > 探测（`~/.dsh` 信号 / `PATH` 上 opencode + `~/.local/share/opencode`）> 都无则报错（列可选值 + 提示 `--target`，[禁止] 猜）；验证：新增用例覆盖四条分支（空目录无信号报错、已有 dsh 面沿用、已有 opencode 面沿用、两信号并存时 dsh 优先）
- [x] 5.3 `cli/src/version.ts` bump 0.1.0 → 0.2.0；验证：`and --version` 输出 0.2.0（重新构建后）

## 6. CLI：换宿主 fail-closed（D8）

- [x] 6.1 `runInit` 写入前探测另一宿主的 `andops.yaml`：异宿主已装 → error 退出且**不改盘**，文案含「检测到 <目录>/andops.yaml；请先删除旧面或等待 and switch」；双面并存 → 额外提示「当前处于声明面分裂态」；同宿主 → 维持现状 warn；验证：新增用例「`.opencode` 已装 + `--target dsh` → 退出非零且 `.dsh/andops.yaml` 未生成」
- [x] 6.2 回归既有 init/update 用例：`node --test cli/test/*.test.mjs`（含 `dsh.test.mjs`、`targets.test.mjs`、`update-targets.test.mjs`）；验证：全部通过

## 7. 验证与收口

- [ ] 7.1 守卫五项全 0：`check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py`（应为「1 个宿主镜像」）/ `check_declaration_keys.py` / `declaration_root.py .`（输出 `.dsh`）；验证：五条退出码均为 0
- [ ] 7.2 就绪面复核：`and-env-ready` 的 S0 面（`<声明面根>/.andops-manifest.json` 与副本齐）判 PASS；验证：跑该 skill 的 check 脚本并记录 S0 行结论
- [ ] 7.3 全量回归：`python -m pytest skills/_shared/tests -q` 与 `node --test cli/test/*.test.mjs` 通过；验证：两套退出 0
- [ ] 7.4a 迭代声明增补：`dev-notes/feature/2026.11.11-record-known-issues/` 的 `README.md` 的 `change 清单` 追加 `migrate-self-host-face-to-dsh`；`requirements.md` 增 `R-4`（自用面迁 dsh）/`R-5`（硬编码清零）/`R-6`（init 宿主选择与换宿主防护）；`design.md` 增对应决策行；`test-plan.md` 通过标准补迁移与 init 判据；验证：`docs_triad` 四项全 `ok`
- [ ] 7.4b 门禁与证据：因树变更指纹变化，静态检查证据须经目标机入口 `test --layer static` 重产；验证：`worktree_merge_check.py --dir . --iteration 2026.11.11-record-known-issues --profile delivery` 输出 `allowed=true` 且 `per_check.shell-syntax=pass`

## Workflow follow-up

- 本 change 准出后与 `record-known-issues`、`backfill-known-issues` 一同由 `and-feature-admit` 合并归档；归档时确认 `.opencode` 未被 `and update` 意外重建。
- `and switch`（一键换宿主）作为后续能力，[必须] 在 `docs/roadmap.md` §7.1 登记去向后再立项。
- 全局 `and` 需重新构建/安装才生效；本轮不改安装动作，只在 `cli/README.md` 说明。
