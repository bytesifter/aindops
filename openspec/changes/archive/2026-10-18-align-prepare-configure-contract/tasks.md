# Tasks

> 上游说明：细化链技术方案层（`docs/technical/`）**不存在**——本 change 属常规修正（契约对齐 + 失败语义加固），按 `./norms/AGENTS-project.md` §6.3「常规修正无技术方案层」显式标注该层缺失；架构层（`docs/architecture/README.md` §5）随本 change 同步（见 3.3）。
>
> 文档映射（`./norms/AGENTS-docs.md` §三）：本仓**无** `docs/getting-started/` 与 `docs/user-guide/`；本次为**域内行为加固**（无对外接口 / 配置变更），文档落点为 `docs/architecture/README.md` §5 关键契约（见 3.3）；其余为 skill 内部标准与手册（`references/`、`SKILL.md`，见 3.1/3.2）。

## 1. 准备段失败语义（fail-closed）与判据一致

- [x] 1.1 编写测试 `skills/and-machine-manage/tests/prepare-configure-contract.test.sh`：断言各 `prepare-*.sh` 中 `am_dl` 失败**不被吞**（[禁止] `|| log` 与 `|| { log …; exit 0; }` 形态），且 `prepare-monitor` 的 `node_exporter` / `prometheus` 具备"已缓存 / 机器已具备"**合法豁免**分支；对当前仓执行应**失败**（验证：测试落 `tests/`，退出非零＝预期红）
- [x] 1.2 实现：`prepare-runtime` / `prepare-k8s` / `prepare-helm` / `prepare-buildkit` / `prepare-monitor` 的制品准备失败改为 `die`（[禁止] 以警告吞掉），保留"已缓存 / 已具备"豁免（验证：1.1 对应断言转绿；`bash -n` 全量通过）
- [x] 1.3 实现：`prepare-monitor` 的 `node_exporter` / `prometheus` 补 `bl_satisfied` 判据（对齐同文件 `grafana` 与 `prepare-runtime` / `prepare-k8s`）（验证：1.1 的豁免分支断言转绿）

## 2. 配置段：稳定性校验前置 + 判据自洽

- [x] 2.1 编写测试：扩展守卫，断言 `configure-monitor` 的稳定性校验（`bl_cache_has` / `bl_satisfied`）行序**先于**其破坏性动作（`mt_stop_monitor` / `rm -f /usr/...` / `rm -rf /etc|/var`）；执行应**失败**（验证：断言失败、退出非零＝预期红）
- [x] 2.2 实现：`configure-monitor` 判据前置为**三态**分支——缓存就绪→清理 + 从缓存装；缓存缺但已具备→**保留现版本**（不清理安装物，仅重写单元 / 配置）；两者皆无→`die` 且**不动任何东西**（验证：2.1 转绿；`bash -n` 过；"保留现版本"分支可达）
- [x] 2.3 编写测试（负向）：守卫负向用例——注入"吞失败"（回填 `|| log`）或"校验后置"（把判据挪到清理之后）时，守卫须**失败**（验证：两条负向用例均失败、退出非零）

## 3. 契约不变量、守卫绑定与文档

- [x] 3.1 实现：`references/machine-standards.md` §四 新增「4.8 prepare↔configure 契约」不变量（准备失败不得静默；破坏性动作 [必须] 先校验前提），并**绑定** 1.1 的确定性守卫（验证：`python skills/_shared/tests/check_norms.py .` 通过；不变量正文引用守卫路径）
- [x] 3.2 文档：`SKILL.md` 的义务与脚本表同步（prepare 段失败语义、契约不变量、新守卫）（验证：`SKILL.md` 含三处新项）
- [x] 3.3 文档：`docs/architecture/README.md` §5「关键契约（缝合点）」补「**制品准备缝**（prepare↔configure）」（验证：该小节含制品准备缝；与实现一致）

## 4. 集成验收（101）

- [x] 4.1 同步部署副本：`and update --yes` + `diff -rq skills/and-machine-manage .opencode/skills/and-machine-manage`（验证：IDENTICAL）；全量 `bash -n`（验证：失败=0）；全量 `tests/`（验证：失败=0）
- [x] 4.2 不倒退验证（受控故障注入）：令制品不可得（空缓存 + 断源）跑 `provision`，断言准备段 **FAIL 即停**、其后的 configure **未执行**（能力日志无对应项）、`101` 监控三件套状态**与运行前一致**（验证：能力日志与运行前后 `systemctl is-active prometheus node_exporter grafana-server` 一致）
- [x] 4.3 正常路径：制品可得时跑通 `provision`（验证：`ensure-monitor` PASS、监控三件套 `active`；二次执行幂等 no-op）
- [x] 4.4 出测试计划与报告（`dev-notes/test-plans/align-prepare-configure-contract/` 与 `dev-notes/test-reports/align-prepare-configure-contract/`）（验证：计划与报告齐备、失败=0）
