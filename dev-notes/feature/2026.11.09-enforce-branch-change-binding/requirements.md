# 迭代需求：enforce-branch-change-binding

- 分支：feature/enforce-branch-change-binding
- 批次：2026.11.09

## 需求清单

- R-1 分支绑定基数机械判定：共享引擎 `judge()` 对当前 worktree 关联 change 集（命名 ∪ 三点 diff ∪ 工作树未提交 / 未跟踪）断言基数，> 1 即 fail-closed 且 reasons 逐字含「分支绑定违规（携带 N 个 change：<清单>）——fail-closed，拆分后重评」；基数 0 / 1 通过
- R-2 拦截左移：`and-feature-qualify` 与 `and-feature-admit` 的 [门禁] 区各含绑定基数判定条目；义务向前生效，两个在途分支预检无违规并留痕
- R-3 未合并原因可归类：集成标准 §三判据全集与 §八「未合并（原因）」枚举、收口报告模板原因枚举均含「分支绑定违规」，关键词与引擎 reasons 逐字一致
- R-4 声称对树核对（S3）：集成标准 §八 AI 门禁层语义检查项含「声称对树核对」——收口报告「承载 / 落地 / 已入 / 已合并」类声称写入时点对树核对；冻结报告与裁定书属历史快照 [禁止] 回改，更正走 T2 追加「更正」行
- R-5 norms 指针：`AGENTS-openspec.md` 绑定判定处含单句指针（绑定基数由合并门禁机械断言、堆叠分支属绑定违规），不复制判据正文

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 核心：确定性拦截取代「写了没人查」，验证成本低（纯函数判定 + pytest）且根因风险已实锤（12 文件补课链） |
| R-2 | P0 | 左移是本 change 核心收益；缺此条则拦截点仍只在 admit，qualify 侧不设防 |
| R-3 | P1 | 无原因枚举则「未合并（原因）」不可复现归类，AI 层对账回潮 |
| R-4 | P1 | 失真已实锤一次（20261105-195827）；语义面成本中等、收益是报告可信度 |
| R-5 | P1 | 立法与机械面的指针闭环；缺则 norms 与引擎脱钩 |

## 判据摘要

- R-1：pytest 用例——堆叠 fixture 输出 `branch_binding.status=violated`、`count=2`、reasons 逐字符合文案；1:1 输出 ok 基数 1；非 git 目录退化基数 0 ok；merge master 后关联集恒等自身（D4）
- R-2：两 SKILL.md [门禁] 区各含「分支绑定基数 ≤ 1」条目（grep + `check_skill_contracts.py` 0 命中）；两在途分支（`feature/converge-dev-notes-strata` / `feature/define-audience-faces-converge-templates`）以口径实测基数均为 1、无违规，留痕本迭代 README
- R-3：`integration-standards.md` §三含「分支绑定基数」判据项与定义段、§八枚举含「分支绑定违规」；`integration-report.md` 原因枚举含「分支绑定违规（堆叠分支）」；关键词与引擎 reasons 文案 grep 逐字比对一致
- R-4：`integration-standards.md` §八含「声称对树核对」条目（核对手段 `git cat-file -e` / 路径存在性 / `git log`；历史快照语义 + T2 追加更正行）；未新增任何检查器文件
- R-5：`AGENTS-openspec.md` 绑定判定处含单句指针；`check_norms.py` 0 findings（含锚解析与指针健康）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
