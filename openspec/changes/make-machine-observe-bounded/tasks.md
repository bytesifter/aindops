# Tasks

> 单元测试约定：`tests/*.test.sh` 自包含、失败=0 方为通过；实现任务完成后 [必须] 运行对应测试确认通过。
> 环境依赖项（真机 101）单独标注，按声明面注入 env 后隔离运行。

## 1. 声明面新键与转发链

- [x] 1.1 编写测试并实现：`machine-env-prefix.test.sh` 键集断言纳入 `OBSERVE_SECTION_TIMEOUT`（新增「lib 原语默认值」小节落位），实现 `common.sh` 的 `AM_MACHINE_ENV_KEYS` 增键转发。验证：`bash skills/and-machine-manage/tests/machine-env-prefix.test.sh` 退出码 0。
- [x] 1.2 实现声明面补值：`norms/agents-defaults.yaml` 的 `machine` 段「阈值与策略」小节新增 `observe_section_timeout: 60`；`.opencode/machines/101.env` 补 `OBSERVE_SECTION_TIMEOUT=60`。验证：两侧值就位，注入 env 后 `machine-env-prefix` 前缀输出含该键。

## 2. ssh 死连检测

- [x] 2.1 编写测试：`machine-env-prefix.test.sh` 新增断言——`ssh.sh` 默认 `AM_SSH_OPTS` 含 `ServerAliveInterval` 与 `ServerAliveCountMax`（离线文本断言）。
- [x] 2.2 实现死连检测：`ssh.sh` 的 `AM_SSH_OPTS` 默认值追加 `-o ServerAliveInterval=5 -o ServerAliveCountMax=2`。验证：2.1 断言通过、套件退出码 0。

## 3. 观测有界化与投影（observe.sh）

- [x] 3.1 编写测试：`observe-readonly.test.sh` 静态腿新增模块文本断言——payload 消费 `OBSERVE_SECTION_TIMEOUT`（含缺键 `:?` fail-fast 形态）、`szof` 经 `timeout` 包裹、`--no-size` 参数与 usage 声明存在（离线）。验证：断言就位后先红后绿可判（红态已演示：3 条 FAIL；实现后全 PASS）。
- [x] 3.2 实现有界与投影：`observe.sh` 新增 `--no-size`（`szof` 短路空串、shape 不变）；默认模式 `szof` 包 `timeout "${OBSERVE_SECTION_TIMEOUT}"`、目标侧 `command -v timeout` 守卫、超时记 `?` 并累计 truncated；payload 侧 `: "${OBSERVE_SECTION_TIMEOUT:?缺 OBSERVE_SECTION_TIMEOUT：见 norms/agents-defaults.yaml 的 machine.observe_section_timeout（由调用方注入）}"`（仅默认模式要求，投影模式不依赖）；`--json` 增 meta（mode / elapsed_sec / truncated）。验证：3.1 断言全绿；`bash -n` 通过。
- [x] 3.3 真机验收（环境依赖，显式激活）：`AM_TEST_MACHINE=101` 注入声明面 env 后，`AM_TEST_OBSERVE_BEHAVIOR=1 bash skills/and-machine-manage/tests/observe-readonly.test.sh` 退出码 0——preflight 秒级、`--no-size` 双扫描 path 集合一致、meta 含 mode/elapsed；默认模式抽验 truncated 语义（可构造超小段界值）。验证：套件 rc=0 且输出含分类标记；耗时记录进证据。（实测：激活套件 60s / 基线 450s；`meta.elapsed_sec≈26s`；`OBSERVE_SECTION_TIMEOUT=3` 抽验 → `containerd => ?`、`meta.truncated=1`，本地计数与载荷一致。实施追加修复：`machine.sh` 补 `--no-size` 透传、`floor-set.sh` 的 `fl_live_ns` 快照缓存、observe 本地汇整零 fork 化（`esc_into`）、`buildctl du` 纳入段界、truncated 计数 grep 改括号形式——MSYS grep 的 ERE `\|` 语义不稳。）

## 4. 测试证明换轨（observe-readonly 结构改造）

- [x] 4.1 编写测试：allowlist 负向用例——生成 `observe.sh` 临时副本并注入写命令（如 `rm -rf`），静态腿对其断言转红；正向用例对真模块 allowlist 全绿（离线，负向用临时文件、不触真模块）。
- [x] 4.2 实现换轨：静态腿 allowlist（命令头白名单 + `fl_*` / `am_*` / `bl_*` 库函数白名单，deny-list 保留）；行为腿改为 `AM_TEST_OBSERVE_BEHAVIOR=1` 显式激活——未激活输出 `SKIP 行为腿（显式激活）` 且套件退出码 0，激活时 preflight（`am_load_machine` 缺键 → `env_missing`；`am_ssh_reachable` 不可达 → `env_unreachable`）后以 `--no-size` 双扫描比对。验证：无激活离线跑套件 rc=0 且含 SKIP 行（已验）；4.1 负向用例转红（已验：rm 被拒）、正向全绿。
- [x] 4.3 更新契约与部署副本：`machine-standards.md` §4.4 增补——观测段界与 `--no-size` / meta 语义、`?` = 「未测得」、新观测命令 [必须] 同步申报 allowlist、行为腿激活义务（机器域验收轮 [必须] 激活一次；观测模块被改动的迭代轮，测试计划 [必须] 声明激活）；`.opencode/skills/and-machine-manage/` 部署副本同步全部改动文件（observe.sh / ssh.sh / common.sh / machine-standards.md / tests 两个套件）。验证：`python -m pytest skills/_shared/tests -q` 全绿（112 passed，含 `check_skill_copy_sync` 守护）；`docs/ops-skills-manual.md` 对观测面的描述核对无需变更（能力面枚举未变，核对结论记录于提交说明）。

## 5. 全量回归

- [x] 5.1 全量单元一条命令跑完为绿：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）+ 15 个 shell 套件（按声明面注入机器域 env；`observe-readonly` 默认形态离线秒级）+ CLI `cd cli && npm test`。验证：退出码 0、无新增失败；`observe-readonly` 耗时对比基线（18 分钟 → 秒级）记录留档。（实测：pytest 112 + 26 全过；shell 15/15 rc=0 整批 74s，`observe-readonly` 默认形态 **2s**；CLI 100/100。基线对比：unit 全程 18 分钟 → 本轮全部单元层 ≈ pytest 50s + shell 74s + CLI 26s ≈ **2.5 分钟**；激活态 observe-readonly 60s / 基线 450s，单跑 26 分钟黑盒消除。）

## Workflow follow-up

- 本 change 完成后由上层治理状态驱动准出与归档（不在 tasks 内指派）。
