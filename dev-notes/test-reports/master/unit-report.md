# 单元测试报告 master

- 时间：2026-10-18 13:12:43
- 应用：andops
- 分支：master
- 提交：`85c979a`（本轮收口末态；`origin/master` 同一提交）
- 档位（profile）：smoke
- 标准版本：1.9（skill 内部 `references/integration-standards.md`）

## 摘要

- 项数：43（pytest 110 + 确定性检查 7 + `openspec validate` 17 + `tsc` 1 + `bash -n` 1 + shell 套件 14）
- 通过：40
- 失败：3（均为 `and-machine-manage` shell 套件，**非本轮引入**，见「失败根因」）
- 覆盖率：未统计（项目未接入覆盖率工具，不计失败）
- 结论：**fail**（3 个红套件为上一轮并入 `align-machine-domain-value-flow` 的既有红态，本轮未变；按 `integration-standards.md` §九 不阻断收口，驱动新迭代）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 84 passed（退出码 0） |
| `python -m pytest skills/and-article-validate/tests -q` | pass | 26 passed（退出码 0） |
| `check_base_definition.py` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_no_action_verbs.py` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py` | pass | [4.2] 默认常量散落：0 处命中（扫 34 文件） |
| `check_skill_copy_sync.py` | pass | [4.4] 副本同步：0 处不一致 |
| `check_skill_residue.py` | pass | [skill-residue] 残留探测：0 处命中 |
| `check_skill_self_ref.py` | pass | [4.9] 自引用探测：0 处命中（本轮修复 5 处写死路径后转绿） |
| `check_norms.py .` | pass | errors 0 / warnings 0 |
| `openspec validate --all` | pass | 17 passed / 0 failed（另含 INFO：2 个 change 的 spec delta 预告归档拒绝） |
| `node cli/node_modules/typescript/bin/tsc --noEmit -p cli/tsconfig.json` | pass | 退出码 0 |
| `bash -n`（`skills/` + `.opencode/skills/` 全量） | pass | 82 文件语法检查，0 处失败 |
| `and-machine-manage/tests/addressing.test.sh` | pass | pass=27 fail=0 |
| `and-machine-manage/tests/cpu-quota-default.test.sh` | pass | PASS（本轮新增，冲突合成后按声明面口径重写断言） |
| `and-machine-manage/tests/floor.test.sh` | pass | pass=53 fail=0（本轮由 20 增至 53，合并两条用例集） |
| `and-machine-manage/tests/image-name-align.test.sh` | pass | PASS |
| `and-machine-manage/tests/machine-env-prefix.test.sh` | pass | pass=43 fail=0（新增键折叠后复跑） |
| `and-machine-manage/tests/observe-consistency.test.sh` | pass | pass=6 fail=0（本轮新增） |
| `and-machine-manage/tests/owner-coverage.test.sh` | pass | pass=26 fail=0（本轮新增） |
| `and-machine-manage/tests/prepare-configure-contract.test.sh` | pass | PASS |
| `and-machine-manage/tests/registry-ui-surface.test.sh` | pass | PASS（合并冲突合成后复跑） |
| `and-machine-manage/tests/storage-class.test.sh` | pass | pass=10 fail=0 |
| `and-machine-manage/tests/version-defaults.test.sh` | pass | pass=49 fail=0 |
| `and-machine-manage/tests/invariants.test.sh` | **fail** | pass=10 fail=1：`应用宿主数据归属=app` 期望 `app` 实得 `unknown` |
| `and-machine-manage/tests/provision-dag.test.sh` | **fail** | `--plan 无输出`（`provision.sh --plan` 非零退出） |
| `and-machine-manage/tests/observe-readonly.test.sh` | **fail** | 静态项 PASS；`观测执行失败或空（rc=1/1）` |

## 失败根因（3 项，同源，均非本轮引入）

三项在 `a2189a1`（本轮合并前 master）上同样为红，归因上一轮并入的 `align-machine-domain-value-flow`：

1. **入口直调被硬失败**：`scripts/lib/common.sh:17` 把 `DNS_SERVERS` 的 `:?` 断言放在 **source 期**，`machine.sh` / `provision.sh --plan` / `check.sh` 等入口直调在未注入时直接非零退出（`common.sh: line 17: DNS_SERVERS: 缺 DNS_SERVERS…`）→ `provision-dag` / `observe-readonly` 转红。
2. **不变量判据缺注入**：`scripts/lib/floor.lib.sh` 去掉了 `LOCAL_PATH_DIR` 字面回落（“缺失即不归类 → 保守拒绝”），而 `invariants.test.sh` 仍断言 `/opt/local-path-provisioner/pvc-abc` 归属 `app`，两者未同步 → `invariants` 转红。
3. **归因证据**：round-1 在并集态 `9db3f70` 上实跑同一批套件 11/11 绿；`invariants` / `provision-dag` 在该分支自身工作树同样为红（其准出报告未覆盖这 3 个套件）。

## 本轮对单元层的改动（合并合成，非修复性）

- `tests/floor.test.sh`：master 的 D3 落点 fail-safe 用例 + 分支的 G1 四态 / 非路径对象 / 声明面清单用例并存；依赖字面兜底的三条断言改为按声明注入（`LOCAL_PATH_DIR` / `CACHE_DIR` / `ANDOPS_HOME`）。
- `tests/cpu-quota-default.test.sh`：由「内联字面缺省」断言改为「声明面注入 + 缺失即失败」断言（含负向：内联缺省被拒）。
- `tests/{observe-consistency,owner-coverage}.test.sh`：按 `machine-standards.md` §4.9 改为自推导 skill 根路径。

## 关键风险

- **[高] 机器面入口直调回归（既有）**：`common.sh` source 期硬断言使 `machine.sh` 各动词在未注入机器域键时不可用；修复建议（新迭代）：把 `DNS_SERVERS` 的 `:?` 从 source 期下移到 `am_load_machine`。
- **[中] 不变量测试与设计未同步（既有）**：`invariants.test.sh` 需按新设计注入 `LOCAL_PATH_DIR`。
- **[中] 本轮并入两分支的测试证据强度**：A 分支证据齐（18/18，三层 pass）；B 分支无任何 test-plans / test-reports（8/24 任务）——smoke 档按「按需豁免」放行，属证据强度缺口，已记入收口报告。
- **[中] 两个 complete change 归档仍被 openspec 拒绝**：`fix-qualify-completeness-gate-determinacy`（`and-qualify`）/ `recast-and-machine-into-ai-native-capability`（`and-machine`）指向已改名退役的能力 ID（非本轮引入）。
- **[低] 本地残留**：`clever-planet` 目录删除被拒（Windows 文件锁）→ git 注册已注销、目录与 OpenCode 记录仍在；`swift-mountain` 保活（会话活跃 + 未固化合并态）。均交 `and-env-tidy`。

**说明**：`.opencode/andops.yaml` 声明 `env: skip` 仅跳过环境层，unit 仍跑；本轮 profile=`smoke` 即仅 unit。
