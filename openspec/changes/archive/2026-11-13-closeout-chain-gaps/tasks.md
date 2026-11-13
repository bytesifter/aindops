# Tasks

> 七条缺口按依赖顺序分组，每组独立可交付；#1 与 #7 先做（一条堵通路、一条止膨胀）。

## 0. 基线

- [x] 0.1 记录修复前基线：`python -m pytest skills/_shared/tests -q`、`python skills/_shared/worktree_merge_check.py --dir <master worktree> --branch feature/<x>` 输出存档（证明 #1 的 `carried: []`）；验证：两份输出进迭代目录 `test-reports/baseline/`

## 1. #1 门禁按 ref 评估

- [x] 1.1 写用例：`changed_paths(base, ref)` 对 `ref != HEAD` 只取 `diff(base...ref)`、对 `ref == HEAD` 才并入 `git status`；`code_fingerprint(dir, ref)` 按 ref 取树指纹；验证 `pytest -q -k ref_paths`
- [x] 1.2 实现 `wbc.changed_paths(dir, base, ref)` 与 `code_fingerprint(dirpath, ref)`；验证 1.1 转绿
- [x] 1.3 给 `judge` / CLI 增 `--ref`（缺省 `HEAD`），迭代发现与证据指纹全部改走 ref；验证 `pytest -q test_worktree_merge_check.py` 全绿且旧用例不回归
- [x] 1.4 在 master worktree 上以 `--ref feature/<分支>` 重跑门禁，`carried` / `iterations` / `docs_triad` 不再为空；验证：real-run 输出进报告
- [x] 1.5 更新 `and-feature-admit` / `and-feature-qualify` 标准：quailfy 传 `HEAD`、admit 传 `feature/<迭代>`；验证 `check_skill_contracts.py` 0 命中

## 2. #7 分支台账与回收

- [x] 2.1 写用例：台账分类函数（A 已并入 / B 有现场 / C 孤儿）与 SHA 字段；验证 `pytest -q -k ledger`
- [x] 2.2 实现只读台账（`git branch` / `worktree list` / 合并判定 `merge-base --is-ancestor`）；先对当前仓出报告：`origin/feature/*` 113 条的 A/B/C 分布；验证 `--json` 输出含每条 SHA
- [x] 2.3 `and-feature-admit` 增「合并后删本次远端分支（`push --delete`）+ SHA 记入收口报告」义务；验证 `check_skill_contracts.py` 0 命中
- [x] 2.4 `and-feature-discard` 候选来源改为台账 C 类（不再从现场报告反推）；验证标准互引一致

## 3. #5 异步接线

- [x] 3.1 两个收口 skill 的长动作（`build` / `up` / `warm` / 长 `test`）改为 `--async` + `wait --job`，并按 `AGENTS-deploy.md` §长动作义务转述 stage；验证 `check_skill_contracts.py` 0 命中，且 skill 内无同步长动作调用

## 4. #2/#3 内容面路由

- [x] 4.1 `AGENTS-docs.md` §1.8 增 `**内容面**` 页脚字段（`code|article|norm|design|mixed`）与"与 `**形态**` 正交"说明；验证 `check_norms.py .` errors 0
- [x] 4.2 两个收口 skill 增内容面编排义务（article→`and-article-validate`、norm→`and-norm-audit`、design→`and-design-audit`、mixed 逐个）；验证 `check_skill_contracts.py` 0 命中
- [x] 4.3 报告模板增「内容面审计」小节（结论 + 引用审计报告路径）；验证模板声明检查通过

## 5. #4 本地载体正名

- [x] 5.1 `AGENTS-deploy.md` §10.1 与 `AGENTS-test.md` §3.2 增 `carrier: local` 语义与适用边界（环境无关层；环境相关层禁止）；验证 `check_norms.py .` errors 0
- [x] 5.2 入口 `deploy.sh test --layer` 支持 `carrier: local` 派发（同构 `summary.json` + 指纹）；验证本地派发一次并比对指纹
- [x] 5.3 `deploy/project.yaml` 两单位 carrier 声明与历史证据对齐（按实际载体改或补说明）；验证门禁证据寻址不变

## 6. #6 skill 类型表

- [x] 6.1 `AGENTS-skill.md` 增「流程类 / 能力类 / 入口层」判据与禁止项（D5 表）；验证 `check_norms.py .` errors 0
- [x] 6.2 对 14 个 `and-*` 逐个标注类型，输出归类表（含 `and-env-tidy` 拆「盘点/处置」、`and-machine-manage` 三模式标子能力）；验证归类表覆盖 14/14
- [x] 6.3 按归类结果调整越界描述（流程类删去能力细节、能力类删去放行语）；验证 `check_skill_contracts.py` 0 命中

## 7. 收尾

- [x] 7.1 全量验证：`pytest skills/_shared/tests -q` 全绿 + 守卫四件套全绿 + `check_norms.py .` errors 0
- [x] 7.2 本迭代页脚 `**内容面**：code` 并重跑门禁（`--profile delivery`），结构判定通过（证据缺失待部署后补齐）
