# Tasks

> 文档影响：`deploy/project.yaml`、`.dsh/machines/{101,115}.env`、`docs/roadmap.md` §7.1；技术方案层缺位已在 design 语境显式标注（`docs/technical/` 无机器域测试夹具 topic）。
> 本迭代为双 change：本文件任务 0.1 建立的迭代三件套覆盖 `fix-declaration-residue` 与 `enforce-admit-merge-form` 两个 change。

## 0. 迭代开工

- [x] 0.1 建 `dev-notes/feature/2026.11.11-fix-residue-and-merge-form/`：`README.md` 页脚 `**批次**：2026.11.11` + `**change 清单**：fix-declaration-residue, enforce-admit-merge-form` + `**内容面**：code`；三件套 `requirements.md` / `design.md` / `test-plan.md` 覆盖两个 change。验证：`python skills/_shared/worktree_merge_check.py --dir . --branch feature/fix-residue-and-merge-form` 的 `iteration_binding` 与 `docs_triad` 结构判 `ok`（证据层缺失可记账）。

## 1. registry-ui：机器声明面按解析

- [x] 1.1 目标机复现红灯：`.dsh` 面下 `bash skills/and-machine-manage/tests/registry-ui-surface.test.sh` FAIL（红因 = `${ROOT}/.opencode/machines` 悬空），输出存档到迭代 `test-reports/baseline/`。验证：FAIL 文本含「未解析到机器声明面」。
- [x] 1.2 改测试：source `skills/_shared/declaration_root.sh`，`MACHINES_DIR` 默认取 `${ROOT}/<ad_declaration_root 结果>/machines`；`AM_RUI_MACHINES` 覆盖口保留，解析失败显式 FAIL。验证：目标机同一命令转绿；`AM_RUI_MACHINES=<临时目录>` 覆盖仍生效。
- [x] 1.3 测试头注释与失败文案改「声明面根 / machines」。验证：`rg '\.opencode/machines' skills/and-machine-manage/tests/registry-ui-surface.test.sh` 0 命中。

## 2. owner-gate：真实仓读面与 off 夹具同面

- [x] 2.1 目标机复现：`bash skills/and-machine-manage/tests/owner-gate.test.sh` 在 `.dsh` 面下读 `${REPO}/.opencode/machines/101.env` 悬空（或空文件致断言失真），红因存档。验证：FAIL / 空 env 现象可复述。
- [x] 2.2 改测试：`host="$(am_host_dir "${REPO}")"`；真实仓读 `${REPO}/${host}/machines/101.env`，`OFFROOT` 的 `andops.yaml` 与 `machines/` 同面构造。验证：目标机同命令 0 fail，off 直行断言仍 PASS。
- [x] 2.3 `observe-readonly.test.sh` 失败提示改「声明面根 / machines/<名>.env」。验证：`rg '\.opencode/machines' skills/and-machine-manage/tests/observe-readonly.test.sh` 0 命中。

## 3. 过期文案与判定表

- [x] 3.1 `deploy/project.yaml:5` 头注改「宿主声明面（`.opencode/` 或 `.dsh/`）的 `machines/<machine>.env`；本仓示例 `.dsh/`」。验证：注释不再把 `.opencode` 写成唯一面。
- [x] 3.2 `.dsh/machines/{101,115}.env:2` 改 `.dsh/machines/active`。验证：`rg '\.opencode/machines' .dsh/machines/*.env` 0 命中。
- [x] 3.3 判定表逐行对齐现状（缺陷 / 文案 / 合法兼容三类），三处自包含夹具的理由留痕。验证：表内路径全部存在；`rg 'ROOT}/\.opencode/machines|REPO}/\.opencode/machines' skills/*/tests` 0 命中。
- [x] 3.4 `docs/roadmap.md` §7.1 F-19 行改 `已派发(fix-declaration-residue)`，去向同名。验证：状态在闭集内，表结构不变。

## 4. 集成验证

- [x] 4.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/` 技能副本。验证：输出「0 处不一致」。
- [x] 4.2 目标机 systest 全绿（28/28），重点 registry-ui / owner-gate / 三个自包含夹具套件无回归。验证：`summary.json` `status=pass` 且套件计数齐全。
- [x] 4.3 守卫三件套 `check_norms.py .` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 退出 0。验证：三条命令逐条 rc=0。

## Workflow follow-up

- 合入 master 后由 `and-feature-admit` 归档本 change，并在收口报告中引用判定表作为 F-19 关闭证据。
- F-19 的 systest 绿与在飞 `close-async-evidence` 的真机轮排开时段（不并发占同一目标机）。
