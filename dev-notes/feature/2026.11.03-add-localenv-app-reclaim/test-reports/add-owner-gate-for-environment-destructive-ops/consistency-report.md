# 一致性核对报告 —— add-owner-gate-for-environment-destructive-ops

- 时间：2026-10-25（/opsx apply 任务 6.2 产物）
- 核对对象：本 change 的 spec delta（6 scenarios）与 design（D1–D6）↔ 工作树实现（未提交态）
- 核对方法：逐条落点定位（`file:line`）+ 桩测证据引用（离线 unit/systest，16 套件全绿）
- **结论：6/6 scenario 与 D1–D6 全部有对应实现落点与测试证据；1 处轻微偏差（D4 排序措辞，语义等价，接受并记录）；e2e 反证随 6.1 缓跑（用户决定），不在本报告判定内**

## 一、spec delta 逐 scenario ↔ 实现对表

### Scenario 1：闸门开启先拒后证

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| on + 环境级破坏 → 先只读取证出确认单并拒绝 | `provision.sh:109-115`（`ENV_UNITS` 预检 → `am_owner_gate` 失败 → `exit 3`）；`common.sh:120`（`am_owner_evidence`：`kubectl get ns` − 基线 + `ls -lt <LOCAL_PATH_DIR>`，纯只读）；`retire.sh:41-46`（同闸门） | owner-gate.test「on 拒：确认单已出示」「证据含租户 ns mynewapi / PVC 占用行」 |
| 不发送任何写 payload（HOLD 零写流量） | 预检位于能力单元执行循环**之前**，HOLD 即退出（非跳过该单元）；HOLD 退出码 `AM_EXIT_HOLD=3`（`common.sh:109`） | owner-gate.test「on 拒：零写流量（无单元执行记录）」「on 拒：无回执 -> HOLD rc=3」 |
| act 路径远端 G7 | `floor.lib.sh:264-270`（`fl_g7_owner_gate`）+ `:300-301`（fl_guard 内 G4 后追加，返回 `HOLD|G7|…`）；`act.sh:145-150`（远端 HOLD → 控制侧出单留痕）+ `:164`（exit 3） | owner-gate.test「act HOLD：以 HOLD 码退出（rc=3）」「act HOLD：确认单已出」 |

### Scenario 2：回执放行与内容绑定

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| 凭回执二次调用放行 | `common.sh:174`（`AM_OWNER_CONFIRM` = 确认单所印码 → 放行）；`provision.sh:30` / `act.sh:61` / `retire.sh:26`（`--owner-confirm` 解析） | owner-gate.test「回执一致 -> 放行」「回执放行：单元已执行」 |
| 回执与确认单内容不一致 → 拒并重新出单 | `common.sh:174-175`（不匹配 → `am_owner_sheet` 再出单 → 返回 1）；floor `:268-270`（回执错仍 HOLD） | owner-gate.test「回执错 -> HOLD（rc=1）」；provision 桩「回执错拒：rc=3」 |
| 绑定确认单内容 | 回执码 = machine + 计划范围要素 + 当日日期短哈希（`floor.lib.sh:256-260`）；确认单载明计划范围（`common.sh:156`）与回执码（`:161`）——「内容绑定」的实现形态为绑定范围行与出单日，**证据栏不进哈希**（design D4 声明：两次调用间证据天然变化，进哈希死锁） | owner-gate.test「换单元（多一单元）-> 回执失效」「跨日 -> 回执失效」「act HOLD：确认单回执与远端 G7 期望一致」 |

### Scenario 3：一段式 --yes 不构成放行

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| 仅 --yes 与未确认同等处理 | `am_owner_gate` 只读 `AM_OWNER_CONFIRM`，不读 `AM_YES`（`common.sh:171-175`）；floor `fl_g7_owner_gate` 无回执即 HOLD（`:268`），与 `AM_YES` 无关 | provision 桩 `run_prov` 固定携 `--yes` 且无回执 → HOLD rc=3（「on 拒」三例）；floor 矩阵「环境级档 + 闸门 on（缺省）+ 无回执 -> HOLD」（用例 AM_YES=1） |
| 确认单声明此语义 | `common.sh:163`（确认单印「一段式 --yes 不构成放行」） | owner-gate.test「确认单声明 --yes 不构成放行」 |

### Scenario 4：闸门关闭回退既有行为

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| off → 按 G2 / G4 执行，不出单不索回执 | floor `:267`（off → return 0，G7 静默）；`common.sh:173` 同；off 时 `cluster:reset` 仍被 G2 恒拒（G2 在 fl_guard 序中先于 G7 且无旁路） | floor 矩阵「闸门 off + 已确认 -> 回退 G4 放行」「闸门 off + 未确认 -> 回退 G4 待确认」；provision 桩「off 直行：不出确认单 / 单元已执行」 |
| off 的正式路径 = 声明面显式 off | 声明面是权威：`am_load_machine` 无条件 source 机器面，压过环境临时值（design D1）——桩测以「摘除 `OWNER_GATE` 行的临时仓库根」模拟 off 声明 | owner-gate.test off 直行三例（临时仓库根构造，见测试文件注记） |

### Scenario 5：provision 计划级触发与后果点名

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| 计划含环境级单元即触发，先于任何单元执行 | `provision.sh:95-97`（按 `risk=env` 收集 `ENV_UNITS`）+ `:109`（预检先于执行循环）；`capabilities.tsv:12`（`ensure-k8s …|env`）；解析器闭集校验（非法 risk 拒绝） | provision-dag.test (d) 节 4 例（ensure-k8s 标注 / 闭集守卫 / 三列兼容）；owner-gate.test「on 拒：零写流量」 |
| 确认单点名重置与后果，[禁止]「幂等」表述 | `common.sh:181-185`（`am_env_consequence ensure-k8s` →「将 kubeadm reset 并重建集群，抹除全部 ns/workload/PVC 对象」；未登记单元输出空，[禁止] 编造）+ `provision.sh:110-112`（后果拼接入单）；off 态确认文案同样点名后果（`:119`） | owner-gate.test「后果映射登记 ensure-k8s」「未登记单元不编造后果」「确认文案不以「幂等」与「环境级」同现掩盖」 |

### Scenario 6：闸门防疲劳边界

| 要求 | 实现落点 | 证据 |
|------|---------|------|
| 入口 ns 级 recycle 不入闸门 | 本 change 零改动 `deploy/`（入口 recycle 路径行为不变）；机器域机制闭集不含 ns 删除（act usage「ns 非机器域」） | owner-coverage.test「MECH_OPS[cluster] 不含 delete-ns」；e2e 反证（deploy 入口 recycle×2 全程不出确认单）属 6.1，缓跑 |
| G4 级普通破坏不触发 | floor `:266`（op ∉ `FL_ENV_DESTRUCTIVE_OPS` → return 0）；初版集合空（`:30`）→ 现有全部 9 个机制:操作组合不触发 G7 | floor 矩阵「初版集合空 + 已确认 -> 放行（行为不变）」；owner-coverage.test「闭集机制数不变（6）」「机制:操作 总数不变（9）」 |

## 二、design D1–D6 ↔ 代码落点对表

| 决策 | 落点 | 判定 |
|------|------|------|
| **D1** 开关落机器声明面，未声明 ≡ on，显式 off 才回退 | `.opencode/machines/101.env:64`（`OWNER_GATE=on` 显式声明）；`common.sh:84`（`AM_MACHINE_ENV_KEYS` 含 `OWNER_GATE`，随 `am_machine_env_prefix` 转发目标侧）；floor `:267` / common `:173`（`${OWNER_GATE:-on}` 缺省 on，fail-safe） | 一致 |
| **D2** 双注册表：TSV 第 4 列管能力单元 + floor `FL_ENV_DESTRUCTIVE_OPS` 管机制动作；退役/软拆控制侧直标 | `capabilities.tsv:12`（`ensure-k8s|…|env`，初版唯一）；`provision.sh` 解析器（`CAP_RISK` + 闭集校验，三列兼容）；floor `:30`（初版空，扩展位）；`retire.sh:41-43`（`machine-retire` 直标，不入 TSV） | 一致 |
| **D3** 闸门评估在控制侧、写 payload 零发出；act 维持远端 fl_guard 评估 | provision `:109-115`（预检在执行循环前，HOLD exit 3 不部分执行）；retire `:41`（同，注释「任何写流量发出前」）；act `:121`（payload 注入 `AM_OWNER_RECEIPT`）+ floor `:300`（G7 在远端 fl_guard 内） | 一致 |
| **D4** 确认单内容（机器/范围/后果/租户证据/回执码）；回执码绑定范围+日期；证据不进哈希；取证失败 fail-closed | `common.sh:151-167`（`am_owner_sheet` 六要素）；`:120-149`（`am_owner_evidence`：非基线 ns = `kubectl get ns` − `FL_BASELINE_NS`、PVC 宿主占用 = `ls -lt <LOCAL_PATH_DIR>`；失败记「未观测（原因）」仍 HOLD）；floor `:256-260`（sha256 前 8 位，输入仅 scope+date） | 一致（1 处措辞偏差，见 §三-1） |
| **D5** 闸门 on 且回执放行时吸收 `am_confirm`（不双确认）；off / 无 env 单元走现状但文案后果化 | `provision.sh:112-124`（on+回执 → 跳过 am_confirm，注释引 D5；off → am_confirm 且文案点名后果）；`:126`（无 env 单元 → 原文案「幂等」维持现状——design 允许：后果化仅针对「含环境级对象」场景） | 一致 |
| **D6** 第 4 列可选向后兼容；部署副本同 change 同步；101.env 显式落 on | provision-dag.test「三列旧格式仍可解析」；14 文件副本同步，`check_skill_copy_sync.py` rc=0；`101.env:64` | 一致 |

## 三、偏差与记录事项

1. **轻微偏差（接受）：D4「排序后环境级单元名」vs 实现按确定性拓扑序传入。** `fl_owner_receipt` 按调用方传入顺序拼接（注释 [必须] 调用方排序后传入），provision 传入的是拓扑序（`ENV_UNITS` 按 `order` 收集）而非显式字母排序。语义等价：同一份清单 + 同一组单元下拓扑排序是确定性的，回执绑定稳定；act / retire 均单要素无序问题。偏差方向 fail-closed（序变 → 回执失效 → HOLD 重出单），不产生安全洞。不改实现（改则指纹变更需重跑证据）。
2. **验证方法注记（非偏差）**：off 直行态的桩测以「摘除 `OWNER_GATE` 的临时仓库根」模拟——101.env 已显式声明 on，机器面按 D1 权威压过环境临时值，环境变量注入的 off 会被正确忽略（此语义由 machine-env-prefix 转发链测试间接守护）。
3. **act 路径 G7 为预留位**：初版 `FL_ENV_DESTRUCTIVE_OPS` 为空，act 实际执行路径不会触发 G7（`cluster:reset` 由 G2 先恒拒）；act 的 HOLD 出单 / 回执注入 / 留痕分支由 canned GUARD 桩覆盖，闭集扩展时激活。
4. **e2e 反证已执行（2026-11-02，6.1）**：Scenario 6 中「入口 recycle×2 全程不出确认单」的端到端反证已在 101 目标机完成——`build → up → check → smoke → recycle ×2`（幂等重入）+ 宿主侧 entry-contract 全部通过，全程日志仅部署动词进度，无确认单 / `--owner-confirm` / 回执码 / HOLD 输出；执行后目标机无 `andops-*` 残留 ns，租户 ns `myagent-*` / `mynewapi-master` 未被触碰。代码层反证（deploy/ 零改动 + 机制闭集无 ns 删除）如 §一-6 记录。
5. **核对口径**：核对时点为工作树未提交态，实现已随提交 `486a00f` 落库；行号为核对时点口径，收口后若漂移以符号定位为准。

## 四、分层测试证据（离线 unit/systest，2026-10-25 实测）

16 套件全绿（rc=0）：addressing 41、cpu-quota-default、floor 57（G7 矩阵 8 例）、image-name-align、invariants 11、machine-env-prefix 50（OWNER_GATE 转发 2 例）、observe-consistency 6、observe-readonly、owner-coverage 29、**owner-gate 51（新建）**、prepare-configure-contract、provision-dag（含 (d) 节 4 例）、registry-ui-surface、runner-images 32、storage-class 10、version-defaults 49。

规范与契约守卫：`check_norms.py .` 0 errors；`check_skill_contracts.py` 0 命中；`check_skill_copy_sync.py` 0 处不一致；`check_declaration_keys.py` 0 缺失。

### 目标机分层测试（2026-11-02，6.1）

- 目标机：101（`192.168.56.101`），执行载体 `shared-runner`（ns 内 Job + 共享 runner 镜像，零镜像构建）。
- 代码指纹：`2c8524dea2146bbaf63f81b858ed6154a552a5eb6eb5bf25212267c3460ff5fc`（= 勾选 6.1 后的最终提交树），unit×2 / systest / e2e **四份证据一致**。
- 对照：同一代码在任务勾选前的运行（指纹 `29a55437…`）见 `dev-notes/test-reports/master/`，差异仅为 `tasks.md` 勾选位。
- unit：`andops` 173/173 pass；`cli` 100 例（98 pass / 2 skip，与既有基线一致）。
- systest：17/17 套件 rc=0，含本 change 相关 `floor.test.sh`、`owner-gate.test.sh`、`owner-coverage.test.sh`、`provision-dag.test.sh`，全绿。
- e2e：`build → up → check → smoke → recycle ×2` + entry-contract pass；ns 级动作全程未出确认单（Scenario 6 反证）。
- 证据落点：`dev-notes/test-reports/add-owner-gate-for-environment-destructive-ops/{latest,runs/20261102-203825-2c8524d,20261102-203935-2c8524d,20261102-204031-2c8524d}`。

---

**最终判定**：spec delta 6/6 scenarios 与 design D1–D6 均有实现落点与测试证据，一致性成立；偏差 §三-1 已记录并接受。6.1 已完成（目标机三层全绿、e2e 反证成立），任务 13/13 完成。

**最后更新**：2026-11-02 ｜ **版本**：1.1
