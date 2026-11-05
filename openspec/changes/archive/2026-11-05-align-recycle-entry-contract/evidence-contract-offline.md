# align-recycle-entry-contract 离线契约矩阵证据（apply 内可执行部分）

- 日期：2026-11-05（qualify 真集群验证修复后复跑）
- 环境：Windows 开发宿主（无 kubectl——集群链按契约显式 SKIP），Git Bash + 桩 PATH 注入
- 命令：`bash deploy/tests/entry-contract.test.sh`
- 结果：**24 PASS / 0 FAIL / 5 SKIP**（exit 0）——五场景矩阵（5-a 幂等重入 rc=0 / 5-b 正常回收 rc=0 / 5-c 仍被引用 rc=0+引用方+零删除 / 5-d 删除失败 rc=1 / 5-e 快照全停 rc=2+零删除含 ns 不删）+ `--json` 机器读面（5-f/5-g 可解析、逐项状态、聚合退出码一致）+ 实施期补两场景（5-h 快照死引用不阻断 / 5-i 候选死引用 → 已不存在，共 6 断言）全绿；(1)(2)(3)(5r)(6) 集群链 5 项显式 SKIP（执行条件缺失，非契约失败）

## 实施期修复与二次打红（qualify 真集群验证暴露，任务 5.2 产物）

真集群 e2e 首跑 recycle 演练 rc=2 全停（快照引用 `myagent/myagent-platform:7109dc3395c2` digest 解析 404），暴露两个边界缺陷，修复后本地矩阵复跑全绿；期间两处修复各自被新断言**打红逮住**（二次打红证据）：

1. **快照死引用全停**（真集群实证 rc=2）→ `_recycle_image_digest` 增加 rc=8 档（404 = 死引用：不可能再拉起、不贡献保留集、不阻断判据建立；采集非零 / 其余失败仍全停），快照循环死引用 continue、候选循环死引用 → 「已不存在」态。
2. **Completed Pod 入候选**（共享 runner 基建镜像会被误判为 ns 专属候选而删除）→ 候选采集加 `--field-selector=status.phase=Running`。
3. **预设 REGISTRY 被机器声明面覆盖**（`source machines/<机>.env` 无条件覆盖，桩接管承诺失效、全走非本-registry 保守路径；5-i「零删除」断言 FAIL 逮住）→ 入口 source 前保存显式预设、source 后恢复（预设 > 机器面 > HOST 派生）。
4. **桩 digest 按 tag 派生碰撞**（同 tag 异 repo 同 digest，候选被误判仍被引用；5-h「DELETE 已发起」断言 FAIL 逮住）→ 桩 digest 改按 `repo:tag` 派生。

## 断言有效性（打红验证，任务 3.2）

对 git HEAD 旧实现（无快照、无四态、`|| true` 吞错）换入跑同一矩阵：**12 处 FAIL**，逐条命中旧实现缺口——

- 5-a/5-b/5-c：四态报告缺失（「已不存在」「已回收」「仍被引用+引用方」全部无输出）
- 5-d：删除失败恒 rc=0（`|| true` 吞错），新断言期望 rc=1 打红
- 5-e：无快照采集步骤，期望 rc=2 打红；且旧实现照删 ns（「只删 ns」降级路径）被「ns 未删」断言打红
- 5-f/5-g：`--json` 不被识别（die），可解析断言打红

## 范围声明

目标机执行部分（(1)(2)(3)(5r) 全动词链 + 真集群 recycle + 四层取证 = tasks 5.1 全链 / 5.2 / 5.3）经拍板**留给 qualify 流程**：固化为提交 → 经标准部署入口部署 101（`~/.andops/worktrees/andops/add-reclaim-reference-and-evidence`）→ 分层测试取证（T2 回传入库）时完成。
