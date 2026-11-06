# Proposal

## Why

机器绑定要按项目分摊：101 上已有 newapi 租户，andops 与 myagent 应落在 115。机器声明面原生支持每仓绑定（`.opencode/machines/active` 指针 + `<名>.env`，判据 `./norms/AGENTS-deploy.md` §九），无需任何新能力；缺的只是本仓把 115 声明出来并把自身指针改绑过去。这是体系第一次真实机器改绑，同时借既有闭环（qualify 同步主干 → 指针随 master 传播）实弹验证改绑路径。

## What Changes

- 新增 `.opencode/machines/115.env`：机器声明，`HOST=192.168.31.115`、`REGISTRY=192.168.31.115:5000`，其余键（K8S/HELM 版本、MONITOR、REGISTRY_UI、出网、算力配额、机主闸门等）照抄 101 的既有选择
- `.opencode/machines/active`：`101` → `115`；`101.env` 保留不动（101 仍是机器域治理对象，newapi 的宿主）
- 执行序（由任务承载，顺序是刻意的）：
  1. 声明变更（分支上）
  2. 旧机善后：`and-env-tidy` 在 master worktree 清理 andops 于 101 的派生对象（ns / 镜像 tag / 目标机工作树）——[必须] 在合并前执行，一旦 master 的 active 翻为 115，101 上的 andops 对象即成看管盲区
  3. 目标机供给：探底裁决——`check --machine 115` 平台面 28/28 全绿、零供给缺口（供给已收敛到基线），无需执行 provision：ensure-k8s 是唯一 risk=env 单元且语义为无条件 reset 重建，此刻零收益有实损；真实 provision 押后至出现实际供给缺口时按机主闸门流程执行
  4. 分支闭环：qualify / admit 按既有流程执行，本分支的 qualify 部署即落到 115，端到端验证新机

## Capabilities

### New Capabilities

（无——本 change 为声明面配置 + 操作序列，不引入新的系统行为。）

### Modified Capabilities

（无——无 spec 级行为变化；spec 机制已由 remove-specs 退役（`AGENTS.md` §六.9），`.openspec.yaml` 已声明 `skip_specs: true`。机器声明面的规则正文权威在 `./norms/AGENTS-deploy.md` §九，本次不改其任何内容。）

## Impact

- **声明面**：`.opencode/machines/`（新增 115.env、active 改绑；101.env 不动）。这是本 change 唯一的入库文件变更。
- **无代码变更**：norms / skills / cli / deploy/ 均不动。
- **运行面行为变化（非代码）**：`and-machine-manage` 的缺省目标机随 active 翻转为 115——治理 101 需显式 `--machine 101`（`./norms/AGENTS-deploy.md` §九「缺省 = active」的既定语义，非异常）。
- **旧机残留**：101 上 andops 的派生对象若不在合并前清理，将不可经标准入口与 tidy 回收（入口动词无机器维度，`HOST` [禁止] 运行时覆盖，`./norms/AGENTS-deploy.md` §3.2 / §4.1）——执行序第 2 步即为此设。
- **潜在暴露**：若存在硬编码「本仓 active = 101」的测试或脚本假设，全量测试与 115 上的首次部署会当场暴露；届时按其意图裁决（fixture 化或跟随声明面）。
