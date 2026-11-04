# deploy/ — 部署域（零工作负载入口）

andops 自身的构建部署域：定义零工作负载项目如何经标准入口 `deploy/deploy.sh` 在目标机完成「先测试、后构建」的完整链路——空清单构建、仅建 ns 的部署、以共享 runner 镜像 Job（挂载 worktree、零镜像构建）承载分层测试、ns 幂等生存期与证据产出。

> 本文件是入口契约的项目落点（`openspec/config.yaml` context「项目实现」节指入）。跨项目动词接口与就绪三态见 `norms/AGENTS-deploy.md`；验证执行顺序的唯一权威见 `skills/_shared/references/verification-pipeline.md`。

## 目录

| 路径 | 内容 |
|------|------|
| `deploy.sh` | 标准入口（动词见下表；动词与退出码的跨项目契约见 `norms/AGENTS-deploy.md` §三） |
| `project.yaml` | 项目部署声明（应用面 + 被测单位义务清单 `test_units`） |
| `envs/` | 部署环境声明 |
| `tests/` | 分层测试的入口侧编排（ns Job 定义等） |

## 入口动词契约（零工作负载）

生产镜像清单为空——本域不构建、不部署任何应用镜像。

| 动词 | 行为 |
|------|------|
| `build` | 幂等成功且不产出任何镜像，不触发镜像构建 |
| `up` | 仅幂等确保目标 ns 存在，不部署任何工作负载 |
| `check --json` | 按就绪读面契约产出；凭据缺失时 `overall=fail` + reason |
| `test --layer` | 分层测试（unit / systest / e2e）；`--layer static` 执行 `static_checks` 静态检查（证据落 `latest/checks/`，不属测试层） |
| `smoke` | 只回答 ns 与入口自身存活 |
| `recycle` | 幂等回收 ns 与派生 tag；对同一分支重复执行无副作用、退出码 0 |

e2e 层为部署域全动词演练：按 `build → up → check → smoke → recycle`（幂等重入）完成链路并产出整项目一份端到端证据。

## 流水线顺序与 ns 自举

- 偏序 `unit < build < up < systest < e2e`；任一后续步执行前其全部前置步已满足（唯一权威：`skills/_shared/references/verification-pipeline.md` §一 / §二）。
- `test --layer unit` 可在 `build` / `up` 之前独立执行：自行幂等确保目标 ns 存在（不要求 `up` 先行），不依赖任何生产镜像或部署产物。
- 失败即停：单元阶段失败不进入 `build`；任一选中步 fail 后续选中步不执行（`verification-pipeline.md` §三）。

## 测试执行载体（共享 runner 镜像 Job）

- unit / systest 在目标环境 ns 内以 Job 执行——unit 为**双 Job**（python runner 跑仓库运行时 pytest 双目标：`skills/_shared/tests` + `skills/and-article-validate/tests`，单 junit；node runner 跑 CLI 套件：`npm ci` → `npm run build` → `node --test`）；被测代码以挂载方式取自本分支的目标机 worktree（入口自身工作目录），全程零镜像构建。
- 各层执行对象（spec_apps）由 `project.yaml` 的 `test_units` 声明派生（schema：`norms/AGENTS-deploy.md` §10.1；义务口径：`norms/AGENTS-test.md` §1.1）；`--app` 过滤须为负有该层义务的已声明单位，未声明即快速失败。`summary.json` 键 `unit` = 被测单位（e2e 整项目一份，记 `null`）。
- 执行载体为机器域预热的**共享测试 runner 镜像**（python / node 栈，自本地 registry 拉取；供给与就绪判定归 `and-machine-manage`）。runner 镜像属**测试基础设施平台件**：不出现在任何项目的构建 `FROM` 或镜像清单中，不适用 ns 启发式的应用镜像删除口径。
- Job 只产出 junit 与原始计数；`summary.json` 的 `status` 由收集方派生。systest 层的 shell 套件经同一载体执行（含机器声明面 env 注入）。CLI Job 的 `npm ci` 属**被测前置**：失败记 `runner rc=2` → `status=not_executed`（区别于被测行为失败 `rc=1` → `fail`）。
- 共享 runner 镜像在本地 registry 不可达时，该层执行显式失败并报告缺失的镜像引用；不以等待超时或静默跳过替代。
- e2e 演练末步在**宿主侧**执行入口契约测试（`deploy/tests/entry-contract.test.sh`：runner 容器无 kubectl；`AM_CONTRACT_GUARD=1` 置位防递归），兼作 e2e 证据布局（`latest/e2e/` 无被测单位段）的永久回归守卫。
- `--layer static` 按 `project.yaml` 的 `static_checks` 声明逐条执行（每项绑定一个被测单位，复用其 `carrier`）；命令在 `/work` 下以 `bash -c` 执行、仅凭退出码判定，产物落 `/out/checks/<name>.json`，收集方补 `code_fingerprint` 后写 `latest/checks/<name>.json`。静态检查**不是测试层**：不产出 `summary.json`，不进其 `counts`（判定口径：`norms/AGENTS-test.md` §4.4）。未声明或显式空列表 -> 无事可做、退出 0。

## 就绪与证据

- 目标机不可达或 runner 镜像缺失时，经 `test` 产出 `status=not_executed` 的证据并写明原因；不回退到执行机本地执行（执行机薄基线，见 `norms/AGENTS-deploy.md`），不以文件缺省表达未执行，不在执行机上安装或调用任何项目工具链补跑。
- 证据形状与落点唯一权威：`norms/AGENTS-test.md` §3.2（机器读面 + 人读面，收集方判定）。

**最后更新**：2026-10-25
**版本**：1.1
