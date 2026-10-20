# Tasks

## 1. 机器域：派生与清单（skill 代码 + 测试）

- [x] 1.1 `scripts/lib/addressing.lib.sh` 增加「由 `HOST` 派生基域名」的单一实现，删除对独立 `BASE_DOMAIN` 值的依赖；`addressing_require_base_domain` 改为：缺 `HOST` 报错、出现 `BASE_DOMAIN` 键报「已退役」、派生值直接生成。验证：`tests/addressing.test.sh` 中新增用例通过（缺 HOST 非零 / 有 BASE_DOMAIN 键非零 / 正常派生放行）。
- [x] 1.2 在 `addressing.lib.sh` 增加清单内容生成与幂等判据（固定路径默认 `/etc/andops/addressing.json`，内容含 `schema_version` / `host` / `base_domain`）。验证：单元测试断言生成内容与 `host` / `base_domain` 取值。
- [x] 1.3 `scripts/provision/configure-addressing.sh` 在**同一次供给**中写出解析映射与清单；`addressing_ready` 增加「清单存在 且 `base_domain` ≡ 派生值 ≡ 同次写入映射」判定，任一不满足非零退出并给两个值。验证：离线测试覆盖「缺清单 fail-closed / 清单与派生不一致 / 清单与映射不一致 / 一致放行」。
- [x] 1.4 `tests/addressing.test.sh` 补齐上述用例并删除「命名域合法」的旧断言（`m101.lo` 不再合法）。验证：`bash skills/and-machine-manage/tests/addressing.test.sh` 退出 0。
- [x] 1.5 `references/machine-standards.md` §4.10 更新：基域名由 `HOST` 派生、供给发布机制中立清单、清单缺位 fail-closed、[禁止] 消费方依赖解析机制。验证：与 spec delta 逐条对照无遗漏，且 `check_norms.py` 通过。

## 2. 本仓声明面与默认值

- [x] 2.1 `.opencode/machines/101.env` 删除 `BASE_DOMAIN` 键；`norms/agents-defaults.yaml` 的 `machine.base_domain` 改为派生说明（`<HOST>.nip.io`）并新增清单落点默认值。验证：机器面 `grep -c '^BASE_DOMAIN='` 为 0；`check_declaration_keys.py` 通过。
- [x] 2.2 在 101 上执行一次供给（`configure-addressing` / `provision`），确认清单落盘且与解析映射一致。验证：目标机 `/etc/andops/addressing.json` 的 `host` = `192.168.56.101`、`base_domain` = `192.168.56.101.nip.io`；`addressing_ready` 退出 0。

## 3. 规范正文

- [x] 3.1 `norms/AGENTS-deploy.md` §4.1 改写：基域名 = `<HOST>.nip.io`（[禁止] 另行声明）、入口/消费方无参时按 §4.1 取清单、清单缺位 fail-closed；写明核对对象是**配置内容**（不触 §1.1），且**不是** §197 的跨面校验。验证：`check_norms.py` 通过；人工对照 §1.1 / §197 原文确认解释一致。
- [x] 3.2 同文件 §九 参数来源表与 §197 例外补「无参默认源 = 机器清单 / 由 `HOST` 派生」，删除 `BASE_DOMAIN` 作为可声明机器事实的表述。验证：`grep` 不再把 `BASE_DOMAIN` 列为机器面声明键；`check_norms.py` 通过。
- [x] 3.3 `.opencode/skills/**` 自装副本同步。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 退出 0。

## 4. 消费方兜底核对

- [x] 4.1 `skills/and-env-ready/scripts/checks/check.sh` 在 M0 增加一步：读机器清单，将入口 `check --json` 的 `host` 基域名后缀与清单 `base_domain` 比对；不一致 → M0 FAIL（原因含两个值），清单缺位 → FAIL（fail-closed）。验证：构造桩清单 / 桩 `check` JSON 的用例，覆盖一致 / 不一致 / 缺位三态。
- [x] 4.2 `skills/and-env-ready/references/readiness-standards.md` 同步新增判据与原因格式。验证：文档与 `check.sh` 实际输出一致（逐条对照）。

## 5. 外仓承接登记

- [x] 5.1 新建 `dev-notes/requirements/derive-base-domain-from-host/README.md`，登记 `mynewapi` / `myagent` 承接项，**按输入对象写**（删 `BASE_DOMAIN` 键、入口改读清单、重部署 ingress、清旧 `*.m101.lo`），不得只写「重部署 ingress」。验证：文件存在且逐项点名输入与动作。

## 6. 集成验证

- [x] 6.1 运行 `skills/_shared/tests/check_norms.py`、`check_skill_copy_sync.py`、`check_declaration_keys.py`、`openspec validate derive-base-domain-from-host --strict`，全部退出 0。
- [x] 6.2 在 101 上验证**机器侧**正向与反向：正向 `addressing_ready` 退出 0（清单 `host=192.168.56.101`、`base_domain=192.168.56.101.nip.io`，与解析映射一致）；反向篡改清单 `base_domain=m101.lo` 后 `addressing_ready` 非零且原因同时含清单值与派生值，随后恢复清单。验证：两组实际输出已留痕。入口侧 `check --json` 的 `host` 正向 / 篡改反向验收归下游 change（见 Workflow follow-up）。

## Workflow follow-up

- 收口后归档本 change，并确认 `and-machine-manage` 主 spec 已合并两条 requirement 变更。
- 下游 `mynewapi` / `myagent` 各自开 change 承接第 5 组登记项；未完成前本 change 的「漂移已消除」只在 andops 侧成立。
- 入口侧 `check --json` 的 `host` 正向 / 清单篡改反向验收，随下游入口改读清单一并执行（不在本仓）；本 change 只验机器侧 `addressing_ready`。
