# 迭代技术方案：refine-ledger-typology

- 分支：feature/refine-ledger-typology
- 批次：2026.12.08

## 背景与约束

- 判据原为 §二 四句散文（「跨迭代多阶段」不可判定），判型靠人临场解释：路线图级事项（D-23 / D-28）误挂 D 册、M 册空转、retype 通道未跑。
- 四册投影是 `ledger.py render` 的只读产物，`closeout_eligibility` 按路径禁止 `dev-notes/{issues,backlog,milestones}.md` 经 feature 分支承载；`doc_header` 是引擎内嵌常量（`test_ledger_doc_header.py` 禁 skill 名守卫在位）。
- 「里程表 / roadmap」为退役历史词（add-workitem-roadmap-model 因 retired-names 约束改名里程碑），复名撞退役名台账。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 判据单源落 ledger-standards §二；册头只留「一句摘要 + §二指针」 | 判型是登记 skill 操作判据（§六.8 Q1 归随包标准）；册头复述正文会造成「规则住引擎」的双源漂移 | 判据进 norms/flow 否决——评分跨项目通用才进 norms，判型是台账机制私语；册头移出投影否决——churn 更大且产生第二权威 |
| D2 | 判型问序 T→F→M→D 能力轴三分（F 坏了拉回 / M 建新换形 M1+M2 / D 既有增改兜底），容量 / token / 条数显式排除 | 用户裁决的分界轴（「没有 / 换形态 vs 现有 / 增量」）；可判定且七条先例全咬合 | 枚举式「系统建设」标签否决（不新增第五分类）；裁决门结构判据否决（征兆代本质） |
| D2.1 | T2 精确化「交付形态未定 → T」+ 三条保护闸 | 消除问序（T 最先）与实践（F-12 / F-72 判 F）矛盾；摇摆项本就不该参与定级派发 | F + 暂缓原状否决（判型不诚实、闹钟靠人记）；纯逐条现裁否决（每轮重复争论） |
| D3 | M 行名保持「里程碑」+ glossary 命名史注记 | 复名撞退役名约束、零能力收益；glossary 注记一次解决「里程表」困惑 | 复名「路线图」否决（动 retired-names.yaml + 全量改语） |
| D4 | ledger.py 册头改写 + render 四册落 **master 侧独立提交**（`74c29e37`）；feature rebase 不承载 ledger.py / 投影 | deembed D2 先例：投影重渲染只能 master 侧发生；代码与投影同笔提交 master 每步保持 checker 绿 | feature 承载 + 合并后补渲染否决——合并后窗口期 master 必红、分支质检先红（全量套件实测复现） |
| D5 | 存量 retype 归收口轮顺手执行（四笔：D-23→M-23、D-03→M-03、F-12→T、F-72→T） | 登记动作不值得一个迭代；retype 可逆 | 另批派发否决 |

## 关键取舍

- 判据正文单源标准 → 代价 = 册头摘要句与标准正文需同步纪律（以 grep 对拍任务化兜住）。
- T2 保护闸接受「进 T 的缺陷证据失去评分列承载」→ 代价 = 证据与复议点写进任务文本（结构弱于 F 行），换取判型诚实与防 T 吞缺陷。
- 投影不经 feature 承载 → 代价 = ledger.py 改动必须 master 侧独立提交 + feature rebase（多一步流程），换取合并全程 checker 绿。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（四册投影与判据为治理线内部面；skill 标准随包分发无对外契约变更） | 否 | 无 |
