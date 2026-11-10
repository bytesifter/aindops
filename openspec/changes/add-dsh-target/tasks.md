# Tasks

> 执行口径（本 change 全局适用）：`and` CLI 在本机全局指向 **master checkout**（junction `@andops/cli -> D:\code\andops\cli`），[禁止] 直接调用全局 `and`；本 worktree 内一律先 `npm run build`，再用 `node cli/bin/and.js`。`cli/test/*.mjs` 全部 `import "../dist/..."`，故任何 `node --test` 之前 [必须] 先 build。

## 0. 开工前置

- [x] 0.1 把 `master` 合入本分支（master 已前进且改了 `norms/AGENTS-openspec.md` 与 `skills/_shared/tests/check_norms.py`），解决冲突后 `npm run build`，跑既有基线（`npm test` 与 `python -m pytest skills/_shared/tests -q`）确认全绿；验证：`git log --oneline master..HEAD` 为空且两侧测试退出 0

## 1. 宿主 profile 数据表与 `--target` 落地

- [x] 1.1 编写宿主 profile 的单测：覆盖 `opencode` 与 `dsh` 两行数据的字段取值、`commandsDir` 为 `null` 时命令面被判缺席、未知 target 报错文案；验证先 `npm run build` 再 `node --test cli/test/targets.test.mjs` 全绿（新测试先行，红后绿）
- [x] 1.2 在 `cli/src` 新增宿主 profile 数据表（`hostDir` / `skillsDir` / `commandsDir` / `manifestPath` / `declarationRoot`），并把 `opencode.ts` 的 5 个路径函数改为按 profile 取值；验证 1.1 的新测试转绿，且 `cli/test/opencode.test.mjs` 原有断言不变
- [x] 1.3 把 `SUPPORTED_TARGETS` 改为 `["opencode", "dsh"]` 并让 `assertTarget` 走 profile 表；验证单测断言 `assertTarget("claude-code")` 抛错、`assertTarget("dsh")` 通过，且在临时空目录执行 `node cli/bin/and.js init --target claude-code --yes` 退出 1 且零写入（`and init` 无 `--dry-run`，故用临时目录验证）
- [x] 1.4 编写 dsh 装配的单测：`--target dsh` 时技能投到 `.dsh/skills/`、不创建 `commands/` 目录、manifest 带 `targets: ["dsh"]`；验证 `npm run build && node --test cli/test/dsh.test.mjs` 全绿
- [x] 1.5 实现 dsh 装配路径（技能拷贝与 `_shared` 走 `skillsDir`，跳过命令面），并复用既有声明面/机器面部署逻辑；验证 1.4 转绿
- [x] 1.6 更新 `cli/src/args.ts` 的 `--target` 取值校验与 `--help` 文案（默认 opencode，可选 dsh）；验证 `node cli/bin/and.js --help` 输出含两个取值，且 `cli/test/args.test.mjs` 全绿
- [ ] 1.7 把本 change 新增的四个测试文件（`targets` / `dsh` / `manifest` / `update-targets`）登记进 `cli/package.json` 的 `test` 脚本；验证 `npm test` 输出包含这四个文件且全绿（否则 `npm test` 的固定文件清单会漏跑新测试）

## 2. 声明面根探测原语

- [x] 2.1 编写根探测的单测：`.opencode/andops.yaml` 存在 → 返回 `.opencode`；仅有 `.dsh/andops.yaml` → 返回 `.dsh`；两者都存在 → 返回分裂错误；都不存在 → 返回未安装；验证 `python -m pytest skills/_shared/tests/test_declaration_root.py -q` 全绿
- [x] 2.2 实现 `skills/_shared/declaration_root.py`（唯一原语，供 Python 侧导入、shell 侧调用）；验证 2.1 转绿
- [x] 2.3 把 `and-env-ready/scripts/checks/check.sh` 的 `ad_find_root` 改为调用该原语，其余 `${ROOT}/.opencode/...` 替换为 `${HOST}/...`；验证 `bash skills/and-env-ready/tests/read-face-contract.test.sh` 全绿，且 21 处路径不再写死 `.opencode`
- [x] 2.4 把 `and-machine-manage/scripts/lib/common.sh` 的仓库根探测与 `${root}/.opencode/...`（含 `machine.sh` 调用点）改为宿主根变量；验证 `bash skills/and-machine-manage/tests/check-host-baseline.test.sh` 与 `check-ingress-probe.test.sh` 全绿
- [x] 2.5 在 `skills/_shared/references/base-definition.md` 补三处正文：声明面根解析规则、执行环境条款（DSH 宿主下缺 `POSIX_SHELL` 即报前置不可得、[禁止] 假设 `bash` 可用）、`N/A（<宿主> 不支持 <能力>）` 记法（`add-dsh-state-reader` 共用，记法正文唯一权威在此）；验证 `python skills/_shared/tests/check_norms.py .` 无新增错误

## 3. 技能正文去宿主化

- [x] 3.1 改写 `and-env-ready`（SKILL.md + `readiness-standards.md`）中的 `.opencode/...` 路径表述为「声明面根」，修复白名单同步；验证该 skill 内 `.opencode` 字面量清零（`Select-String` 计数为 0），且 `check_skill_contracts.py` 全绿
- [x] 3.2 改写 `and-machine-manage`（SKILL.md + `machine-standards.md`）的机器声明面路径表述；验证 `.opencode` 字面量清零、`check_skill_contracts.py` 全绿
- [x] 3.3 改写 `and-env-tidy`、`and-feature-qualify`、`and-feature-admit` 的声明面路径表述；验证三 skill 内 `.opencode` 字面量清零
- [x] 3.4 改写 `_shared` 的四份 references（`base-definition` / `classify-contract` / `gate-contract` / `safety-redlines`）与三处引擎 docstring；验证 prose/standards 文件 `.opencode` 清零，且残留仅限白名单（宿主候选清单 / opencode 专有适配器 `and-localenv-govern` / `a.opencode` 可执行名 / group 4 的镜像与排除项）

## 4. 守卫按宿主面判

- [ ] 4.1 编写 `check_skill_contracts` 的用例：`commandsDir` 为空时不要求 command 文件、仍要求目录与 SKILL.md `name`、副本存在；验证 `python -m pytest skills/_shared/tests/test_check_skill_contracts.py -q` 新增用例红后绿
- [ ] 4.2 实现 I1 按 profile 推导判据集合（四面 / 三面），不再写死 `.opencode/commands`；验证 4.1 转绿、既有四面用例不变
- [ ] 4.3 编写 `check_skill_copy_sync` 与 `local_copy_sync` 的双镜像用例：源 → 两个已装宿主目录；未装宿主目录不存在；`__pycache__` 跳过；验证 `python -m pytest skills/_shared/tests/test_local_copy_sync.py -q` 全绿
- [ ] 4.4 实现镜像目标集合按已装宿主枚举，并让 `iteration_metrics.EXCLUDES` 增 `.dsh/skills`；验证 `python skills/_shared/iteration_metrics.py --help` 口径说明含两项排除，并跑一次统计对比改动前后行数无异常
- [ ] 4.5 扩展 `check_skill_residue` 与 `check_skill_self_ref` 的扫描面到 `.dsh/skills`（仅认 `and-*`）；验证 `python skills/_shared/tests/check_skill_residue.py` 退出 0，且 `openspec-*` 与 `_shared` 不被判空壳

## 5. manifest 与多宿主更新语义

- [ ] 5.1 编写 manifest 单测：单 target 与双 target 两种结构、`targets` 数组、逐 target faces；验证 `npm run build && node --test cli/test/manifest.test.mjs` 全绿
- [ ] 5.2 实现单份 manifest + `targets` + 逐 target faces，并让 `isInstalledProject` 以 manifest 为首判据、兼容旧单宿主 manifest（缺 `targets` 视为 `["opencode"]`）；验证 5.1 转绿且 `cli/test/cli.test.mjs` 全绿
- [ ] 5.3 编写多宿主 update 单测：缺省更新 manifest 中全部 target、`--target dsh` 只更 dsh、`--dry-run` 逐 target 出计划；验证 `npm run build && node --test cli/test/update-targets.test.mjs` 全绿
- [ ] 5.4 实现 `and update` 默认遍历已装宿主、`--target` 显式限定、`--dry-run` 逐 target 输出；验证 5.3 转绿

## 6. 本仓自举

- [ ] 6.1 在本 worktree 执行 `python skills/_shared/local_copy_sync.py` 生成 `.dsh/skills/and-*` 与 `_shared` 镜像并入库（[禁止] 用 `and update`：linked worktree 会被 `rejectLinkedWorktreeTarget` 拒绝；master 侧合入后由 `and update --target dsh` 再生）；验证 15 个 `and-*` 目录 + `_shared` 存在，且 `openspec-*` 九个目录未被触碰
- [ ] 6.2 在 `.gitignore` 增 `.dsh` 侧 `*.secrets.env`、`*.local.env`、`exec-env.local.env`；验证 `git check-ignore -v .dsh/machines/x.secrets.env` 命中新规则
- [ ] 6.3 跑一次 `openspec update` 前后快照对比，确认 `.dsh/skills/and-*` 与 `_shared` 未被 openspec 清理；验证差异只落在 `openspec-*` 目录

## 7. 文档与规范同步

- [ ] 7.1 更新 `cli/README.md`：`--target` 取值与语义、双宿主装配面位置、多宿主 update 规则、manifest 新结构；验证文中命令与 `node cli/bin/and.js --help` 输出一致
- [ ] 7.2 更新 `openspec/config.yaml` 的装配面一行与 `norms/AGENTS-skill.md` 分发条款（`.dsh/skills` 为第二副本面）；验证 `python skills/_shared/tests/check_norms.py .` 无新增错误
- [ ] 7.3 更新 `norms/AGENTS-deploy.md` §九 的声明面路径表述（16 行 / 5 文件的 norms 面）；验证 `python skills/_shared/tests/check_norms.py .` 全绿、`check_skill_contracts.py` 全绿
- [ ] 7.4 更新 `docs/` 相关 10 文件（architecture 五篇 + quick-start + skill-system 两篇 + ops-skills-manual + roadmap）中的 `.opencode` 单一宿主表述；验证 `Select-String 'opencode' docs/` 命中处均说明双宿主

## 8. 集成验证

- [ ] 8.1 跑 CLI 全量测试：`npm run build && node --test cli/test/`，全部用例通过且无跳过项
- [ ] 8.2 跑守卫套件：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `check_skill_residue.py` / `check_skill_self_ref.py` 全部退出 0；并人工复核 `N/A（<宿主> 不支持 <能力>）` 记法全仓仅在 `base-definition.md` 定义一次，其余均为引用
- [ ] 8.3 在临时空目录用 `node cli/bin/and.js init --repo <本 worktree> --target dsh --yes --no-register` 装配（源是 linked worktree，[必须] 带 `--no-register`，否则触发「需要种子」报错；[禁止] 省略 `--repo`——会回落到全局源=master，静默拿到不含本 change 的技能），验证形态（`.dsh/skills/and-*`、无 `commands/`、`andops.yaml` 在 `.dsh/`），再用 `node cli/bin/and.js update --repo <本 worktree> --yes --no-register` 确认幂等（第二次计划为空）
