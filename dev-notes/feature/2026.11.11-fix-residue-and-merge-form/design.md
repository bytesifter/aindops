# 迭代技术方案：2026.11.11-fix-residue-and-merge-form

- 分支：feature/fix-residue-and-merge-form
- 批次：2026.11.11

## 背景与约束

- 本仓装配面已是 `.dsh/`；在 `.dsh` 面检出里 `.opencode/` 不存在，任何把「当前项目面」写死为 `.opencode` 的测试都会悬空。
- 声明面解析已有单一权威：`skills/_shared/declaration_root.sh` 的 `ad_declaration_root` 同时认两种面、并存时 fail-closed；`common.sh` 的 `am_host_dir` 是其薄封装。缺的是调用方。
- 三个自包含夹具（`read-face-contract` / `check-host-baseline` / `check-ingress-probe`）在 `mktemp` 仓内自建 `.opencode/` 面，是测试输入，不是本仓执行面。
- 准入合并形态目前只有 `--no-ff` 义务文本（`integration-standards.md:60`），无机械断言；门禁 `judge()` 是合并前内容判定，不持有 master 历史；报告合并结果列是 AI 自述。
- 可用 git 事实均为只读：`rev-list --parents`、`merge-base --is-ancestor`、`log --merges --format=%H %P`。
- 本迭代两个 change 共用三件套；e2e 不涉及（不碰 `deploy/` 与运行产物）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | F-19 两处功能点复用 `ad_declaration_root` / `am_host_dir` | 解析规则单一权威在 `declaration_root`（`base-definition.md` §六），复用即同源 | 测试内自写探测循环（两套规则必漂移）；按 manifest 猜宿主（manifest 是安装登记面，不是声明面） |
| D2 | F-19 只修依赖真实仓的解析点 + 过期文案；三处自包含夹具保留 | 测试输入 ≠ 执行面；保留 opencode 兼容覆盖；当前失败只有那两处 | 全仓替换 `.opencode`（误伤 `cli/` opencode 分发面，且不减少失败） |
| D3 | F-05 判定器独立成 `worktree_merge_form.py`，不扩 `judge()` | 输入目录、时机、语义都不同（feature 侧合并前内容 vs master 侧合并后形态）；`reverify` 契约已被消费 | 扩门禁引擎（需注入 master 历史输入，污染内容判定单一职责） |
| D4 | 两模式六状态、退出码 `0/1/2`，不可判不当作通过 | precheck 抓「已入主干无合并提交」，postmerge 抓「本次合并没有合并提交」；两态都覆盖 F-05 现场 | 只判祖先（分不清真 --no-ff 与 FF / 单提交，F-05 两者都是祖先） |
| D5 | 双 change / 一个迭代 / 一个工作树 | 新模型允许一条分支承载多个 change（迭代清单声明）；文件面不相交；一轮回归覆盖两条 | 拆两个迭代（同目标机回归跑两遍）；合成一条 change（两套验收混在一起，roadmap 两行去向失真） |
| D6 | 形态事实只写报告（merge_sha + verdict），不新增 JSON 证据文件 | 判定可复跑（git 三件事实）；避免第二份需要保鲜的产物 | 落 `evidence/merge-form/*.json`（增加归档与保鲜负担，收益仅「留了个文件」） |

## 关键取舍

- 选「不清光 `.opencode`」，放弃「迁面后仓库只留一种面」的洁癖：代价是两种面的引用仍在（夹具 / 分发 / 忽略规则），收益是 opencode 宿主兼容覆盖不丢。
- 选「历史绕过只报告不回改」，放弃「一次修净历史」：重写 master 历史不可接受；本迭代只保证下一次可判、可停。
- 选「判定器只报事实、`reset --hard` 交人」，放弃「自动回滚」：形态异常已产生合并提交，自动重置会掩盖现场；代价是恢复要人参与。
- 选「同一迭代两条 change」，放弃「一条 change 包打」：代价是两份 proposal / design / tasks 的文书量；收益是 roadmap 两行各自指向同名 change，关闭证据互不混。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
