# Tasks

> 上游说明：细化链技术方案层（`docs/technical/`）**不存在**——本 change 属常规修正（缺陷类根除 + 面转正），按 `./norms/AGENTS-project.md` §6.3「常规修正无技术方案层」显式标注该层缺失；架构层（`docs/architecture/README.md`）随本 change 同步。
>
> 文档映射（`./norms/AGENTS-docs.md` §三）：本仓**无** `docs/getting-started/` 与 `docs/user-guide/`；配置项与运行者口径按本仓既有落点 `docs/ops-skills-manual.md`（运行者手册）+ `docs/architecture/README.md`（架构层）承接，见任务 5.2。

## 1. 声明面转正（开关 + 镜像清单）

- [x] 1.1 编写测试 `skills/and-machine-manage/tests/registry-ui-surface.test.sh`：断言机器声明面含 `REGISTRY_UI` 开关（语义对齐 `MONITOR`），且 `lib/baseline.env` 镜像清单含 UI 镜像并 **pin 到具体 tag（[禁止] `:latest`）**；对当前仓执行应**失败**（未实现）（验证：测试文件落 `tests/`，执行退出非零＝预期红）
- [x] 1.2 实现声明面：`.opencode/machines/101.env` 增 `REGISTRY_UI=on`；`skills/and-machine-manage/scripts/lib/baseline.env` 纳入 UI 镜像（pin）；`prepare-runtime` 随制品预取（验证：1.1 断言转绿；`bash -n` 全量通过）
- [x] 1.3 文档：在 `skills/and-machine-manage/references/intents.md` 登记 `REGISTRY_UI` 开关语义（on/off 行为）并同步 `SKILL.md` 声明面（验证：两文档均含 `REGISTRY_UI` 的 on/off 语义）

## 2. 同源代理构造（能力单元拆分）

- [x] 2.1 编写测试：扩展 `tests/registry-ui-surface.test.sh`，断言 `scripts/provision/configure-registry-ui.sh` 以**同源代理**构造（含 `NGINX_PROXY_PASS_URL`，**不含** `REGISTRY_URL=`），且 `capabilities.tsv` 含 `ensure-registry-ui` 且 `pre=ensure-runtime`；执行应**失败**（验证：断言失败、退出非零＝预期红）
- [x] 2.2 实现构造：新增 `scripts/provision/configure-registry-ui.sh`（同源代理 + 幂等重建），从 `configure-runtime.sh` 移出 UI 段；`capabilities.tsv` 增 `ensure-registry-ui|ensure-runtime|configure-registry-ui`（验证：2.1 转绿；`bash -n` 过）
- [x] 2.3 更新 `tests/provision-dag.test.sh` 期望：纳入新能力单元与依赖边（偏序，[禁止] 固化为全序）（验证：DAG 测试通过、失败=0）

## 3. 判定项与条件播报

- [x] 3.1 编写测试：扩展 `tests/registry-ui-surface.test.sh`，断言 `scripts/checks/check.sh` 含 `registry-ui` **功能性**判定项（回环 `:${REGISTRY_UI_PORT}/v2/_catalog`），且 `configure-runtime.sh` 收尾**播报地址与判定项同源**（同一端口常量）；执行应**失败**（验证：断言失败、退出非零＝预期红）
- [x] 3.2 实现判定与播报：`check.sh` 增 `registry-ui` 项（活性 + 功能性）；`configure-runtime.sh` 收尾改为**条件播报**——仅判定通过才播报地址，否则标「未就绪 / 未验证」（验证：3.1 转绿；`bash -n` 过；否认时无可播报地址）
- [x] 3.3 文档：同步 `SKILL.md` 脚本表与义务章（新增 `configure-registry-ui` 单元与 `registry-ui` 判定项）（验证：`SKILL.md` 含两处新项）

## 4. 纪律（防复发不变量）

- [x] 4.1 实现不变量：`references/machine-standards.md` 补「机器域 [禁止] 未声明表面——对外可达端点 [必须] 四闭合（声明 + 能力单元 / 构造 + 判定 + 条件播报）；人面向表面 [推荐] 同源构造」，并**绑定 4.2 的确定性守卫**（验证：`python skills/_shared/tests/check_norms.py` 通过；不变量正文引用守卫路径）
- [x] 4.2 编写测试（负向）：`tests/registry-ui-surface.test.sh` 增负向用例——注入跨源构造（回填 `REGISTRY_URL=`）或删除判定项时，守卫须**失败**（验证：负向用例失败、退出非零）

## 5. 上游与文档同步

- [x] 5.1 文档：`norms/AGENTS-deploy.md` §二 机器供给枚举纳入人面向浏览器表面（与「监控」并列）（验证：枚举含该项；`python skills/_shared/tests/check_norms.py` 通过）
- [x] 5.2 文档：`docs/architecture/README.md`（A 线机器初始化产物枚举）与 `docs/ops-skills-manual.md`（运行者视角）同步该面口径（验证：两文档均含该面；与实现一致）

## 6. 集成验收（101）

- [x] 6.1 同步部署副本：`and update --yes` + `diff -rq skills/and-machine-manage .opencode/skills/and-machine-manage`（验证：IDENTICAL）；全量 `bash -n`（验证：失败=0）
- [x] 6.2 目标机验收：`101` 重跑供给（验证：全能力 PASS；二次执行幂等 no-op）→ `check` 的 `registry-ui` 为绿（验证：读面带 `registry-ui` PASS）→ 同源取目录成功（验证：`curl 127.0.0.1:5001/v2/_catalog` 返回仓库列表）
- [x] 6.3 开关验证：以 `REGISTRY_UI=off` 重跑，该面 no-op **且不播报**（验证：无 UI 容器与地址输出；判定记 SKIP + 原因）
- [x] 6.4 出测试计划与报告（`dev-notes/test-plans/declare-registry-ui-surface/` 与 `dev-notes/test-reports/declare-registry-ui-surface/`）（验证：计划与报告齐备、失败=0）
