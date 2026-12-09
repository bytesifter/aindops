# Tasks

## 1. 断言面勘察（改册头前置）

- [x] 1.1 通读 `test_ledger_doc_header.py` / `check_milestone_ledger.py` / `check_demand_backlog.py` / `check_issue_ledger.py` 对 `doc_header` 与册结构的断言面，产出「改动会踩的断言清单」（四册头逐条核对）；验证：清单覆盖四册 `doc_header` 每处改动点且无遗漏断言项（结论已记入 design D4：唯一守卫 = 禁 skill 名/旧名 token，册头用泛称；四册 md 禁经 feature 承载 → 本地 render 验证 + 收口轮 retype 同笔落库）

## 2. 判据标准重写（ledger-standards §二）

- [ ] 2.1 §二 四类型判据可操作化：能力轴判据（F 坏了拉回 / D 既有增改 / M 建新换形——M1 从无到有、M2 改换形态产生新长生命周期运行对象）+ 判定顺序（T→F→M→D）+ 典型征兆佐证（裁决前置 / 后阶段依赖前产物，非判据）+ 排除句（体量 / token / 条数不判型）+ 边界案例裁决记录（先例：D-23→M（M2 脚本→常驻服务）、D-28→M 子项、D-03→M（M1 发布环从无到有）、D-30→D、D-35→D、D-41→D、F-170→F；反例锚：converge-ledger-delivery-chain 一批 6 change = D 批非 M）；验证：判据全为可判定句式、每条带先例指针，§八「M 行按阶段派发」判据核对无改动需求
- [ ] 2.2 §二 增 retype 清账规则：执行归属（标准合入后收口轮顺手）、对象闭集（未关闭行）、D-27 遗留「待重定类型」已清的记因；验证：条款含时机 / 对象 / 通道三要素，与 §十 retype 事件映射互指一致
- [ ] 2.3 `skills/aind-workitem-register/SKILL.md` description 判型口径同步（现写「判定 D/F 类型」漏 M/T）；验证：description 与 §二 四类型一致，grep 旧口径 0 命中

## 3. 引擎册头同步

- [x] 3.1 `ledger.py` 四册 `doc_header` 判型分工句改「一句摘要 + 判据见 ledger-standards §二」指针形态，M 册定位句强化「路线图层级」；验证：`test_ledger_doc_header.py` 绿（禁 skill 名守卫）（实际改动 D/M/T 三处——F 册头本无判型句）
- [x] 3.2 本地验证 render 产出（不提交投影——`closeout_eligibility` 按路径阻断四册 md 经 feature 承载）：render 后 grep 四册头为新形态且无判据正文复述，`test_ledger_doc_header` + 三 checker 绿，随后还原 dev-notes 工作区；验证：本地 render diff 仅册头段、还原后 `git status --porcelain dev-notes` 为空（正式刷新随收口轮 retype append 同笔落库，见 follow-up）

## 4. 副本同步与命名史注记

- [ ] 4.1 `.dsh/skills/` 装配副本同步（ledger-standards.md / SKILL.md / 涉改文件按 3.1 清单）；验证：正本副本 grep 对拍零漂移
- [ ] 4.2 `norms/core/AGENTS-glossary.md` 增「里程碑（M 册）」条目：指针 milestones.md + ledger-standards §二，命名史一句（历史词「里程表 / roadmap」，add-workitem-roadmap-model 因退役名约束改名）；验证：条目符合 glossary 指针式体例、可解析到权威文件

## 5. 集成验证

- [ ] 5.1 收口套件全绿（`skills/_shared/tests` 全量 python 套件）；验证：rc=0

## Workflow follow-up

- （人工门，apply 前）M 定位词裁决确认：保持「里程碑」+ glossary 注记（design D3），如用户选复名则回改 3.1 / 4.2。
- qualify 准出（迭代三件套、分层测试证据）→ admit 合入归档。
- 收口轮顺手执行存量 retype（master 侧 append、独立提交）：D-23→M-23（子项 D-28，阶段草案三段：裁决与骨架 / 长动作异步面 / 契约迁移）、D-03→M-03（子项 D-04 / D-05，保持暂缓与复议点）；append 的「提交前先重渲染」自带四册头新形态同笔落库（§9.1.2）→ `precommit` 对拍绿。
- retype 后 `dispatch-plan` 复跑，断言 M 行按「阶段」出候选、路线图视图生效。
