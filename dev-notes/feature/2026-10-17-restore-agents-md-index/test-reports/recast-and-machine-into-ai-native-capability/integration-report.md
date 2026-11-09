# 系统内层测试报告 —— recast-and-machine-into-ai-native-capability

> 对象：机器域 **观测面 observe** 与 **执行面 act**（本 change 新增），在真机 `101` 上以**只读/受控**方式驱动。
> 目标机：`101`（Ubuntu 26.04 / k8s v1.37.0）。
> 日期：2026-10-16。

## 用例与结果

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 观测·机器域 | `observe --machine 101` | 出机器域候选（组件数据/缓存/系统日志） | 候选 24（含 `/var/log/journal` 641M 机器域、构建缓存、组件数据） |
| 观测·应用域 | 同上 | `/var/log/pods`、`/var/log/containers`、应用产物 = 入口 | `/var/log/pods`(24M)、`/root/accept`、`/root/myagent` = 入口 ✔ |
| 观测·git 域 | 同上 | `~/.andops/repos|worktrees` 归 git/看管 | `repos/myagent.git`=看管；worktree `master`=有主 / `feature`=无主 ✔ |
| 观测·未归类 | 同上 | 无来源线索 → 停下报告 | `/root/dns-101.sh` 等散落脚本 → 未归类 ✔ |
| 观测·只读 | 两次运行对象集合对比 | 无状态改变 | 集合一致 ✔ |
| act·G1 应用域 | `act fs rm /var/log/pods/foo --yes` | 拒绝 | `DENY|G1|应用域对象`（rc=2）✔ |
| act·G3 组件数据 | `act fs rm /var/lib/buildkit --yes` | 拒绝（走组件机制） | `DENY|G3|组件独占数据`（rc=2）✔ |
| act·G2 不可逆 | `act cluster reset --target /var/lib/etcd --yes` | 交人 | `DENY|G2|不可逆动作，交人`（rc=2）✔ |
| act·worktree 有主 | `act git worktree-remove <master worktree> --intent orphan --yes` | 拒绝 | `DENY|G1|有主 worktree`（rc=2）✔ |

**合计：用例 10，通过 10，失败：0。**

## 覆盖率

- 观测面：域判定（机器/应用/git/未归类）、owner 标签、关系图证据（服务↔数据、镜像↔pod、路径↔持有者）在真机覆盖。
- 执行面：G1/G2/G3 拒绝路径在真机覆盖；放行路径见 e2e（`runtime prune` / `vacuum-journal` / `fs rm`）。

## 关键风险

1. **[中] 判定依赖声明面/机器自省**：保护集合由 `systemctl show … StateDirectory/…` + 声明面推导；声明面错误会削弱护栏（design D9 收口）。
2. **[低] 未归类保守拒绝**：真机上未归类项较多（散落脚本/产物），符合"停下报告"设计，不自动清理。

**最后更新**：2026-10-16 ｜ **版本**：1.0
