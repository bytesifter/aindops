# 目标机全量测试套件执行留痕（rebind-andops-machine-101-temp 任务 3.2）

- 时间：2026-11-08
- 执行位置：**101 目标机本地** worktree `~/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp` @ `d1ea20f`（执行机薄基线，[禁止] 本地补跑；分支经 gitee 推送 → 101 fetch → worktree add 供给）
- 命令序列（`deploy/deploy.sh`，偏序 unit < build < up < systest < e2e）：
  1. `test --layer static --env test` → shell-syntax rc=0
  2. `test --layer unit --env test` → unit/andops pass、unit/cli pass
  3. `build` → 零工作负载项目幂等成功、零镜像产出
  4. `up` → ns `andops-feature-rebind-andops-machine-101-temp` 幂等确保（分支派生）
  5. `test --layer systest --env test` → systest/andops pass（28 套件）
  6. `test --layer e2e --env test` → 全动词演练 pass（build → up → check → smoke → recycle ×2 → entry-contract 七步）

## 全链结果（同指纹 `1fc10f1851f2…`）

| 层 / 单元 | 结果 | 计数 | 证据 |
|-----------|------|------|------|
| static / shell-syntax | rc=0 | `bash -n` 全部入口与测试脚本 | `latest/checks/shell-syntax.json` |
| unit / andops | **pass** | 307/307 | `latest/unit/andops/` |
| unit / cli | **pass** | 98 pass + 2 SKIP（failed=0） | `latest/unit/cli/` |
| systest / andops | **pass** | 28/28 套件 | `latest/systest/andops/` |
| e2e / 整项目一份 | **pass** | 全动词演练七步 | `latest/e2e/` |

- runs 原始件六份：`runs/20261108-202020…`（static）/ `202056`（unit ×2 同 run）/ `202357`（systest）/ `202606`（e2e 首跑 fail 现场，见下）/ `203251`（e2e 终态 pass）。
- **机器寻址清单核对（任务 3.2 点名项）**：systest 内 `addressing.test` **41/41 全过**（`派生值 = <HOST>.nip.io`、确定、幂等、缺位 fail-closed、不一致非零）——声明面 `101.env` 的 `HOST=192.168.56.101` → 基域名 `*.192.168.56.101.nip.io` 派生链在动态路径上实证；deploy/tests 契约矩阵（entry-contract 等）随 unit/andops 307 用例在真机过校。

## e2e 首跑 fail 定性（非阻塞，观察项登记）

首跑 `test --layer e2e`（不带 `--env`）失败于演练步 `up --env  --branch …`：e2e 演练串把空的 `${envname}` 无引号拼入，词法错位后 `--env` 吃掉 `--branch`，`feature/…` 沦为 `verb_up` 未知参数。定性三点：

1. **非单机假设、非本 change 引入**：`5e7c15a`（11-06 master）上演练行一字未改；11-06 同构场景（rebind-andops-machine-115 任务 4.2 全量套件）e2e pass 佐证既有实践一律带 `--env` 调用。
2. **按既有契约姿势重跑即绿**：`test --layer e2e --env test` 七步全过——不修改任何代码，不属任务 3.2「暴露动态路径上的单机假设并按意图修复」的修复对象（该义务针对机器假设；此为参数传递姿势，无机器耦合）。
3. **观察项登记**（不在本 change 处理）：`deploy/README.md` 动词表与 `and-feature-qualify` verify-standards §六 均未写明 e2e 须带 `--env`，实现隐含必填——属入口契约文档与实现的表述缺口，归部署域后续小修（或 e2e 演练对 envname 空值做缺省保护）。失败现场已随 `runs/20261108-202606-1fc10f1/` 留档。

## 与 11-06 先例的对照

| 面 | rebind-115（11-06） | rebind-101（本次） |
|----|--------------------|--------------------|
| 目标机 | 115（192.168.31.115） | 101（192.168.56.101） |
| unit | 217+100 | 307+100（上游演进后用例增长） |
| systest | 18 套件 | 28 套件 |
| e2e | pass（带 env） | pass（首跑姿势 fail 记账后带 env 过） |
| 寻址核对 | addressing 套件过 | addressing.test 41/41 过（fail-closed 语义含 M0 缺位场景） |

**最后更新**：2026-11-08
**版本**：1.0
