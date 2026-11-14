# Tasks

前置：F-27（`fix-integration-evidence-integrity`）已并入 master 后方可开工第 2 组之后各组（design D6 排序依赖）。

## 1. 前置确认

- [x] 1.1 核对 F-27 并入状态：`openspec list --json` 中 `fix-integration-evidence-integrity` 已不在活跃列表且 master 第一父链含其归档提交；未满足则本 change 记「阻塞等待」暂停实施。验证：核对结论（满足 / 阻塞）留痕
  > **结论（2026-11-13，复判）**：**满足**——`fix-integration-evidence-integrity` 与 `fix-ev-root-clobber-in-verb-test` 均已归档并入 master（merge 8a83d0bc / 92455a00，收口报告 20261113-220102 / 20261113-231612）；F-27 台账已关闭；F-43（T2 目标机 worktree 并行干扰）已新登记（P1，不阻塞本 change）。分支已同步 master（05bec40a）。第 2 组起可开工。

## 2. 契约测试与单测先行（红）

- [x] 2.1 契约测试沙箱基座迁移：`deploy/tests/entry-contract.test.sh` 新增 `EV_ROOT` 指向临时目录的沙箱基座，将非 (6)/(6d) 组的根面证据引用（`:406`、`:459`、`:461`、`:529`、`:688`、`:699`、`:705`、`:743`、`:750`、`:809`、`:853`、`:867`）改指沙箱面，(6i) 迭代内断言不动。验证：`bash deploy/tests/entry-contract.test.sh` 行为不变全绿（仅沙箱位置迁移），grep 测试文件确认非反转用例无 `dev-notes/test-reports/` 真实面残留
  > **实施注记（2026-11-14）**：SANDBOX 基座 = 套件顶部 `export EV_ROOT="${WORK}/ev-root" EV_LATEST=latest`（F-27 后双段显式即完全采用，全部 test/collect 自动落沙箱）；15 处引用迁移（含 cleanup 的 contract-* 清理行，随 WORK 一并清）；(14-c)/(14-d) 补 `unset EV_LATEST`（顶部 export 的 EV_LATEST 会污染半显式断言）；(14-e)/(14-f) 片段内 unset 保 fallback 语义；(6n) 与集群段块首改**子进程级 env -u / 块首 unset** 恢复入口默认解析语义（主 shell unset 会拆掉其后离线用例的基座——已踩坑修正）。实测 `pass=177 fail=0 skip=7` 行为不变全绿。
- [x] 2.2 编写「缺迭代目录拒跑」契约断言：(6)、(6d-a)、(6d-b) 用例反转为新语义——默认模式迭代解析失败 → 入口退出非 0、输出含「缺迭代目录」指引、根面不落盘（含 `EV_ROOT` 未设与已设两分支：已设时证据落沙箱面）。验证：三项用例先红（现行为回落落盘）——红已离线确认（(6) 经 `env -u EV_ROOT -u EV_LATEST` 子进程级反转，本地无 kubectl 的簇组段在目标机 qualify 复验转绿）
- [x] 2.3 编写 runs 留档闭集契约断言：runs 归档目录不含 `*.log`、含 `junit.xml` / `rc.txt` / `suites.rc` / `summary.json`。验证：新用例先红（现白名单复制 `suites.log` 与 `checks/*.log`）——(11-g) 红已确认并随 3.2 转绿
- [x] 2.4 编写 checker 收窄单测：`skills/_shared/tests/test_worktree_merge_check.py` 增「根面证据不再被寻址」用例并保留「迭代内证据寻址」回归用例（含回落收容批次件、契约沙箱件两类原根面形态）。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 新用例先红；原根面采信用例（`:1364`、`:1378` 形态）删除或反转——两个新用例先红已确认；4 个原并集采信用例反转（跨迭代不寻址 / 迭代内逐单位 / runs 不扫 / 扫描数 1），1 个前提失效用例（多命中排序）删除

## 3. 实现同步（绿）

- [x] 3.1 实现 `deploy/deploy.sh` evidence_root 双模：默认模式迭代解析失败 → 退出非 0 + 报「缺迭代目录」（文案含「建迭代目录 / 显式 EV_ROOT 沙箱」两条合法路径指引）；`EV_ROOT` 显式时证据落指定面（`:322-332`、`:357`、`:359`、`:433`、`:1056-1057`）。验证：2.2 三用例转绿，`bash deploy/tests/entry-contract.test.sh` 全绿——本地 pass=179 fail=0 skip=7（(6)/(6d-b) 簇组段目标机 qualify 复验）
- [x] 3.2 实现 runs 留档闭集：`:422` 白名单移除 `suites.log`（保留 `rc.txt` / `suites.rc`）、`:445` 归档循环移除 `checks/*.log`。验证：2.3 用例转绿——(11-g) 离线转绿
- [x] 3.3 实现 `skills/_shared/worktree_merge_check.py` 证据根收窄：删根面证据根（`:842`）、`_feature_label` 简化（`:928-930`）、候选说明与报错文案更新（`:7`、`:294`、`:834`、`:890`、`:953`、`:1060`）。验证：2.4 用例转绿，`python -m pytest skills/_shared/tests -q` 全绿——397 passed（含 2.4 两新用例转绿）

## 4. 规范与表述面修订（文档）

- [x] 4.1 修订 `norms/AGENTS-test.md`：:90/:114/:123 三类落点改两类、:125 门禁寻址并集改迭代内单路径、:192 删回落收容产物形态；新增「非迭代执行单元证据面 = `EV_ROOT` 显式临时面（不入库、不常驻、轮次即弃），[禁止] 向 `dev-notes/` 持久落证据」条款与 runs 留档闭集（:120 runs 行括注）。验证：`python skills/_shared/tests/check_norms.py .` errors 0；条款与 3.1/3.3 实现口径逐条一致
- [x] 4.2 修订 `norms/AGENTS-docs.md` §1.8：:120 层图、:139 顶层分类学、:146 非迭代产物删回落子句、:152 补「2026-11-13 回落收容退役」史实句（含 rebind 批次归位去向）。验证：check_norms.py errors 0；grep §1.8 无回落收容规则表述残留（:152 史实句除外）
- [x] 4.3 修订 `norms/agents-defaults.yaml` layout.dev_notes：删 `:162` 回落收容行。验证：check_norms.py 布局一致性检查通过
- [x] 4.4 修订声明面：`openspec/config.yaml` context 删「与根 test-reports/（回落收容…）」子句；`dev-notes/README.md` 删 `:15` 回落收容分类学行与 `:63` 回落落点行。验证：与 §1.8 修订后口径逐条一致
- [x] 4.5 同步 docs 与 skill 随包：`docs/architecture/contracts/evidence.md:24`、`skills/and-feature-qualify/SKILL.md:66`、`skills/and-feature-qualify/references/verify-standards.md:124`、`skills/and-feature-admit/references/integration-standards.md:38`、`skills/_shared/references/gate-rubric.md:13`、`skills/_shared/references/evidence-contract.md:48`、`skills/_shared/references/report-contract.md:82`、`skills/and-env-ready/references/readiness-standards.md:134`。验证：`python skills/_shared/tests/check_skill_contracts.py .` 0 命中；grep 全库「回落收容」仅剩归档 change 与史实引用
- [x] 4.6 同步模板五处：`skills/_shared/templates/qualify-report.md:3`、`test-report.md:10-12`、`integration-report.md:35`、`reports/test.md:36`、`reports/qualify.md:44` 改迭代内口径。验证：grep 模板目录无根 `dev-notes/test-reports/` 路径

## 5. 存量迁移（规范与实现落地后执行）

- [x] 5.1 归位根批次历史原件：`git mv dev-notes/test-reports/rebind-andops-machine-101-temp/runs/`（14 件 / 5 个轮次目录）→ `dev-notes/feature/2026.11.08-rebind-andops-machine-101-temp/test-reports/runs/`。验证：搬移前后文件数与字节数守恒核对通过，14 件逐件 MD5 一致，无同名碰撞
- [x] 5.2 清除无独立信息件：删根批次 `latest/` 9 件（先逐件记哈希对照表）、`master/` 152 个未跟踪日志、`add-deploy-domain` / `add-owner-gate-for-environment-destructive-ops` / `add-worktree-audit-skill` / `fix-anchor-line-pairing` 4 批次 7 个未跟踪日志。验证：对照表留痕；`dev-notes/test-reports/` 目录消失；`git status` 无该路径残留
- [x] 5.3 迁移留痕：映射清单（逐件来源 / 去向 / 哈希）与守恒记录落执行迭代 `test-reports/`（沿用 `2026.11.08-converge-dev-notes-strata` 的 `iter-migrate-map.tsv` 先例）。验证：清单文件存在且覆盖迁移全量对象

## 6. 全量守卫（集成检查）

- [x] 6.1 全量守卫四项：`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_skill_contracts.py .`、`python -m pytest skills/_shared/tests -q`、`bash deploy/tests/entry-contract.test.sh`。验证：四项退出码 0，输出留痕执行迭代 `test-reports/`——errors 0 / 0 命中 / 397 passed / pass=179 fail=0 skip=7，留痕 `guard-run-20261114.log`
