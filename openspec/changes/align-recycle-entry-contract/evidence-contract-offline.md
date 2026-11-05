# align-recycle-entry-contract 离线契约矩阵证据（apply 内可执行部分）

- 日期：2026-11-05
- 环境：Windows 开发宿主（无 kubectl——集群链按契约显式 SKIP），Git Bash + 桩 PATH 注入
- 命令：`bash deploy/tests/entry-contract.test.sh`
- 结果：**18 PASS / 0 FAIL / 5 SKIP**（exit 0）——五场景矩阵（5-a 幂等重入 rc=0 / 5-b 正常回收 rc=0 / 5-c 仍被引用 rc=0+引用方+零删除 / 5-d 删除失败 rc=1 / 5-e 快照全停 rc=2+零删除含 ns 不删）+ `--json` 机器读面（5-f/5-g 可解析、逐项状态、聚合退出码一致）全绿；(1)(2)(3)(5r)(6) 集群链 5 项显式 SKIP（执行条件缺失，非契约失败）

## 断言有效性（打红验证，任务 3.2）

对 git HEAD 旧实现（无快照、无四态、`|| true` 吞错）换入跑同一矩阵：**12 处 FAIL**，逐条命中旧实现缺口——

- 5-a/5-b/5-c：四态报告缺失（「已不存在」「已回收」「仍被引用+引用方」全部无输出）
- 5-d：删除失败恒 rc=0（`|| true` 吞错），新断言期望 rc=1 打红
- 5-e：无快照采集步骤，期望 rc=2 打红；且旧实现照删 ns（「只删 ns」降级路径）被「ns 未删」断言打红
- 5-f/5-g：`--json` 不被识别（die），可解析断言打红

## 范围声明

目标机执行部分（(1)(2)(3)(5r) 全动词链 + 真集群 recycle + 四层取证 = tasks 5.1 全链 / 5.2 / 5.3）经拍板**留给 qualify 流程**：固化为提交 → 经标准部署入口部署 101（`~/.andops/worktrees/andops/add-reclaim-reference-and-evidence`）→ 分层测试取证（T2 回传入库）时完成。
