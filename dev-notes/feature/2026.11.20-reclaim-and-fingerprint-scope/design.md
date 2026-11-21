# 迭代技术方案：reclaim-and-fingerprint-scope

- 分支：feature/reclaim-and-fingerprint-scope
- 批次：2026.11.20

## 背景与约束

- 本迭代原承载三条工作项（F-93 + F-79 合一的 change、F-94、F-38），台账承接 `承接: 2026.11.20-reclaim-and-fingerprint-scope/...`（master 提交 `3d03c544` 已推送）。
- 一棵树承载多个 change 与 `norms/AGENTS-openspec.md` §六「`create_worktree` 传 change 名」互斥（已登记 F-115），本轮按批次派发标准落地；2026-11-21 撤出指纹排除面 change 后，本迭代承载 3 个 change。
- 指纹排除面由共享引擎 `skills/_shared/worktree_merge_check.py` 承担，判据正文在 `norms/AGENTS-test.md` §3.2；删除判据正文在 `skills/_shared/references/safety-redlines.md` §二 / §三。
- F-38 的通道判据已闭合（`2c7c9ac5` / `bd52e66c`），本轮只执行与取证，不改判据。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 排除面按路径段扩展（`changes` / `lifecycle.json`），不按文件名排 `design.md` 等 | 按文件名会误排迭代三件套的 `design.md`，与 `faf43de` 冲突 | 前缀黑名单 → 否决：引入第二套匹配语义 |
| D2 | 规范向实现对齐（`docs/` / `articles/` 不计入） | F-27 已落地 + 测试断言冻结 + 交付内容非被测对象 | 把 docs 计入 → 否决：收口回填文档会使 T2 证据失效 |
| D3 | 会话删除动作下沉 tidy，授权改批量清单 + 一次 | 归档与删除同轮收敛，省一轮 discard | 保持 discard 专有 → 否决：22 条积压与终态不可达 |
| D4 | `blocked-host` 记因 + 下一轮自动复查一次 | 运行中的会话结束时间不可判定 | 轮询到成功 / 永久丢弃 → 否决：空转 / 静默丢对象 |
| D5 | F-38 只演练 + 授权回收，不动判据 | 判据已闭合，缺的是关闭依据 | 顺手改判据 → 否决：无实测缺口支撑 |
| D6 | **撤出指纹排除面改动**（回退三处 + 删 change + 台账回池），本批不实现 scheme 修复 | 改排除面的 change 在旧口径下恒被判证据过期（自指），且合并后证据本就失效；修复需改证据 schema + 比较语义 + bootstrap，属独立一轮 | 当场实现 scheme → 否决：范围爆炸且仍撞同一自指，拖住两个无关 change |

## 关键取舍

- 排 `changes` 段的代价：任何名为 `changes` 的目录都会退出指纹树。仓内仅 `openspec/changes/` 一处，已核；该约束写进引擎注释。
- tidy 获得不可恢复动作权限：以「已归档 + 代码工作已入 git + 批清单一次授权 + 逐条 dry_run + 逐条复验」五重兜底，未入 git 者降逐对象授权；代价是 tidy 的操作成本与授权复杂度上升。
- F-38 的 change 不含代码改动：交付物是演练报告与台账关闭依据，代价是该 change 的「实现」形态偏薄，需在准出报告写明其证据由报告承担。
- 撤出指纹排除面：放弃本轮「排除活跃 change 工件与 C 表」的收益，换回本批可准入；F-93 / F-79 回池，下一轮须先落 scheme 修复再重提。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 继承 `skills/_shared` 与 `skills/` 的目标项目（myagent / myllm-example 等） | ① 指纹排除面变化 → 既有证据判 `stale`，下一轮准出重取；② tidy 可删已归档会话 | 是（② 行为变化；① 只影响证据有效性） | 由下游项目自建，本仓不建 |

**最后更新**：2026-11-21
**版本**：0.2
