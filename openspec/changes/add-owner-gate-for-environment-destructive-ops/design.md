# Design

## Context

事故链与动机见 proposal.md - Why。现行护栏结构（本会话走查核实）：

- **floor 六道**（`scripts/lib/floor.lib.sh`，纯函数）：G2 不可逆恒拒（`FL_IRREVERSIBLE_OPS=reset`，无 AM_YES 旁路）、G4 破坏性须 `AM_YES=1`。act.sh 路径远端执行 `fl_guard`，覆盖完整。
- **provision 路径不过 floor**：`provision.sh` 只有能力集级 `am_confirm`（`AM_YES=1` 即过），单元执行经 `am_step → am_pipe_payload` 直发；`configure-k8s.sh` L54-55 无条件 `mt_reset_k8s`（`kubeadm reset -f` + init）。这是本次事故的执行通道。
- **单一咽喉事实**：`am_pipe_payload`（common.sh L106）是全部机器域写动作的唯一 ssh 通道（provision / act / reclaim 共用），且已向每个 payload 注入 `floor.lib.sh + floor-set.sh`。
- **证据先例**：`add-derived-residue-reconciliation` 已确立「观测不可达是一等状态」与「tidy 报告未观测三态」模式；safety-redlines §二 已有「测试验证类只读直连」条款，可覆盖闸门取证。

## Goals / Non-Goals

**Goals:**

- 环境级破坏动作获得**路径无关**的人工确认关：无论 provision / act / 回收档，先出确认单（带租户证据）、经回执二次调用方放行。
- 封堵 provision 旁路：能力单元级风险注记 + 计划预检，环境级单元执行前必触发闸门。
- 确认文案后果化：点名「将重置集群」，[禁止]「幂等」措辞。
- 闸门防疲劳：只拦环境级档，ns 级回收与 G4 级动作维持现状。

**Non-Goals:**

- 不改 init 型 → 收敛型语义（`configure-k8s` 仍 reset+重建；闸门只保证重置必经机主）——收敛型另立 change。
- 不改 G2 语义：act.sh `cluster:reset` 维持恒拒交人（人工手动路径不变）。
- 不动入口 `deploy.sh`（ns 级 recycle 不入闸门）。
- 不做密码学级防伪造（见 Risks 的定位声明）。

## Decisions

**D1. 开关落在机器声明面，缺省即 on（保守缺省）**

`OWNER_GATE` 声明于 `.opencode/machines/<machine>.env`，键加入 `AM_MACHINE_ENV_KEYS` 转发链（目标侧 `fl_guard` 的 G7 需要读到它）。**未声明 ≡ on**：与仓库 fail-safe 惯例一致（落点判据不可得 → 保守拒绝，floor D3 先例）；显式 `off` 才回退。备选「repo 级开关」被否：爆炸半径是机器级的，不同机器租户密度不同（101 共享、未来专用机可 off）；备选「缺省 off」被否：安全缺省倒置会让新机器默认裸奔——正是本次事故形态。

**D2. 分级双注册表：TSV 注记管能力单元，floor G7 管机制动作**

- **能力单元级**（provision 消费）：`capabilities.tsv` 增第 4 列 `risk`，闭集词表 {空=普通档, `env`=环境级}；初版仅 `ensure-k8s` 标 `env`（唯一含 `mt_reset_k8s` 的单元）。机器退役 / 软拆档不走 TSV（非 provision 单元），在回收路径控制侧直标。
- **机制动作级**（act.sh 消费）：floor 新增 `FL_ENV_DESTRUCTIVE_OPS` 集合与 G7 判定（`fl_guard` 内 G4 之后追加），初版集合为空——act 的 `cluster:reset` 已被 G2 恒拒，无剩余动作需 G7，注册表留作闭集扩展位。
- 两注册表分层不同（单元 vs 机制：操作），闸门**实现**单一（同一套出单 / 回执函数，common.sh）；备选「单一注册表」被否：TSV 无法表达 mech:op 粒度，floor 无法表达能力粒度，强合一会造第三处映射。

**D3. 闸门评估在控制侧、写 payload 零发出**

provision / 回收档在**发送任何写 payload 之前**做计划预检：命中环境级单元且闸门 on 且无有效回执 → 只读取证 + 出确认单 + 进程以 HOLD 退出（不执行任何单元，非仅跳过该单元——部分执行会造出「重置前的半供给态」）。act.sh 路径维持现行远端 `fl_guard` 评估（G7 在其内追加）。备选「目标侧 payload 内统一评估」被否：闸门必须在写流量发出前拦截，且确认单取证天然在控制侧（ssh 只读）。

**D4. 确认单与回执：绑定计划范围，不绑定易变证据**

- **确认单内容**：机器、计划内环境级单元、后果声明（点名「kubeadm reset 将抹除全部 ns/workload/PVC 对象」）、**租户证据**（非基线 ns 清单 = `kubectl get ns` 全集 − `FL_BASELINE_NS`；PVC 宿主占用 = `ls -lt <LOCAL_PATH_DIR> | head`）、回执码。
- **回执码** = 计划范围摘要短哈希（machine + 排序后环境级单元名 + 当日日期），如 `og-1a2b3c4d`。二次调用 `--owner-confirm <码>` 校验一致方放行；码与计划范围绑定——换任何单元组合即失效，当日后失效（重放窗口收敛到同计划同日，属可接受：同范围同意图）。
- **证据不进哈希**：两次调用之间 ns 清单天然会变，进哈希会死锁；证据是给人看的，每次出单现采现印。
- **取证失败 fail-closed**：ssh 只读取证不可得 → 确认单照出、证据栏记「未观测（原因）」、**仍 HOLD**（对齐 tidy「未观测三态」先例）。
- **定位声明**：回执码是「强制知情 + 强制停顿」的机制化，不是密码学授权——AI 技术上可自算回执码，防线在 skill 行为标准（machine-standards G7 节 [禁止] 未向人出示确认单前计算或猜测回执码）+ G6 留痕（确认单与回执记录落 AM_ITEMS，审计可查）。

**D5. 与既有门禁的叠加关系：闸门 on 时吸收 am_confirm，避免双确认**

provision 计划含环境级单元且闸门 on → 跳过能力集级 `am_confirm`（闸门的确认单 + 回执已覆盖，双确认即疲劳）；闸门 off 或计划无环境级单元 → `am_confirm` 维持现状但**文案后果化**（点名环境级单元与后果；[禁止]「幂等」单字表述）。G4 / G2 判定不动。

**D6. 兼容与分发**

`capabilities.tsv` 第 4 列可选、缺省空——旧三列格式继续可解析（provision-dag 守卫同步更新断言四列词表合法）。`.opencode/skills/**` 部署副本同 change 同步（`check_skill_copy_sync.py` 既有守卫覆盖）。`101.env` 显式落 `OWNER_GATE=on`（与缺省一致，落声明只为可发现性）。

## Risks / Trade-offs

- [闸门疲劳→机主机械点头] → 分类最小保守集（初版仅 `ensure-k8s` + 退役档）；ns 级回收不入闸门；确认单必须含租户证据让每次点头都有信息增量。
- [AI 自算回执码绕过人] → 见 D4 定位声明：机制目标是「不知情就无法继续」，事后可审计；标准层红线 + G6 留痕双兜底。
- [无人值守自动化被 HOLD 打断] → BREAKING 已在 proposal 声明；自动化场景由人显式 `OWNER_GATE=off`（机器级自主决定），缺省保守。
- [同日同计划重放] → 回执码含日期，窗口收敛一日；同范围重放视为同一授权，接受。
- [TSV 消费方漏改] → 第 4 列可选 + provision-dag 守卫断言词表；`owner-coverage` 闭集断言不新增动作（G7 无新 mech:op）。
- [首次触发时机敏感] → 101 集群 10-25 15:14 刚被重置、租户回迁中；本 change 落地后第一次含 `ensure-k8s` 的供给就会出单护住回迁数据——实现顺序上闸门代码先于任何供给动作合入。

## Migration Plan

随 skill 常规分发（`.opencode/skills/**` 同步 + 同步守卫验证）。无存量数据迁移；`101.env` 增一行显式声明。回滚 = revert 本 change 或 `OWNER_GATE=off`（后者即时生效，无需回代码）。

## Open Questions

（无——分类集合初版、回执绑定粒度、缺省方向均已定；收敛型重构与专用测试机为已声明非目标，另立 change。）
