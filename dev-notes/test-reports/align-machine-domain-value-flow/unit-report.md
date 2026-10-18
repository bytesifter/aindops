# 单元测试报告 align-machine-domain-value-flow

- 时间：2026-10-17
- 应用：andops
- 分支：游离 HEAD（opencode 沙箱 worktree，未具名分支）
- 档位（profile）：delivery
- 标准版本：1.2

## 摘要

- 用例数：121
- 通过：121
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 明细

| 测试脚本 | 用例数 | 结果 | 覆盖的任务 | 断言要点 |
|----------|--------|------|-----------|----------|
| `tests/version-defaults.test.sh` | 49 | pass | 2.1 / 2.2 | 11 个 B 类版本与镜像键缺失时供给脚本**非零退出**，提示文本含键名；`SANDBOX_VERSION` 为空默认故不适用 |
| `tests/machine-env-prefix.test.sh` | 43 | pass | 3.1 / 3.3 / 3.6 | `am_machine_env_prefix` 合成结果含全部机器域落点键；`provision.sh` 的 `AM_EXPORT` 含 `LOCAL_PATH_DIR` / `CACHE_DIR` / `STORAGE_CLASS` / `REGISTRY_DATA_DIR` |
| `tests/floor.test.sh` | 19 | pass | 3.2 / 3.4 | 落点键缺失时守卫 **fail-safe**（判据不可得 → 拒绝），不回落内置值 |
| `tests/storage-class.test.sh` | 10 | pass | 4.1 / 4.2 | `check.sh` / `configure-k8s.sh` 无 `local-path` 硬编码，均读 `STORAGE_CLASS`；声明缺失即非零退出 |
| 合计 | 121 | pass | — | 全部 exit 0 |

## 契约与规范一致性校验脚本（确定性）

| 脚本 | 结果 |
|------|------|
| `check_norms.py` | 通过（9 类判定全绿） |
| `check_no_loose_defaults.py` | 通过（默认常量散落 0 处命中，扫 34 文件） |
| `check_no_action_verbs.py` | 通过（共享契约动作动词 0 处命中） |
| `check_declaration_keys.py` | 通过（声明面空头键 0 缺失） |
| `check_base_definition.py` | 通过（基础定义不变量 0 处违规） |
| `bash -n`（全部 24 个 `*.sh`） | 通过 |

## 判据推演（本变更的实质判定面）

### D7 分类判据的实际裁决（含全扫描补充）

- 全扫描把 2.2 的 B 类之外**另 50 处** `A/C/D` 类字面兜底改 `:?`（15 文件），逐条仍过 D7 六问：不含变量、非机制闭集、非调用态、非局部变量、非派生式 → 判为「可迭代默认值」，来源唯一化。
- 保留判据（`:` 兜底仍存在但**非默认值**）：机制闭集 `FL_*_OPS`、调用态 `AM_*` / `AM_JSON`、局部变量（`${2:-}` / `${rc:-1}` / `${arg:-200M}` / `${intent:-未声明}`）、`HOST` 必填检查、`HAS_SECRETS`（有/无密钥属部署事实，非迭代默认值）、`${X:-}` 空值判空（`floor-set.sh`）。
- 派生式按第 6 问排除：`REGISTRY="${REGISTRY:-${HOST}:${REGISTRY_PORT:?...}}"`、`DNS_SERVERS`、`BUILD_HOST` —— 只有其字面分量（`REGISTRY_PORT`）进 `machine` 段。

### 机制甲的实际行为

- 脚本侧**不再有任何内置默认**；值由调用方读 `norms/agents-defaults.yaml` 的 `machine` 段后经 env 注入。
- 缺失表现：`configure-*` / `prepare-*` 立即以含键名的提示退出（可操作），而非静默取旧默认值 → 把「声明漂移」变成**硬失败**。
- 守卫侧（`floor.lib.sh`）取 fail-safe：落点键缺失 → 判据不可得 → 拒绝，而非按内置路径归类（避免把治理对象的归属判错）。

### 4.x 的 StorageClass 归面

- `storage_class: local-path` 落 `agents-defaults.yaml.machine`（唯一点）；`check.sh` 就绪判定与 `configure-k8s.sh` 默认注解/校验均读 `STORAGE_CLASS`。
- 声明非 `local-path` 时，就绪判定与注解按声明名进行——不再因名称不等于 `local-path` 而 FAIL。

## 备注

- 环境：无目标机、无 k8s 集群 → 上述用例均为**静态 + 合成行为**断言（不含真机供给），真机供给归系统内 / 端到端层。

## 本轮准出复跑（and-feature-qualify · 2026-10-17）

- 分支：`feature/align-machine-domain-value-flow`（提交 `1d6e2d9`）
- 用例数：178（shell 121 + Python 57）
- 通过：178
- 失败：0
- 覆盖率：未测量
- 结论：pass

| 套件 | 用例 | 结果 |
|------|------|------|
| `skills/and-machine-manage/tests/floor.test.sh` | 19 | pass=19 fail=0 |
| `skills/and-machine-manage/tests/machine-env-prefix.test.sh` | 43 | pass=43 fail=0 |
| `skills/and-machine-manage/tests/version-defaults.test.sh` | 49 | pass=49 fail=0 |
| `skills/and-machine-manage/tests/storage-class.test.sh` | 10 | pass=10 fail=0 |
| `skills/_shared/tests`（pytest） | 57 | 57 passed |
| `bash -n`（`skills/and-machine-manage/scripts/**/*.sh`） | — | 0 个语法失败 |

> 复跑结论与首轮一致（shell 121 例全绿）；Python 侧 57 例为本轮补录，覆盖 `_shared` 的 worktree 三件套与检查器。
