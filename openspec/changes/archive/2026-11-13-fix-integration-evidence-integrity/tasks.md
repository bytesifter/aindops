# Tasks

## 1. 测试先行（红）

- [x] 1.1 编写 checker 排除面单测：`skills/_shared/tests/test_worktree_merge_check.py` 增三用例——①仅改 `docs/**` 文件指纹不变；②仅改 `articles/**` 文件指纹不变；③改 `docs/**` 同时改代码文件指纹变；并保留回归断言「改 `test-plan.md`（三件套）指纹变」。验证：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q` 新用例先红（红因 = ① docs-only 变更指纹漂移，F-27 失配形态）
- [x] 1.2 核对契约测试对「master 模式显式 `EV_ROOT` 落点」的覆盖：grep `deploy/tests/entry-contract.test.sh` 中 `EV_ROOT` 相关断言；已覆盖则在本任务记录结论（不新增），未覆盖则补一条断言（显式 `EV_ROOT` + `--branch master` → 证据落 `EV_ROOT` 且不新造 `governance/<时刻>` 目录）。验证：核对结论或新断言先红留痕
  > **结论**：未覆盖（套件无任何 EV_ROOT 断言，master 模式零覆盖）→ 新增离线组 **(14) 证据根钉目录** 六断言（AM_LIB_ONLY 直测 `evidence_root`）。实测全套 `pass=171 fail=4 skip=7`：(14-a)~(14-d) 红（现行实现忽略环境 `EV_ROOT`——`verb_test` 无条件覆盖，:1059），(14-e)/(14-f) 绿（fallback 语义不破）。另发现：F-27 半 (a) 除 skill 契约外**需入口支持环境值优先**（design D2 机制修正：环境值优先进 `evidence_root`，`verb_test` 零改动）。

## 2. 实现同步（绿）

- [x] 2.1 实现 `skills/_shared/worktree_merge_check.py` 排除面扩：`FINGERPRINT_EXCLUDES` 增 `docs` / `articles`，注释补判据（非被验证对象；considered-deferred 清单记 `openspec/changes/` 活跃目录与台账单文件）。验证：1.1 用例转绿，`python -m pytest skills/_shared/tests -q` 全绿（391 passed，既有用例零依赖旧清单）
- [x] 2.2（条件，随 1.2 结论）入口侧微调使新断言转绿；无新断言则本任务记录「已覆盖，零改动」。验证：1.2 状态闭环，契约测试本地可跑段全绿
  > **实现**：`deploy.sh` `evidence_root` 增环境值优先——双段显式完全采用（跳过迭代解析，钉目录即显式声明证据面）；缺省段按分支形态推导补齐；全缺省 fallback 语义不变。实测契约套件 `pass=175 fail=0 skip=7`（(14) 六断言全绿，`bash -n` 通过）。

## 3. 规范与契约同步（文档）

- [x] 3.1 修订 `skills/and-feature-admit/references/integration-standards.md`：T2 集成验证程序增 [必须]「一轮 T2 全部层验证经同一显式 `EV_ROOT`（本轮档案袋 `evidence/` 目录）驱动，[禁止] 逐层各自解析证据根」；§八证据落点句（`:159`）补「一轮 admit 一个档案袋目录」口径。验证：`python skills/_shared/tests/check_skill_contracts.py` 0 命中；与 2.2 入口行为口径一致
- [x] 3.2 修订 `norms/AGENTS-test.md` §3.2：master 证据语义句（:114 档案袋子句）补「一轮 admit 一个档案袋目录（T2 经显式 `EV_ROOT` 固定）」。验证：`python skills/_shared/tests/check_norms.py .` errors 0
- [x] 3.3 修订 `deploy/deploy.sh` `evidence_root` master 分支注释（`:327-330`）：补「按调用时刻现造 = 独立取证轮；admit T2 须经显式 `EV_ROOT` 钉住本轮目录（见 integration-standards）」。验证：`bash -n deploy/deploy.sh` 通过；行为零变化（契约测试全绿佐证）

## 4. 全量守卫（集成检查）

- [x] 4.1 全量守卫：`python -m pytest skills/_shared/tests -q`、`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_skill_contracts.py`、`bash deploy/tests/entry-contract.test.sh`（本地可跑段）。验证：退出码 0 / 全绿，输出留痕（执行迭代目录建好后归档）
  > **实测（2026-11-13）**：四项退出码全 0——pytest 391 passed / check_norms errors 0 warnings 0 / 契约守卫 0 命中 / entry-contract pass=175 fail=0 skip=7；输出留痕 `dev-notes/feature/2026.11.13-fix-integration-evidence-integrity/test-reports/guards/`（四份 .log）。
