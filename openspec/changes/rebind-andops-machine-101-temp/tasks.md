# Tasks

> 上游引用完整性（`AGENTS-project.md` §6.3）：本 change 属**声明面配置 + 操作类**（常规修正档，无新技术方案层，显式标注「该层不存在」）；上游 = `docs/roadmap.md` L106 / L108 / L111（部署域 · 机器域 · 环境生命周期表述）与 `docs/architecture/data.md` L19（`machines/active` + `<id>.env` 机器声明面，现状即为真），无缺层。
> 文档影响（`AGENTS-docs.md` §三）：不改任何规则正文与能力行为；`docs/` 全量检索机器地址与 `active` 引用——命中均为机制描述（`ops-skills-manual.md` / `architecture/data.md`）与他仓租户寻址（`windows-nginx-frontdoor.md` 的 mynewapi 前门），与 andops 指针取值无关 → 文档任务豁免。

## 1. 目标机探底（翻指针前，用户指令驱动）

- [x] 1.1 运行 `and-machine-manage check --machine 101` 探底（ssh 可达性 / 平台面 / 已知存量债务三条现状：buildkitd 算力限额、GC 收敛、执行器指标自证），验证：check 输出完整落盘 `dev-notes/analysis/`（命名沿 `20261106-machine-check-115.md` 先例）
- [x] 1.2 运行 and-env-ready 配置面诊断（只读五面；本 change 只诊断不修复——配置面应自洽），验证：就绪度报告落盘，配置面（指针 ↔ `101.env` ↔ C2 键 schema）无红项
- [x] 1.3 探底裁决：存量债务是否阻塞 qualify 部署——不阻塞则关闭 design Open Question 继续；阻塞则记账并按机器域流程处置（显式 `--machine 101`，[禁止] 触发含 `ensure-k8s` 的 provision——会摧毁 101 上租户 ns，机主闸门语义），处置后复探，验证：裁决结论留痕（任务 1.1 落盘文档内）

## 2. 声明变更（本分支）

- [x] 2.1 `.opencode/machines/active` 改为 `101`，验证：文件内容为 `101`；and-env-ready 配置面 C1 / C2 对 `101.env` 过校验（`BASE_DOMAIN` 键已退役不出现）
- [x] 2.2 撰写临时改绑说明 `dev-notes/analysis/20261108-temp-rebind-machine-101.md`：① 动机（115 可用性过渡）② 回归条件（115 可用性恢复并验证后翻回）③ 盲区口径（临时期间 115 非缺省，看管 / 观测 115 显式 `--machine 115`）④ 回程义务（对称小 change：指针翻回 + 101 派生对象对账清理——镜像 tag / 外部入口 host，11-06 tidy 先例），验证：四要素齐备且与 design.md Decisions 2 / 5 / 6 一致
- [ ] 2.3 提交声明变更至 `feature/rebind-andops-machine-101-temp`，验证：`git status` 干净，diff 仅含 `.opencode/machines/active` 与 `dev-notes/analysis/20261108-temp-rebind-machine-101.md`

## 3. 声明面暴露核查（本分支集成检查）

- [ ] 3.1 全仓静态检索硬编码 `active=115` / `192.168.31.115` 的假设并逐个按意图裁决（预判：实现面零命中——11-06 反向检索先例 `dev-notes/analysis/20261106-rebind-115-hardcode-sweep.md`；and-machine-manage 单测 fixture 值自带 HOST 导出不读指针；`dev-notes/` 历史证据不改），验证：检索清单与逐条裁决结论留痕（commit message 或 `dev-notes/analysis/`）
- [ ] 3.2 在本分支运行全量测试套件（含 deploy/tests 与机器寻址清单核对），暴露动态路径上的单机假设并按意图修复（fixture 化或跟随声明面），验证：套件全绿；若中途暴露新假设，裁决修复后复跑至绿

## Workflow follow-up

- qualify：经 and-feature-qualify 收口本分支（固化提交 → 合入 master 同步主干 → 部署落 101 端到端验证——首个 101 全量证据顺带产出 → 分层测试 → 证据落盘 → 推送分支）；部署若因 101 存量债务失败，回任务组 1 处置后续跑。
- admit：经 and-feature-admit 合并（--no-ff）与收口；合并后 master 的 active 翻转为 101，andops 全链路随新指针落 101，此后治理 115 须显式 `--machine 115`。
- 归档：按归档流程在 master 侧归档本 change（归档前任务全勾 + 套件绿）。
- 回程：115 可用性恢复并验证后，立项对称小 change（`.opencode/machines/active` 翻回 `115` + 101 派生对象对账清理——镜像 tag / 外部入口 host，按 `dev-notes/governance/20261106-093222.md` tidy 先例）。
- 回滚：翻转后异常时 `active` 改回 `115` 提交（或 revert 合并提交）；101 侧过渡期对象经入口 recycle 处置。
