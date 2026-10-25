# Tasks: converge-openspec-workbench-norms

> 规则实质内容零变化：迁家任务逐句照搬正文、仅改文件内引用锚。

## 1. AGENTS-openspec.md 立新家

- [x] 1.1 H1 标题与首段自我描述去「OpenSpec Skill 协作契约」旧名，改「OpenSpec 变更工作台规范」（正文其余自我指称同步核对）；验证：文件内 grep「Skill 协作契约」清零
- [x] 1.2 §一 增「适用场景」条款（宽解判据草案，措辞见 design.md 决策 1；其中 tasks 判据引用锚写 §二）；验证：条款存在且引用锚指向本文件 §二
- [x] 1.3 §二 由委托指针改为权威正文：逐句照搬 `AGENTS-test.md` §4.1 全文（TDD 排列表、三类任务归类、任务内容边界、收口指派禁令、闭环触发归上层），仅调整文件内引用锚；更新元数据；验证：§二 含全部五块正文，无「见 AGENTS-test」委托句

## 2. AGENTS-test.md 改指针

- [x] 2.1 §4.1 保留章位改为指针小节：声明 tasks.md 组织与 TDD 配对规则唯一权威在 `./norms/AGENTS-openspec.md` §二，本规范测试过程见 §4.2 / §4.3；更新元数据；验证：§4.1 为指针行，文件内 grep「收口指派」「闭环触发」清零
- [x] 2.2 全文核对 §四.2 / §四.3 及其他章节对 §4.1 的内部引用，改指 AGENTS-openspec §二；验证：无悬空内部引用

## 3. 引用面同步与收口

- [x] 3.1 `AGENTS-openspec.md` §三钩子表「依据」列 5 行由 `./norms/AGENTS-test.md §四.1` 改指本文件 §二；验证：钩子表无 AGENTS-test §四.1 引用
- [x] 3.2 全仓清点其余引用：`git grep -n "AGENTS-test.md §四.1|AGENTS-test.md §4.1"`（norms / docs / skills 面）逐条改指新家；验证：grep 仅剩归档历史与本 change 目录
- [x] 3.3 机械校验全绿：`python skills/_shared/tests/check_norms.py .` 0 errors（章号连续 / 锚解析 / 模态）；验证：退出码 0
- [x] 3.4 旧名路由行与台账收口（探索发现的外部引用面缺口，用户确认并入本 change）：AGENTS.md §二路由表 AGENTS-openspec 行旧名「OpenSpec Skill 协作契约」改「OpenSpec 变更工作台规范」；`norms/retired-names.yaml` 登记标题级词条（`OpenSpec Skill 协作契约 → OpenSpec 变更工作台规范`，since 2026-10-25），守卫 I2 即拦未来复现；验证：`check_skill_contracts.py` 旧名 0 命中（活跃面 grep 仅剩台账自身，经 allow 豁免；check_norms 0 errors）

## Workflow follow-up

- 经 and-feature-qualify 收口（与 remove-specs 的收口批次协同或独立迭代）。
- 经 and-feature-admit 准入合并 master 并集成验证，归档本 change（skip_specs 已声明）。
