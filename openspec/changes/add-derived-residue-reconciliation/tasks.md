# Tasks

> 执行机 POSIX shell 取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL`（本机为 Git Bash）；下述命令以 `$SH` 代指。
> 文档影响分析（`AGENTS-docs.md` §三）：变更类型为「新增功能/用户可见特性」（skill 能力扩边）→ 同步 `docs/roadmap.md`（愿景·环境生命周期行）与 `docs/ops-skills-manual.md`（操作手册义务段）；无 API / 配置项 / 架构结构变更（`docs/architecture/README.md` 对机器域的表述在收 op 后仍为真，核对过、免同步）；`CHANGELOG.md` 本仓无该文件，豁免。
> 上游引用完整性（`AGENTS-project.md` §6.3）：`docs/technical/` 层全仓不存在，沿近期 change 惯例显式标注；上游 = `docs/roadmap.md` L105 / L111（ops skills 与环境生命周期表述，任务 5.1 同步）与 `docs/architecture/README.md`（现状即为真），无缺层。

## 1. 机器域退出 ns（BREAKING，先做）

- [x] 1.1 编写测试：改写 `skills/and-machine-manage/tests/floor.test.sh` 命名空间段——删「无主 ns → machine」两例（L107-109），改为「现存 ns 任意选择性删除 → 拒（原因含『ns 非机器域』）」「取不到集群锚 → 拒」；新增断言 `MECH_OPS[cluster]` 不含 `delete-ns`。验证：`$SH skills/and-machine-manage/tests/floor.test.sh` 失败（先红）
- [x] 1.2 实现代码：`floor.lib.sh` 的 `fl_owner_ns` 收敛为恒「ns 非机器域 → 拒」（保留基线文案语义：基线 ns 归入口、机器域对环境层只读）；`act.sh` 删 `cluster:delete-ns`（`MECH_OPS`、`DESTRUCTIVE`、执行三分支）。验证：任务 1.1 转绿，`$SH skills/and-machine-manage/tests/invariants.test.sh` 失败=0（实施记录：invariants 先在红——旧测试未随 D3 落点声明契约同步，未 export `LOCAL_PATH_DIR`；已按 `floor.test.sh` 同款声明注入修复，非本 change 引入的回归）
- [x] 1.3 文档：`machine-standards.md` §五.1 命名空间行改为「ns = 应用域（机器域禁删）；集群 reset / 机器退役的非选择性清空不受限」；`intents.md` 删「无主 ns」孤儿回收行、target 形态表删 `cluster:delete-ns` 行。验证：`grep -rn "delete-ns" skills/and-machine-manage/references/` 零命中，通读两处与 `norms/AGENTS-deploy.md` §二.2/§八 对齐无复述规范正文（`AGENTS.md` §六.7）
- [x] 1.4 测试：`for f in skills/and-machine-manage/tests/*.test.sh; do "$SH" "$f" || exit 1; done` 退出码 0（机器域全量无回归）。实施记录：14/14 全绿；其中 `invariants` / `provision-dag` 两测试**先在红**（均非本 change 引入——前者未随 D3 落点声明契约同步、后者未随「值经调用方注入」契约注入机器域键），已按仓库既有注入模式（`machine-env-prefix.test.sh` / `floor.test.sh`）修复并注入**声明面真实值**（`101.env` + `agents-defaults.yaml` machine 段）

## 2. 治理报告稳定小节

- [x] 2.1 文档：`skills/_shared/templates/governance-report.md` 新增契约小节 `## 派生残留（无主）`（列：对象 / 归属分支 / 判定依据 / 丢失清单摘要）+ 对应填写规则 + 版本记录行；注明与「应用制品 / 缓存占用」节的分工（后者 registry 画像驱动、前者 ns 归属台账驱动）；`## 候选对象（未合并）` 一字不动。验证：通读模板，契约小节命名稳定、原小节零 diff
- [x] 2.2 测试：`python skills/_shared/tests/check_skill_contracts.py` 退出 0

## 3. and-env-tidy 集群侧对账义务

- [x] 3.1 文档：`governance-standards.md` §四 新增「集群侧派生残留对账」义务——只读枚举（ssh 目标机 `kubectl get ns -o json`，annotation `<项目>-ns-owner` 优先、ns 前缀兜底）× 分支台账判主（design D1 四行矩阵）；只读直连名分一句（引 `_shared/references/safety-redlines.md` §二 只读条款）；「无标注且前缀不匹配 → 未归类保守保留 + 报告标注」；[禁止] 直连集群执行变更、回收一律经入口。验证：通读引用锚存在（`AGENTS-deploy.md` §三 / §八、`safety-redlines.md` §二）、无规范正文复述（`AGENTS.md` §六.7）、与 §四 现行「按已知分支核对」段衔接不矛盾
- [x] 3.2 文档：`governance-standards.md` §八 报告要求增「未观测」三态——入口未声明 / `check` 非零 / 无运行时 → 对账记「未观测（原因）」且进报告「要点·需要你处理」，[禁止] 记「不适用」（`AGENTS-deploy.md` §七 三态只指针引用，不复述正文）；`SKILL.md` 义务清单同步加一行。验证：通读 §八 与模板小节对应、SKILL.md 与 references 无强度不一的重复规则
- [x] 3.3 测试：`python skills/_shared/tests/check_skill_contracts.py` 与 `python skills/_shared/tests/check_norms.py` 退出 0；对照 10-22 myagent 事故逐环节走查修订后标准——派生不命中（对账可发现）、盲跑（「未观测」可显性化）、机器域（恒拒）三环节各有条款锚点，未覆盖项为零或已记录处置

## 4. and-feature-discard 红线收窄与回收序列

- [x] 4.1 文档：`discard-standards.md` §二 候选来源增第二稳定小节「派生残留（无主）」；§四 删除序列增「已合并派生残留」步（仅经入口 `recycle --env <活跃环境> --ns <ns> --branch <分支>`，[禁止] 直连集群；删前复验覆盖残留实时状态：ns 仍在 / 标注归属分支与报告一致）；§五 对象清单表增对应行；红线段把「[禁止] 触碰已合并对象」改写为载体 / 残留二分（git 载体仍禁，派生残留经本节序列放行）；丢失清单条款强制列明 PVC / helm release / pod；§七 增无运行时三态（记账 + 继续）。`SKILL.md` 红线、义务、反触发与 frontmatter description 同步。验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0（含 description 一致性）；`grep -n "\-D\b\|--force" skills/and-feature-discard/references/discard-standards.md` 结果不含派生残留对象
- [x] 4.2 测试：对照判主矩阵走查 discard 流程——「活分支未合并 ns」「活分支已合并 ns」「分支消亡 ns」「未归类 ns」四态在 discard 视角各有处置（保留 / 可入候选 / 可入候选 / 不可入候选且标注）。走查记录：①活分支未合并 → tidy 判主①有主，不入「派生残留（无主）」小节，discard **保留**；②活分支已合并 / ③分支消亡 → tidy 判②入小节，discard **可入候选**（复验归属标注一致后经入口回收）；④未归类（无标注且前缀不匹配）→ tidy 判③保守保留 + 报告标注，**不可入候选**（候选只来自稳定小节，人工处置不进菜单）。四态处置唯一，歧义为零

## 5. 文档同步

- [x] 5.1 文档：`docs/roadmap.md` L111 环境生命周期行扩入「集群侧残留对账（`and-env-tidy` 只读识别 → `and-feature-discard` 受控回收）」。验证：通读该行与 L105 ops skills 段一致
- [x] 5.2 文档：`docs/ops-skills-manual.md` tidy 义务段（L79 附近）补集群侧对账与「未观测」；discard 段补第二候选来源与派生残留回收。验证：通读与两 skill 标准一致，无行为正文复述漂移

## 6. 部署副本与全量回归

- [x] 6.1 实现代码：同步部署副本 `.opencode/skills/and-machine-manage/**`、`.opencode/skills/and-env-tidy/**`、`.opencode/skills/and-feature-discard/**`（源仓库自举）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过
- [x] 6.2 测试：全量回归——`for f in skills/and-machine-manage/tests/*.test.sh; do "$SH" "$f" || exit 1; done` + `python -m pytest skills/_shared/tests -q` + `openspec validate add-derived-residue-reconciliation --type change`。验证：三条全绿（实测 14/14 + 128 passed + valid）

## Workflow follow-up

- 按 and-feature-qualify / and-feature-admit 流程收口与归档；本 change 含 spec delta（非 skip_specs），归档时三份 delta（and-machine-manage / and-env-tidy / and-feature-discard）合入主 spec。
- myagent 侧首轮对账实际运行与历史残留（`myagent-align-ingress-addressing` / `myagent-build-test-image`）处置另行立项，不属本 change。
