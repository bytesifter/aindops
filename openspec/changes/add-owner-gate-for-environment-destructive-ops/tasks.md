# Tasks

## 1. floor G7 判定层（纯函数）

- [x] 1.1 `floor.lib.sh` 增 `FL_ENV_DESTRUCTIVE_OPS` 集合（初版空）与 `fl_g7_owner_gate` 纯函数（`OWNER_GATE` 未声明 ≡ on；入参：操作档位、回执码、计划范围摘要），`fl_guard` 在 G4 后追加 G7 判定；验证：`floor.test.sh` 新增 G7 矩阵用例（on 无回执→HOLD / 回执一致→过 / 回执错→拒 / off→回退 G2/G4 / 集合空→行为不变）全过且既有 G1–G6 用例零回归
- [x] 1.2 `owner-coverage.test.sh` 扩断言：G7 不新增机制闭集动作（`MECH_OPS` 不变）、`FL_ENV_DESTRUCTIVE_OPS` ⊆ G4 破坏集合；验证：套件 rc=0

## 2. 确认单与回执（common.sh）

- [x] 2.1 common.sh 增出单与回执函数：只读取证（ssh 取非基线 ns 清单 = `kubectl get ns` − `FL_BASELINE_NS`、`ls -lt <LOCAL_PATH_DIR>`；取证失败记「未观测（原因）」仍 HOLD）、回执码 = machine + 排序环境级单元 + 当日日期短哈希、HOLD 退出语义与 `--owner-confirm` 解析；验证：桩测试覆盖证据桩 / 回执一致 / 回执错 / 换单元失效 / 跨日失效 / 证据未观测仍 HOLD 六态
- [x] 2.2 `am_confirm` 文案后果化：含环境级对象时点名操作与后果（「将 kubeadm reset 并重建集群，抹除全部 ns/workload/PVC 对象」），[禁止] 以「幂等」替代后果表述；验证：grep 断言 + 既有契约测试更新后全绿

## 3. provision 旁路封堵

- [x] 3.1 `capabilities.tsv` 增第 4 列 `risk`（闭集 {空, `env`}），`ensure-k8s` 标 `env`；解析器兼容旧三列；验证：`provision-dag.test.sh` 扩词表断言 + 三列旧格式回归用例 rc=0
- [x] 3.2 `provision.sh` 计划预检：计划含 `env` 单元且闸门 on 且无有效回执 → **任何单元执行前**出确认单并以 HOLD 退出（非跳过该单元）；`--owner-confirm` 放行；闸门 on 时吸收能力集级 `am_confirm`（不双确认）；闸门 off 或无 env 单元走现状；验证：`--plan` + 桩 ssh 干跑断言五态（off 直行 / on 拒 / 回执放行 / 回执错拒 / 未观测仍拒）

## 4. act 与回收档接线

- [x] 4.1 `act.sh` 转发 `--owner-confirm` 至远端 G7（`AM_OWNER_RECEIPT` 注入 payload），G6 留痕含确认单与回执记录；验证：floor 矩阵用例经 act 路径复跑 rc=0，留痕字段断言过
- [x] 4.2 机器退役 / 软拔回收路径控制侧直标环境级并接同一闸门；验证：干跑桩断言 HOLD 与回执放行

## 5. 声明面、标准与分发

- [x] 5.1 `.opencode/machines/101.env` 显式落 `OWNER_GATE=on`，键加入 `AM_MACHINE_ENV_KEYS` 转发链；验证：`machine-env-prefix.test.sh` 断言键在链上且目标侧可读
- [x] 5.2 `machine-standards.md` 增 G7 节（分级定义、闸门语义、**[禁止] 未向人出示确认单前计算或猜测回执码**）并在 SKILL.md 门禁描述加指针；验证：`check_norms.py` / `check_skill_contracts.py` 全绿
- [x] 5.3 `.opencode/skills/and-machine-manage/**` 部署副本同步；验证：`check_skill_copy_sync.py` rc=0

## 6. 全量回归与证据

- [x] 6.1 目标机分层测试：unit / systest（含新增套件）全绿、e2e（build→up→check→smoke→recycle×2）pass 且全程**不出确认单**（ns 级动作不入闸门的反证）；证据落 `dev-notes/test-reports/`，指纹一致
- [x] 6.2 一致性核对：spec delta 逐 scenario ↔ 实现行为对表、design D1–D6 ↔ 代码落点对表，结论记入一致性报告

## Workflow follow-up

- 按 and-feature-qualify / and-feature-admit 流程收口（准出 → 合并 → master 集成验证 → 归档）。
- 归档后向机主演示一次真实闸门触发（对 101 跑含 `ensure-k8s` 的 provision 干跑），确认单租户证据栏可见 mynewapi / myagent 回迁态。
