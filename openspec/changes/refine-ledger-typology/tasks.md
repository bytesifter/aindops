# Tasks

## 1. 断言面勘察（改册头前置）

- [x] 1.1 通读 `test_ledger_doc_header.py` / `check_milestone_ledger.py` / `check_demand_backlog.py` / `check_issue_ledger.py` 对 `doc_header` 与册结构的断言面，产出「改动会踩的断言清单」（四册头逐条核对）；验证：清单覆盖每处改动点且无遗漏断言项（结论记入 design D4：唯一守卫 = 禁 skill 名 / 旧名 token，册头用泛称；四册 md 禁经 feature 承载 → ledger.py 改写落 master 侧独立提交，deembed D2 先例序列）

## 2. 判据标准重写（ledger-standards §二）

- [x] 2.1 §二 四类型判据可操作化：能力轴判据（F 坏了拉回 / D 既有增改 / M 建新换形——M1 从无到有、M2 改换形态产生新长生命周期运行对象）+ 判定顺序（T→F→M→D）+ 典型征兆佐证（裁决前置 / 后阶段依赖前产物，非判据）+ 排除句（体量 / token / 条数不判型）+ 边界案例裁决记录（先例：D-23→M（M2 脚本→常驻服务）、D-28→M 子项、D-03→M（M1 发布环从无到有）、D-30→D、D-35→D、D-41→D、F-170→F；反例锚：converge-ledger-delivery-chain 一批 6 change = D 批非 M）+ T2 边界裁决（交付形态未定 → T，三条保护闸）+ 活先例 F-12 / F-72 → T；验证：判据全为可判定句式、每条带先例指针，§八「M 行按阶段派发」判据核对无改动需求
- [x] 2.2 §二 增 2.0.1 retype 清账规则：执行归属（标准合入后收口轮顺手）、对象闭集（未关闭行）、D-27 遗留「待重定类型」已清的记因、M 册命名史注记；首笔含 F-12→T、F-72→T；验证：条款含时机 / 对象 / 通道三要素，与 §十 retype 事件映射互指一致
- [x] 2.3 `skills/aind-workitem-register/SKILL.md` description 与义务句判型口径同步（旧写「判定 D/F 类型」漏 M/T）；验证：description 与 §二 四类型一致，grep 旧口径「D/F」0 命中
- [x] 2.4 §二 T2 边界裁决落文（T2 精确化为「交付形态未定」+ 三条保护闸）+ 先例表追加 F-12 / F-72 → T 活案例 + §2.0.1 首笔扩为四笔；验证：条款可判定句式、先例指针可解析、`.dsh` 副本 SHA256 对拍同（提交 `d3a76686`）

## 3. 引擎册头同步（master 侧独立提交，deembed D2 先例序列）

- [x] 3.1 `ledger.py` 三册 `doc_header`（D/M/T；F 册头本无判型句）改「一句摘要 + 判据见 ledger-standards §二」指针形态，M 册定位句保持「路线图层级」；与 `.dsh` 镜像、`render` 四册投影同一次 **master 侧独立提交** `74c29e37`（代码 + 投影同笔）；验证：`test_ledger_doc_header` 2 passed、`precommit` OK、三 checker OK、`rev-list --count @{upstream}..HEAD` = 0
- [x] 3.2 feature 还原本地 ledger.py 改动并 rebase 到 `74c29e37`，不承载 ledger.py / 投影差异；验证：`diff master...HEAD --stat` 仅含标准 / SKILL / glossary / change 工件，全量套件 rebase 后 889 passed（对拍用例 `test_repo_backlog_passes` 由红转绿）

## 4. 副本同步与命名史注记

- [x] 4.1 `.dsh/skills/` 装配副本同步（SKILL.md / ledger-standards.md / ledger.py 三对）；验证：SHA256 三对全同、关键短语双侧命中
- [x] 4.2 `norms/core/AGENTS-glossary.md` 增「里程碑台账」条目（行对象 / 阶段派发 / 建新换形判型本质 + 命名史：历史词「里程表 / roadmap」已退役，勿混用）；验证：`check_norms.py .` 0 error（11 warning 为 F-178 既有基线同数）、指针可解析、符合指针式体例

## 5. 集成验证

- [x] 5.1 收口套件全绿（`skills/_shared/tests` 全量 python 套件）；验证：889 passed，rc=0（rebase 后实测）

## Workflow follow-up

- qualify 准出（迭代三件套、分层测试证据）→ admit 合入归档。
- 收口轮顺手执行存量 retype（master 侧 append、独立提交）四笔：D-23→M-23（子项 D-28，阶段草案三段：裁决与骨架 / 长动作异步面 / 契约迁移）、D-03→M-03（子项 D-04 / D-05，保持暂缓与复议点）、F-12→T、F-72→T（缺陷证据随行、复议触发点写进任务文本）→ append 自带重渲染 + `precommit` 对拍绿。
- retype 后 `dispatch-plan` 复跑，断言 M 行按「阶段」出候选、路线图视图生效。
