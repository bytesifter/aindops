# Tasks

## 1. 前置裁决与契约冻结

- [x] 1.1 向用户复核 D7（`~/.andops/repos/<project>.git` 归属）：确认「机器域，仅退役清」或改为「git 域只读」；记录裁决结论（验证：结论写入 `design.md` D7 的最终态，供后续 G1 判据与孤儿档引用）
- [x] 1.2 冻结对外契约基线：记录 `check.sh` 就绪语义（exit 0 = 就绪）与 `.opencode/machines/` 声明面 schema 为**不变**输入（验证：在 change 内落一份基线说明/引用，供后续步骤对照；改动面清单不含二者）
- [x] 1.3 盘点改造面：列出 `skills/and-machine/**` 现有脚本 → 目标形态映射表（哪些改、哪些停用、哪些新增），确认无遗漏（验证：映射表覆盖 `scripts/**` 全部文件）

## 2. 不变量地板（确定性，先于写动作）

- [x] 2.1 新增地板库 `skills/and-machine/scripts/lib/floor.lib.sh`：定义六道护栏判定函数（G1 单一归属 / G2 可逆性 / G3 组件路由 / G4 确认 / G5 入口 / G6 留痕），纯函数、零写动作（验证：`bash -n` 通过且函数仅返回判定，不发命令）
- [x] 2.2 实现保护集合的**机器自证推导**：`systemctl show '*' -p StateDirectory,DataDirectory,LogsDirectory` 叠加 `baseline.env` 与运行时自省（`kubectl` ns/pv、`nerdctl` 镜像引用、`git` 分支存在性）（验证：在 `101` 只读跑一次，输出含 `/var/log/journal`、`/var/lib/buildkit`、`/var/lib/containerd` 等，且不含 `LOCAL_PATH_DIR` 下有 PV 的宿主目录）
- [x] 2.3 把地板库挂入 `am_pipe_payload` 目标侧前奏（`lib/common.sh`），使 observe 与 act 共用（验证：任一带前奏的 payload 内可调用地板函数且 `bash -n` 通过）
- [x] 2.4 为地板写单元测试：对构造的目标/机制组合断言 G1–G6 判定（含"未知默认保守拒绝"）（验证：测试脚本全绿、失败=0）

## 3. 观测面 observe（只读）

- [x] 3.1 以 `observe` 取代 `analyze/analyze.sh`：输出**关系图证据**（服务↔数据、镜像↔pod、路径↔持有者、来源线索），锚点含静态根与**服务自证根**（`systemd` 等）（验证：在 `101` 只读运行，输出含 `/var/log/journal`（机器域）与 `/var/log/pods`（应用域）且标注域）
- [x] 3.2 落实域判定：含 **git 域**（`~/.andops/repos|worktrees`）；**未归类 → 停下报告**（[禁止] 静默归 app）（验证：对 `/root/dns-101.sh` 类无来源线索项，输出标为"未归类 → 停下报告"）
- [x] 3.3 只读清单携带 **owner 标签**（机器 / 入口 / 看管 / 人）与**建议机制 + 可逆性**（验证：对 `101` 运行，`accept/`、`myagent/`、`/var/log/pods` 标为入口，`.andops` 标为 git/看管或机器（依 D7））
- [x] 3.4 观测只读性测试：断言观测路径不产生任何目标机写动作（验证：以只读探针/命令白名单断言，或对比运行前后目标机状态哈希一致）

## 4. 执行面 act（机制闭集 + 护栏）

- [x] 4.1 新增 `act` 入口：以结构化三元组（机制, 操作, 目标）表达，机制限 `fs` / `service` / `package` / `runtime` / `cluster` / `git`；`mech`+`op` 派生命令，[禁止] 外部拼 shell（验证：`--help` 列出六机制与各自 op；未知机制/op 报错退出非零）
- [x] 4.2 act 接入 G1–G6：每个动作先过护栏，命中拒绝则不动并报告；不可逆类拒绝并交人（验证：构造"目标=应用镜像/他人对象"用例 → 拒绝；"目标=组件数据 + mech=fs" → 拒绝并提示组件机制）
- [x] 4.3 实现组件原语路由：`service`（含 `journalctl --vacuum-*`）、`runtime`（`rmi` / `prune`）、`cluster`（`delete-ns` / `reset`）、`git`（`worktree-remove`，禁 `--force`）（验证：在 `101` 对构建缓存执行 `runtime prune` 成功，且未直删 `/var/lib/buildkit`）
- [x] 4.4 act 留痕（G6）：每个动作产出 `{对象, owner, 可逆性, 机制, 操作, 目标, 依据, 结果}`（验证：动作报告字段齐备；人为缺字段时动作失败）

## 5. 回收意图承接（7 档 → 意图 + act）

- [x] 5.1 选择型意图（purge / buildcache / hygiene / logs / orphans / cleanup-legacy）改为"意图 + AI 组合 act"，删除各自硬编码原语（验证：请求"回收构建缓存/清理机器预留"经 act 完成，报告走机制字段）
- [x] 5.2 新增日志回收（意图 `logs`）：经 `journalctl --vacuum-*`；`/var/log/pods`、`/var/log/containers` 恒为应用域只读（验证：`101` 上回收 journal 后 `journalctl --disk-usage` 下降，pods/containers 未被触碰）
- [x] 5.3 过程型意图（reset-cluster / decommission）改为"带前置条件的意图"，顺序由 `pre` 表达而非固化脚本（验证：意图定义含 `pre`（如"初始化 pre = 不存在 admin.conf"），无 `pre` 冲突时允许 AI 排序）
- [x] 5.4 依 D7 收敛孤儿目标机工作树处理：有主（分支在）不碰、无主交孤儿处理；[禁止] `-D` / `--force`（验证：构造"有主 worktree"用例 → 不动；"无主 worktree" → 报告并可回收）

## 6. 供给能力单元化与日志策略

- [x] 6.1 把供给/修复合并为**能力集**（`ensure-network` / `ensure-runtime` / `ensure-k8s` / `ensure-helm` / `ensure-buildkit` / `ensure-monitor` / `ensure-artifacts` / `ensure-kubelet-autostart`），每个声明 `pre` 与幂等语义（验证：能力清单含 `pre`；重复执行第二遍全 no-op）
- [x] 6.2 `configure-k8s-verify` 并入 `check`（谓词）（验证：`check` 覆盖原 verify 的判定项；无独立 verify 写步骤）
- [x] 6.3 供给期写入 `journald` 容量上限（新 `configure-logging` 或等效），与既有 buildkit GC 策略对称、幂等（验证：`101` 上 `journald.conf.d` 落上限；重复执行内容一致）
- [x] 6.4 供给 DAG 校验：断言 `pre` 集合覆盖真依赖（containerd 先于 k8s/buildkit；registry 先于 seed；DNS 先于下载）（验证：拓扑排序产物满足全部 `pre`；构造违背 `pre` 的计划被拒绝）

## 7. 文档与标准改写

- [x] 7.1 改写 `skills/and-machine/references/machine-standards.md`：§七（域函数 / 白名单 / 原语表）退场，替换为**不变量地板 + observe 契约 + act 契约 + 判断指令**；保留 §一–§四（定位 / 分工 / 配置 / 供给修复能力面）（验证：正文无"域函数 if-else / 白名单 / 类型→原语表"；含六护栏与机制闭集）
- [x] 7.2 改写 `skills/and-machine/SKILL.md`：义务从"档位枚举"改为"观测/执行/地板/能力单元"；更新入参（意图词汇取代档位枚举）与反触发（验证：`SKILL.md` 正文各章齐备，含机制闭集与不变量地板；frontmatter `version` 递增）
- [x] 7.3 更新 `docs/ops-skills-manual.md` 中 `and-machine` 运行者视角（若有），使命令示例与新形态一致（验证：手册中的示例命令可原样运行）

## 8. 同步与打包

- [x] 8.1 运行 `and update`（或等效）再生 `.opencode/skills/and-machine/**` 与 `.opencode/commands/and-machine.md`（验证：`diff -rq skills/and-machine .opencode/skills/and-machine` 无差异；命令文件不含档位枚举残留）
- [x] 8.2 全量 `bash -n` 与静态检查：`skills/and-machine/scripts/**` 全部脚本（验证：`bash -n` 全通过、失败=0）

## 9. 集成验证（属性测试，非示例序列）

- [x] 9.1 不变量属性测试（`101` 只读或受控）：无应用镜像被删 / 无组件数据被 fs 删 / 无 git·他人对象被碰 / 每步有留痕 / 不可逆动作未自动执行（验证：属性测试全绿）
- [x] 9.2 幂等属性测试：对同一意图重复执行（供给与回收各一），第二遍全 no-op（验证：第二遍报告无写动作、状态哈希一致）
- [x] 9.3 端到端：对 `101` 执行一次"意图驱动"的回收（含日志）与一次"意图驱动"的供给/修复，产出机器可读报告（验证：报告 owner/机制/依据/结果字段齐备；`check` 就绪语义不变）
- [x] 9.4 按 `./norms/AGENTS-test.md` 出测试计划与报告（`dev-notes/test-plans/`、`dev-notes/test-reports/<change>/`）（验证：计划与报告齐备，失败=0）
