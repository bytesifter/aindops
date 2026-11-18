# 迭代技术方案：workitem-ledger-closure

本文件按 `skills/_shared/templates/dev-notes/design.md` 模板结构填写（三段契约；受众：机器读面 = 骨架 fence，人读面 = 正文，交接面 = 无）。

```markdown
# 迭代技术方案：workitem-ledger-closure

- 分支：feature/workitem-ledger-closure
- 批次：2026.11.18

## 背景与约束

- 台账状态闭集 / 列 schema 在台账文件头（单一权威），checker（check_issue_ledger / check_demand_backlog）是结构守卫；本轮 [禁止] 改列结构，承接记录只落「去向」列。
- 单写者红线：台账只在 master worktree 写；dispatch 全程在 master 执行，建树发生在锁定之后。
- worktree / 分支命名幂等键（AGENTS-openspec §六）：worktree 名 = change 名，分支 = feature/<change>；propose 三段式迁移检查已覆盖「树已存在 → 迁入」，dispatch 建树后与其自然衔接。
- 取数判据（排序 / pick_n / p0_min / 保底）已由 AGENTS-priority §五-§六 立法，数值在 agents-defaults.yaml；本轮是消费方不新立法。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | select 并入 dispatch 单 mode（流程：observe→assess→prepare→execute，门=人工确认） | 「选」是「派」的前半段；拆两 mode 会把确认点悬在中间（用户裁决 2026-11-18） | 独立只读 select mode——否决：候选不被确认就无消费场景 |
| D2 | 锁定先于建树：锁定成功判据 = 提交已推送；建树失败异常记账、台账行保留 | worktree / 分支名由 change 名确定性派生，先写不算编造；反向会产生无记录孤儿树（用户裁决 2026-11-18） | 先建树后锁定——否决：写失败留孤儿树且无台账痕迹 |
| D3 | 承接记录落「去向」列，格式 `承接: <迭代>/<worktree>/<branch>`，不改列 schema | 状态闭集正则（`已派发\([^)]+\)`）原样兼容；存量两行随本轮迁移 | 新增列——否决：动 schema 波及全部下游读面 |
| D4 | 机械核心下沉 ledger.py（parse_open_rows / plan_dispatch / verify_dispatch_targets），AI 只做候选呈现与台账编辑 | 判据可复算；沿「脚本算、AI 断」既有分工 | 全 AI 临场对账——否决：不可复核、每轮重做 |
| D5 | 落库义务挂 mode 末尾（义务段），非独立 commit mode；粒度 = 一次动作一个提交 | commit 非用户可独立调用的能力；粒度对齐动作使 revert 可追溯 | 攒批一提——否决：正是 F-76 两轮叠加驻留的成因 |
| D6 | 并发防线三道前置：写前 pull --ff-only / 整文件重写 / 提交前复核，冲突即停 | F-68 行粘连即行内拼接产物；checker 只做第 4 道结构兜底 | 锁文件互斥——否决：写频率（每轮一次人写）撑不起更重机制 |

## 关键取舍

- 选了「dispatch 全程 master + git 原生命令建树」，放弃「宿主 create_worktree 工具」：工具以会话当前目录解析基准，跨树调用易错位；git 命令 + 前置校验更可预期。代价：DSH 宿主外的可移植性靠 git 通用语法兜底（本来就是通用语法）。
- 选了「checker 断言收紧 + 存量两行迁移」同轮落地，放弃「断言只警告」：警告会被忽略，守卫失去意义；代价是本 change 在 feature 树内触碰台账两行（格式迁移归 change 所有，非登记动作，admit 随合并带入 master）。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | skill 随 and update 分发，新 mode 与 checker 断言自动继承；台账文件头 schema 未变 | 否 | 无 |
```
