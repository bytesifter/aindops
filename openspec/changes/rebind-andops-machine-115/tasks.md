# Tasks

> 上游引用完整性（`AGENTS-project.md` §6.3）：本 change 属**声明面配置 + 操作类**（常规修正档，无新技术方案层，显式标注「该层不存在」）；上游 = `docs/roadmap.md` L106 / L108 / L111（部署域 · 机器域 · 环境生命周期表述）与 `docs/architecture/data.md` L19（`machines/active` + `<id>.env` 机器声明面，现状即为真），无缺层。
> 文档影响（`AGENTS-docs.md` §三）：不改任何规则正文与能力行为，`docs/` 无机器绑定引用需同步（全仓检索 `192.168.56.101` 仅命中历史证据与单测 fixture）→ 文档任务豁免。

## 1. 声明变更（本分支）

- [x] 1.1 新增 `.opencode/machines/115.env`：以 `101.env` 为模板改写——`HOST=192.168.31.115`、`REGISTRY=192.168.31.115:5000`、`BUILD_HOST=192.168.31.115`，其余键与值逐字照抄（SSH_USER / K8S_VERSION / HELM_VERSION / BUILDKIT_CPU_QUOTA / CACHE_DIR / OBSERVE_SECTION_TIMEOUT / PROXY_ENABLE / PROXY / MONITOR / REGISTRY_UI / REGISTRY_UI_PORT / MACHINE_SCOPE_UNITS / MACHINE_SCOPE_PACKAGES / OWNER_GATE），头部注释改写为 115 语境（机器名 / 值来源），验证：与 `101.env` 逐键比对键集一致、除三个机器特定值外逐值相同；shell source 语法通过（值无 `< > | ;` 元字符违规）
- [x] 1.2 `.opencode/machines/active` 改为 `115`，验证：文件内容为 `115`；and-env-ready 配置面诊断对 `115.env` 过 C2 必填键 schema（含 `BASE_DOMAIN` 未声明——键已退役，出现即不就绪）
- [x] 1.3 提交声明变更至 `feature/rebind-andops-machine-115`，验证：`git status` 干净，diff 仅含 `.opencode/machines/115.env` 与 `.opencode/machines/active`

## 2. 旧机善后（master worktree，合并前执行）

- [x] 2.1 在 master worktree（`D:/code/andops`，此刻其 active 仍为 101）运行 and-env-tidy：清理 andops 于 101 的派生对象（ns / 镜像 tag / 目标机工作树）、游离 worktree 固化与闲置会话回收，验证：治理报告落盘，andops 未合并对象清零或仅剩明确留痕的惰性残留
- [x] 2.2 复核 tidy 报告的集群侧派生残留对账与「候选对象（未合并）」小节：andops 条目已清或逐条留痕处置结论（需受控废弃的转 and-feature-discard 候选），验证：101 上无 andops 无主对象遗留

## 3. 目标机供给（用户指令驱动）

- [x] 3.1 运行 `and-machine-manage check --machine 115` 探底（ssh 可达性 / 已供给面 / 实核数），验证：check 输出完整落盘，供给差距与 115 实核数明确
- [x] 3.2 依实核数校准 `115.env` 的 `BUILDKIT_CPU_QUOTA`（101 为 8 核 400% ≈ 4 核；115 若核数不同，按同比例「约半机留余量」调整并更新注释后提交），验证：声明值与实核数对应，注释同步
- [x] 3.3 目标机供给按探底结果重 scope（机主裁决 2026-11-06：`check --machine 115` 平台面 28/28 全绿、零供给缺口，供给已收敛到基线；ensure-k8s 为唯一 risk=env 单元且语义为无条件 kubeadm reset + 重建集群，此刻零收敛收益而有实损 → 不执行 provision），验证：`check --machine 115` 复核平台面就绪（containerd / buildkitd / k8s / registry / 监控栈全 PASS，证据 `dev-notes/analysis/20261106-machine-check-115.md`）；真实 provision 押后至出现实际供给缺口时，按机主闸门流程（确认单 + 回执）执行

## 4. 声明面暴露核查（本分支集成检查）

- [x] 4.1 全仓静态检索硬编码 `192.168.56.101` / `active=101` 的假设并逐个按意图裁决（预判：and-machine-manage 单测 fixture 值——自带 HOST 导出不读指针，判 fixture 无需改；`dev-notes/` 历史证据不改），验证：检索清单与逐条裁决结论留痕（commit message 或 `dev-notes/analysis/`）
- [x] 4.2 在本分支运行全量测试套件（含 deploy/tests 与机器寻址清单核对），暴露动态路径上的单机假设并按意图修复（fixture 化或跟随声明面），验证：套件全绿；若中途暴露新假设，裁决修复后复跑至绿

## Workflow follow-up

- qualify：经 and-feature-qualify 收口本分支（固化提交 → 合入 master 同步主干 → 部署落 115 端到端验证 → 分层测试 → 证据落盘 → 推送分支）；部署若因 115 未就绪失败，回任务组 3 补供给后续跑。
- admit：经 and-feature-admit 合并（--no-ff）与收口；合并后 master 的 active 翻转为 115，andops 全链路随新指针落 115，此后治理 101 须显式 `--machine 101`。
- 归档：按归档流程在 master 侧归档本 change（归档前任务全勾 + 套件绿）。
- 回滚：改绑后异常时 `active` 改回 `101` 提交（或 revert 合并提交）；115 残留对象经入口 recycle 或机器 retire 处置。
