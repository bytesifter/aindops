# Tasks

## 1. 就绪面判据与位置态（check.sh）

- [x] 1.1 编写测试：新增 `skills/_shared/tests/test_readiness_m0.py`，用临时 fixture 仓库驱动 `check.sh --json`，覆盖三态——①入口产出合法 JSON 且退出 0 → M0 PASS；②产出合法 JSON 但退出非 0 → M0 FAIL（环境未就绪）；③入口未产出 JSON（stderr 为加载期错误）→ M0 SKIP（位置态）且 reason 含 stderr 末行与引导。验证：`python -m pytest skills/_shared/tests/test_readiness_m0.py`（先红：现实现第③条判为 FAIL）
- [x] 1.2 实现代码：改 `skills/and-readiness/scripts/checks/check.sh` 的机器面（M0）分流——「有合法 JSON → 按入口退出码判绿 / 红，措辞明确为『环境就绪（含应用 / 镜像）』；无合法 JSON → SKIP（位置态）+ 引导」，去掉「非零即机器未就绪」的统一写法。验证：`python -m pytest skills/_shared/tests/test_readiness_m0.py` 转绿
- [x] 1.3 回归项目实现面独立判定：fixture 令入口 `--help` 正常而 `check --json` 无 JSON，断言项目实现面（I0）仍 PASS、机器面（M0）判 SKIP（位置态不外溢）。验证：该断言在 `test_readiness_m0.py` 中通过

## 2. 就绪面标准与 skill 文档同步

- [x] 2.1 更新文档 `skills/and-readiness/references/readiness-standards.md`：§二 机器面行绿 / 红判据改为「入口 `check --json` 退出 0 / 非 0，语义 = 环境就绪（含应用 / 镜像）」，并新增「执行机非目标机 → 跳过（位置态）」口径；§五 措辞对齐。验证：与 `design.md` 决策 1 / 2 逐条比对一致
- [x] 2.2 更新文档 `skills/and-readiness/SKILL.md`：作用对象表「机器」面描述与「需要做的事 / 停止」段同步为环境就绪 + 位置态。验证：与 spec delta 及 `readiness-standards.md` 逐条比对一致
- [x] 2.3 刷新运行期副本：在仓库根运行 `and update` 刷新 `.opencode/skills/and-readiness/**`。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出 0（0 处不一致）

## 3. 规范 §七 就绪三态更新

- [x] 3.1 更新文档 `norms/AGENTS-deploy.md` §七：③ 触发条件改为「执行机非目标机（缺目标机工具链 / 凭据）；POSIX shell 不可得」，② 明确为「**目标机**缺凭据」，处置列不变；同步文末「最后更新 / 版本」。验证：`python skills/_shared/tests/check_norms.py .` 退出 0（引用 / 锚 / 元数据一致）
- [x] 3.2 核对规范变更的消费面影响：逐一比对收口 / 看管 skill 对 §七 的引用，确认触发条件变更不改变其处置语义（仍「记账 + 提示」）。验证：结论复核无引用点需连带改动（记入 change 说明）

## 4. 集成验证

- [x] 4.1 〔已废弃〕两端手测：目标机（被部署分支 worktree 内）M0 按环境就绪判定（未部署红 / 部署绿）；开发机（缺 `age`）M0 = SKIP + 位置原因（非 FAIL）。验证：记录两端 `check.sh --json` 的 M0 输出（目标机不可达时记「未执行」）——**废弃理由**：目标机侧「环境就绪红 / 绿」依赖 T3（多环境 `--env` 选择，另立 change）与目标机供给刷新，均超出本 change（本项目 `env: skip` 亦无可部署环境层）；开发机侧已实测记录（真实 myagent：`M0 = SKIP` 位置态、`I0 = PASS`）。留痕见 `dev-notes/test-reports/align-readiness-with-entry-local-model/`
- [x] 4.2 集成校验：`openspec validate align-readiness-with-entry-local-model` 通过，且 `python -m pytest skills/_shared/tests` 无新增失败
