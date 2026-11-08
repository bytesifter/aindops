# 迭代技术方案:add-reclaim-reference-and-evidence

> 本文件是本仓迭代技术方案(迭代层权威,`norms/AGENTS-docs.md` §1.8);openspec change `add-reclaim-reference-and-evidence` 的 proposal.md / design.md / tasks.md 是其落地层加工件,本文件与之一致(决策沉淀)。判据正文唯一权威:`norms/AGENTS-deploy.md` §3.2,本文件 [禁止] 复制判据正文。
> 需求文档:`../requirements/add-reclaim-reference-and-evidence/README.md`(R-1-R-6)。
> 最后更新:2026-11-05

## 一、决策摘要

| 决策 | 内容 | 对应需求 |
|------|------|---------|
| D1 判据落点为专节 | 回收与清理判据集中新增 §3.2「回收与清理的判据(recycle / prune)」;§三 `recycle` / `prune` 条目、§四、§八 一律只留指针不回声(宪法 §六.7 主题单一权威) | R-1 / R-4 |
| D2 判定单位 digest | registry 只能按 manifest digest 删,删一个 digest 连带删掉指向它的全部 tag;结论出自事后可观测事实,[禁止] 以「请求已发出」「退出 0」「tag 无引用」作回收依据 | R-2 |
| D3 recycle 四步结构 | 运行态取目标(删 `ns` 前读,[禁止] HEAD / 派生反推)→ 引用快照(覆盖全部会发起拉取的负载声明、排除目标自身、取不到全停)→ digest 判据删除 → 四态报告且失败非零退出 | R-1 / R-3 / R-4 |
| D4 prune veto set | 候选由调用方显式指认,[禁止] 全集减保留集式 GC;保留集 ⊇ 引用快照 ∪ 镜像清单全集(构建 base + 运行期,与 §三 `check` / `warm` 同源)∪ 显式保留;buildkit 构建缓存划归机器域 | R-5 |
| D5 边界显式化 | 判据以**本机集群**为界;跨机共享 registry 前提不成立,登记为已命名缺口,[禁止] 声称「无引用」;§四 只登记 + 指针,不重复规则正文 | R-6 |
| D6 落地口径修正(实施期) | ① §四 缺口条收敛为「登记缺口 + 指针」(规则正文唯一在 §3.2);② §三 `recycle` 条目只留指针、不回声 §3.2 禁令(与 `prune` 对称)——均按宪法 §六.7,不改变验收标准 | R-1 / R-6 |

## 二、实现顺序

1. 规范 change 只改 `norms/AGENTS-deploy.md`(沿 `2026-10-24-add-derivation-migration-duty` 先例:规范 change 不改入口实现)。
2. 入口修复另立 change 承接:本仓 `deploy/deploy.sh` 的 `verb_recycle` 对齐实现为 change `align-recycle-entry-contract`;`myagent` / `mynewapi` 各仓自建 change(承接表见需求文档 §三)。
3. 元数据版本 3.9 → 4.0,`check_norms.py` / `check_skill_contracts.py` 全量重跑作门禁证据。

## 三、非目标

- 不新增确认闸门、不新增声明面字段(防闸门疲劳裁定,见需求文档 §四)。
- 不做镜像身份重构(§四「镜像 tag 绑定 rev」不动)、不加 owner 派生分量。
- 不规定 registry 查询方式、快照采集方式、报告输出格式(机制自由)。
