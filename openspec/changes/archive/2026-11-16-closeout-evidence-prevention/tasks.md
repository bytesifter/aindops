# Tasks

## 1. 规范：证据落点与预防判据（`norms/AGENTS-test.md` §3.2）

- [x] 1.1 在 §3.2 增「目标机运行期证据落点 = 一次性域」规则：落点指针 `./norms/AGENTS-deploy.md` §五、[禁止] 直接落迭代分支工作树、交付经收证回传；验证：`python skills/_shared/tests/check_norms.py` rc=0，且新增段落只含指针、未复述 §五 正文。
- [x] 1.2 在 §3.2 增「证据不入工作树」可验判据（取证后目标机该分支工作树 `git status --porcelain -uall` 为空，非空须修落点后重取）；验证：`check_norms.py` rc=0，且条款内的命令可原样就地执行（在当前分支工作树跑出可判定的输出）。
- [x] 1.3 同步 `skills/_shared/references/evidence-contract.md` §四 与 `docs/architecture/contracts/evidence.md` §4 的指针行（只指 §3.2、不复述）；验证：两处均只出现指针，人工比对无规则正文重复，`check_norms.py` rc=0。

## 2. qualify 侧：收证回传义务（`verify-standards.md` §六）

- [x] 2.1 在 §六 增 [必须] 回传条文：`runs/` 原始件回传入迭代 `test-reports/runs/`，闭集指针 §3.2，[禁止] 只留目标机；验证：`python skills/_shared/tests/check_skill_contracts.py` rc=0。
- [x] 2.2 在 §六 增回传验收与 qualify 自检：文件名集合相等 + 逐件 blob 相等、目标机工作树干净判据、失败处置；验证：条文含可执行命令与失败处置，`check_skill_contracts.py` rc=0。
- [x] 2.3 在同节增「回传清单入验证报告」的义务（回传文件、失败件、工作树判据结论）；验证：条文与 `skills/_shared/templates/qualify-report.md` 的对应栏目一致（人工比对，无悬空引用）。
- [x] 2.4 经 `skills/_shared/local_copy_sync.py` 同步 `skills/` → `.dsh/skills` 镜像；验证：`python skills/_shared/tests/check_skill_copy_sync.py` rc=0。

## 3. admit 侧：回传闭集与验收对齐（`integration-standards.md` §九）

- [x] 3.1 把 §九 既有回传句补齐闭集与验收判据，措辞与 `verify-standards.md` §六 同强度（[禁止] 两处强度不一）；验证：`check_skill_contracts.py` rc=0，且两处条文逐项对齐（按「闭集 / 副本唯一性 / 验收 / 失败处置」四栏人工比对）。
- [x] 3.2 同步镜像；验证：`check_skill_copy_sync.py` rc=0。

## 4. 入口：契约步环境隔离（F-46）

- [x] 4.1 把 e2e 演练的入口契约步改为 `env -u EV_ROOT -u EV_LATEST` 形态（清除调用方证据面后再执行），其余演练步保持本轮证据面；验证：`bash -n deploy/deploy.sh` rc=0，且 `grep -n 'entry-contract.test.sh' deploy/deploy.sh` 显示该步已带环境清除。
- [ ] 4.2（**断言已落**：`(15-a)` 机制自证 + `(15-b)` 源码形态守卫已加，目标机 `bash -n` 通过，`env -u` 自证实测输出 `[][]`；**待验**：套件整体 rc=0 须在目标机 base clone 内运行——执行机无 POSIX bash） — 在 `deploy/tests/entry-contract.test.sh` 增离线断言：以 bash 桩记录子调用环境，断言契约步子进程的 `EV_ROOT` / `EV_LATEST` 为空；验证：新增断言在套件内通过（rc=0）。
- [ ] 4.3（**未执行**：回归需运行 `bash deploy/tests/entry-contract.test.sh` 整体，执行机无 POSIX bash（就绪三态③），待本分支推送后由 qualify/admit 轮在目标机执行） — 回归：调用方显式导出 `EV_ROOT` / `EV_LATEST` 时，e2e 的契约步不再因继承证据面而失败；验证：运行 `bash deploy/tests/entry-contract.test.sh` 整体 rc=0 且既有 e2e 环境解析断言仍通过。

## 5. tidy 侧：落点外游离物动作化（F-54）

- [x] 5.1 改 `skills/and-env-tidy/references/governance-standards.md` §四 末条：只读清单升级为「动作 + 验收 + 下轮复核」，按 owner（入口 / 人 / 未归类）给动作，保留 [禁止] tidy 自行删除与安全地板指针；验证：`check_skill_contracts.py` rc=0，owner 三分齐备且各自带验收判据。
- [x] 5.2 改 `skills/_shared/templates/governance-report.md`：动作结果节新增 `### 声明落点之外的游离物（物主清理 · 验收）`，列「对象 / 位置 / 规模 / owner / 动作 / 验收判据 / 上轮状态」，并在填写规则段补该节语义；验证：`python skills/_shared/tests/test_report_contract.py` rc=0，且 `skills/_shared/report.py` 的渲染路径不因新增小节报错（就地跑一次报告渲染冒烟）。
- [x] 5.3 同步镜像；验证：`check_skill_copy_sync.py` rc=0。

## 6. 集成验证（仅跨组集成检查）

- [ ] 6.1（**未执行**：需目标机该分支工作树存在（依赖推送 + 供给），同门槛 B；判据命令已写进 `norms/AGENTS-test.md` §3.2） — 在本迭代 qualify 轮次实测预防判据：目标机该分支工作树 `git status --porcelain -uall` 为空，且迭代 `runs/` 与目标机 `runs/` 的文件名集合与逐件 blob 相等；验证：两条命令的输出与比对结论落本迭代 `test-reports/`，失败项逐条列明。
- [ ] 6.2（**部分通过**：Python 侧守卫全绿（check_norms 基线除外 / check_skill_contracts / check_skill_copy_sync / test_report_contract）；`entry-contract.test.sh` 一项须目标机运行，未执行） — 全量守卫：`check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` / `test_report_contract.py` / `deploy/tests/entry-contract.test.sh` 全部 rc=0；验证：逐条命令与 rc 记入本迭代验证报告。
- [ ] 6.3（**未执行**：`requirements.md` 属本迭代三件套，尚未创建（apply 阶段产物）；`docs/architecture/contracts/evidence.md` 已同步指针） — 文档映射收口：本迭代 `requirements.md` 记下游承接项、`docs/architecture/contracts/evidence.md` 已同步；验证：按 `./norms/AGENTS-docs.md` §三 映射表逐行核对，无遗漏、无多余改动。

## Workflow follow-up

- 合并后归档 change（归 `and-feature-admit`）。
- 存量工作树 / 分支 / ns / 镜像的回收不在本 change，随 `closeout-reclaim-channel` 收敛。
- 本 change 与 `closeout-reclaim-channel` 的入口改动无交集：本 change 只碰 e2e 演练的契约步环境，不碰 `recycle` / `prune`。
