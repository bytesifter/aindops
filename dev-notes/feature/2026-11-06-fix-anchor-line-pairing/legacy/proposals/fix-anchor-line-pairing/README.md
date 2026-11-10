# 迭代技术方案：fix-anchor-line-pairing（决策摘要）

迭代 `fix-anchor-line-pairing` 的技术方案总览。完整推演见落地层 `openspec/changes/fix-anchor-line-pairing/design.md`（D1 至 D5），本文件为迭代层权威摘要；两层冲突时以迭代层为准。

## 决策摘要

| 决策 | 内容 | 关联需求 |
|------|------|---------|
| D1 边界认领语义 | 行内任意路径类 token 终止前一 norm 引用的认领；锚点的认领者 = 与锚点之间无其他路径 token 的最近 norm 引用；无认领者跳过校验（锚归属非 norms 路径，不属判据⑤范围）。效果：复合行中 norms 锚照常校验、references 锚不再被误绑 | R-1 |
| D2 提取配对纯函数 | 新增 `pair_anchor_refs(line)` 纯函数返回 `[(认领 norm 引用 \| None, 锚原文)]`，`check_norm_refs` 改为消费其结果并保留行走 / 读树 / 基准声明检查职责。备选「函数内直接改」被否——扫真实树的函数无法喂合成行，回归用例退化且与树内容耦合 | R-2 |
| D3 路径 token 保守正则 | 匹配「含 `/` 且末段带已知扩展名（md\|py\|sh\|yaml\|yml\|json\|toml\|txt\|env）」的路径样 token，且与 norm 引用重叠者归 norm（不构成边界）；普通代码段不构成边界。漏判方向安全（维持旧行为，不产生漏报）；备选「任意内联码段即边界」过松、「仅 `.md` 路径」漏 `.py` / `.sh`，均否 | R-1 |
| D4 真阳性与既有语义保留 | 锚真缺失的检出能力不变；`AGENTS-x.md` 占位符跳过、「引用基准」声明检查、引用不可解析 hit 全部保留；**master 现行树扫描结果零变化**作为回归锁（拆行后无复合行，配对结果应逐行一致） | R-3 |
| D5 三方案先于取证 | 本迭代三方案（requirements / proposals / test-plans）作为实施任务先于任何取证落盘，全部非证据文件（含装配面回写）提交完毕、`git status` 干净后才取证——指纹计入三方案与源码（wire-plan-stance-assembly D1 终态 A）；rebind 与 runner-go 两轮均踩过「取证后材料变更 → 证据 stale → 重跑」的坑，本迭代以任务排序消除 | R-4 |

## 实施约束

- 校验面零扩面：`references/*.md` 锚不纳入校验（全树 52 行新校验面属潜在后续迭代，裁决 2026-11-06 边界法）；判据⑤ / `verification-pipeline.md` / norms 文本一律不动。
- TDD 配对：回归测试先红（纯函数未实现）后绿（实现转绿），既有 10 用例零回归；本地 pytest 为 §四.2 规定载体，正式分层证据归 qualify @ 115 入口。
- 改动命中 `skills/` → `local_copy_sync.py` 镜像同步后再提交（测试的 skill = 本轮改的 skill）；装配副本与源树 SHA256 逐文件比对一致。
- 独立小分支（自 master `21f26f3` 分叉），与 runner-go 堆叠重生互不阻塞、互不人质（堆叠分支未动检查器，同步主干即自愈其 unit RED）。
