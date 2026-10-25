# Tasks: remove-specs

> 顺序硬约束：组 1 未勾完不得进入组 2（防丢内容）。本 change 走 skip_specs：spec 删除是直接文件任务，任何阶段 [禁止] 创建 delta spec。

## 1. 归属核对（spec 承诺 ⊆ 所属体系，缺口先补）

- [x] 1.1 核对 8 份墓碑 spec（审计五件 + env-ready/env-tidy/discard）：确认除采用声明与指针外无独占行为承诺（env-tidy 的职责范围枚举需与 SKILL.md 反触发章比对）；验证：逐份结论记录在案，无未承载承诺
- [x] 1.2 核对 and-feature-qualify 6 条 requirement 逐条在 `references/verify-standards.md` 与 `SKILL.md` 九章找到承载（重点：树指纹、not_executed 证据、语义冲突交人、master 拒绝门禁）；缺口补进 references；验证：6 条逐条勾选核对记录
- [x] 1.3 核对 and-feature-admit 6 条 → `references/integration-standards.md`；缺口补进 references；验证：逐条勾选核对记录
- [x] 1.4 核对 and-machine-manage 12 条 → 自身 `SKILL.md` + `references/`；缺口补进；验证：逐条勾选核对记录
- [x] 1.5 核对 exec-env 2 条 → `skills/_shared/references/base-definition.md`（含 POSIX_SHELL、缺失回退 bash、gitignore 不入库三承诺点）；缺口补进 base-definition；验证：三承诺点逐条确认
- [x] 1.6 核对 andops-cli 40 条 → `cli/README.md` + 代码测试承载度；README 缺失且属行为承诺的点补进 README，纯实现细节判定由测试承载并记录判定；验证：40 条逐条有归属结论

## 2. 删除 specs

- [x] 2.1 删除 `openspec/specs/` 全部 13 个目录（git rm）；验证：`openspec list --specs --json` 返回空 specs 数组

## 3. 守卫四面化

- [x] 3.1 `skills/_shared/tests/check_skill_contracts.py`：I1 五面改四面（删 spec 面，含正向缺失与反向无 skill 两向检查）、整删 I3 `pointer_issues()` 与 I5 对齐版本校验（含 `ALIGN_LINE_RE` / `REQUIREMENT_HEAD_RE`）、`SCAN_GLOBS` 去 `openspec/specs/**`、模块 docstring 不变式清单改写；验证：`python check_skill_contracts.py` 输出 0 命中
- [x] 3.2 `test_check_skill_contracts.py` 同步：删 I3/I5 用例、五面用例改四面断言；验证：`pytest test_check_skill_contracts.py` 全过
- [x] 3.3 `check_skill_residue.py` 删「悬空 spec」检查；验证：脚本运行正常且 `pytest test_check_skill_residue.py` 全过
- [x] 3.4 `norms/retired-names.yaml` 扫描面说明去 `openspec/specs/`；验证：文件注释与守卫实际扫描面一致

## 4. 宪法 / norms / config / docs 联动

- [x] 4.1 `AGENTS.md`：§六.9 重写为「不设 specs，openspec 仅作变更工作台，内容归所属体系（规范归 norms、能力行为归 skills 随包文件、工具契约归 cli/README、项目放置规则归 config context）」；§六.8 Q1 增补作者集判据一句（产物规则归属 = 作者集：跨能力/跨项目 → norms，单一能力 → 随包 references）；更新末尾元数据；验证：文件内不再有「specs 只保留 skill 行为契约」表述，且 `check_norms.py` 通过
- [x] 4.2 `norms/AGENTS-skill.md`：§二 改名纪律「五面」表述改四面、§五 删采用声明与对齐版本两条、分发副本机制指针 `openspec/specs/andops-cli` 改 `cli/README.md`、§六 落点表拆分（skill 产物形态行保留，项目特有行移除并指向 config context）；更新元数据；验证：文件内 grep `openspec/specs` 清零
- [x] 4.3 `norms/AGENTS-openspec.md`：删「skill 采用声明 [必须] 为指针式」条款及本文件内其余 specs 引用行；更新元数据；验证：文件内 grep `openspec/specs` 清零
- [x] 4.4 `openspec/config.yaml` context：目录结构行「openspec/ 变更与 skill 行为契约」改「openspec/ 变更工作台」；放置规则节新增「内容→落点总图」（出厂系统 norms/skills/cli 单源远引与复制分发形态、工作台 openspec/dev-notes/scripts、参照系 AGENTS.md/docs、产物 articles、装配面 .opencode）与「norms→skills 引用白名单」（仅分工指名与产物规则指针，禁止复述对方正文）；验证：config.yaml 可解析且总图 9 目录齐全
- [x] 4.5 docs 指针行清扫：`docs/architecture/business.md` §3 注（「每个 skill 的行为契约见 openspec/specs/<skill>/」改为指向 skills 随包文件）、`docs/technical/skill-system/README.md` 与 `entry-matrix.md` 中 specs 相关行；验证：docs/ 内 grep `openspec/specs` 清零
- [x] 4.6 审计 skill 指名核查：`and-norm-audit` 与 `and-upstream-audit` 的 `SKILL.md` / `references/` 中对 specs 的指名与引用改写（上游细化链口径改为 norms+architecture+config context）；验证：两 skill 文件内 grep `openspec/specs` 清零，且 skill 改动后本地副本经 `local_copy_sync.py` 同步

## 5. 全绿收口

- [x] 5.1 全仓引用面清零：`git grep -n "openspec/specs"` 仅剩本 change 目录与 changes/archive/（历史不可改）；验证：grep 输出符合豁免清单
  - 豁免清单（实跑后固定）：openspec/changes/archive/**、openspec/changes/remove-specs/**、dev-notes/**（历史治理报告与测试证据，历史不可改）、`.opencode/commands/opsx-*` 与 `.opencode/skills/openspec-*`（vendored 工具面，非本仓维护，business.md §3 已声明）
- [x] 5.2 OpenSpec 机械层：`openspec validate --all --json` 通过且 spec items 为 0；`openspec list --json` 无异常；验证：两命令输出检查
- [x] 5.3 守卫与测试全绿：`python check_skill_contracts.py` 0 命中、`pytest skills/_shared/tests/` 全过；验证：两命令退出码 0
- [x] 5.4 守护缺口核对：核对 and-norm-audit 规则抽取面是否覆盖 config.yaml context，结论记录于 design.md Open Questions；验证：design.md 含结论（缺口：抽取面不含 config context，白名单暂无审计守护，文本层由 §六.7 兜底）

## 6. master 再同步与再安置（决策 9）

- [x] 6.1 合入 master 最新（再同步）：`git merge master`；解 `openspec/config.yaml` 冲突——保留本 change 的「内容→落点总图」与「引用白名单」结构，吸收 master 新增的 `deploy/` 目录行（新立「项目实现」节承载）；验证：config.yaml 可解析、总图含 deploy 行、白名单在位
- [x] 6.2 新建 `deploy/README.md` 承接入口契约：deploy-domain R1（六动词 + 空镜像清单 + 就绪读面）与 R3 机制段（挂载执行、零镜像构建）压缩迁移，R2 的「自举 ns」并入；验证：4 条 requirement 逐条有落点结论记录（R1→动词表、R2→自举段、R3→载体段、R4→就绪与证据段）
- [x] 6.3 顺序语义指针核对：R2「unit 先于构建」与 R4「单元证据依赖目标机就绪」指向 `verification-pipeline.md` / `AGENTS-test` §3.2 / §4.3（master 已有，合并后核对锚可解析）；验证：指针锚可解析，无悬空（pipeline §一~§五、AGENTS-test §3.2/§4.3、AGENTS-deploy §三 各 1 处命中）
- [x] 6.4 machine-manage 增量核对：「共享测试 runner 镜像供给」与 `skills/and-machine-manage`（SKILL.md / machine-standards / prepare-runner-images）覆盖比对，缺才补；验证：覆盖结论记录（结论：零迁移——machine-standards §4.14 全承诺点在位、capabilities.tsv 有 ensure-runner-images 行、check.sh 三态判定在位）
- [x] 6.5 删净 2 份 spec：`git rm -r openspec/specs/and-machine-manage openspec/specs/deploy-domain`（deploy-domain 为 master 新增文件）；验证：`openspec validate --all` spec-items=0（目录残留 0）
- [x] 6.6 全绿复核：`git grep openspec/specs` 活跃面归零（豁免清单同 5.1）、`check_norms.py` 0 errors、契约守卫 0 命中、pytest 全过、`local_copy_sync.py` 幂等；验证：各命令退出码 0（pytest shared 122 + article 26 双绿；§四.1 旧引用无回归）

## Workflow follow-up

- 经 and-feature-qualify 收口（分层测试 + 证据落盘 + 推送分支）。
- 经 and-feature-admit 准入合并 master 并集成验证，归档本 change（skip_specs 已声明，归档无 spec 写回）。
- and-feature-admit 收口报告 [必须] 含「引用白名单守护」结论段（结论：**缺口**——and-norm-audit 抽取面不含 config.yaml context，文本层由宪法 §六.7 兜底；详见本 change design.md Open Questions；如需审计维度守护，留后续 change）。
