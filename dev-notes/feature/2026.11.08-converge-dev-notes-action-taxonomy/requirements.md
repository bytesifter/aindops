# 迭代需求：converge-dev-notes-action-taxonomy

- 分支：feature/converge-dev-notes-action-taxonomy
- 批次：2026.11.08

## 需求清单

- R-1 `dev-notes/` 顶层收敛为动作分类学：顶层只允许动作类目录（`feature/` `analysis/` `governance/` `host/` `test-reports/` `archive/`）与 `README.md`，每类动作一个目录、每次动作一个子目录，总账（类 → 唯一生产者）入 `dev-notes/README.md`
- R-2 迭代目录基路径改为 `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/`：门禁（`resolve_iteration` / `docs_triad` / 证据读点）、入口（`deploy.sh` 反查与证据落盘）、skill 文本、报告模板全读点同步；身份权威仍为迭代 `README.md` 页脚
- R-3 纯文档迭代豁免：迭代 `README.md` 页脚声明 `**形态**：纯文档` 且机械复核本轮 diff ⊆ 白名单（`docs/` `articles/` `dev-notes/`）后，豁免三件套与测试计划，`docs_triad` 判 `exempt`、G3 判 `not_applicable`；未声明或声明与实际不符一律从严阻断（fail-closed 不破）
- R-4 治理与分析动作子目录化：治理报告落 `governance/<YYYYmmdd-HHMMSS>/`、分析报告落 `analysis/<YYYYMMDD>-<主题>/`；「时间戳最新」定位语义等价改为最新目录名
- R-5 史前三树（`proposals|requirements|test-plans/`）归档至 `dev-notes/archive/`，`AGENTS-docs.md` §1.8 存量边界改口径；`FINGERPRINT_EXCLUDES` 随迁移更新
- R-6 存量迁移一次完成：6 个迭代目录进 `feature/`、三树进 `archive/`、analysis/governance 平文件入各自子目录；`test-reports/` 旧执行单元目录与 `host/` 原地不动
- R-7 全量验证闭环：引擎单测、入口契约测试全绿；活跃面旧路径检索清零；六迭代目录新基路径下 `docs_triad` 复测全 `ok`

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 分类学是本次全部布局改动的前提判据，总账决定其余读点的目标形态 |
| R-2 | P0 | 门禁与入口失联即阻断所有迭代收口，读点必须一次改齐 |
| R-3 | P0 | 门禁语义变更（exempt / not_applicable），声明与复核两道缺一即产生 fail-open 洞 |
| R-4 | P1 | 三个 skill 的报告落点与定位语义，错改会污染治理证据链 |
| R-5 | P1 | 存量边界口径与指纹排除更新，漏改会使门禁误扫或漏排 |
| R-6 | P1 | 迁移是机械操作但依赖 R-1/R-2 判据先行，原子合并无过渡态 |
| R-7 | P0 | 全部改动的收口证据，缺证即不得进入准出 |

## 判据摘要

- R-1：`ls dev-notes/` 仅含七个动作类条目与 README；`dev-notes/README.md` 含总账表且与 `AGENTS-docs.md` §1.8 互为指针
- R-2：`worktree_merge_check.py --branch <六分支>` 迭代解析全 `ok`；`bash deploy/tests/entry-contract.test.sh` 全绿；skill 文本内 `dev-notes/<YYYY` 旧布局 grep 0 残留
- R-3：新增单测三例全绿（未声明从严 / 声明且白名单内 → exempt + not_applicable / 声明但越界 → 阻断并列出违例路径）
- R-4：`governance/` 与 `analysis/` 目录 `ls` 无平级 `.md` 文件；discard/tidy/audit 落点 grep 无旧路径
- R-5：`dev-notes/archive/` 含三树兄弟结构；全仓检索三树旧路径在 norms/skills/deploy/docs 活跃面 0 残留
- R-6：`git status` 干净、迁移以 `git mv` 留 rename 记录；抽查 3 个迁移子目录内容完整
- R-7：`python -m pytest skills/_shared/tests/ -q` 与 `bash deploy/tests/entry-contract.test.sh` 退出码 0；检索输出留痕进本迭代验证材料

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
