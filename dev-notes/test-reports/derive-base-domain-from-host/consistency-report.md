# change↔代码一致性核对 derive-base-domain-from-host

- 时间：2026-10-19 23:28:00
- 分支：feature/derive-base-domain-from-host
- 档位（profile）：delivery
- 核对对象：`derive-base-domain-from-host`（前置门禁口径重取，列表非空）
- 核对方式：读 change 产物（proposal / design / delta spec / tasks）+ 代码检索 + `openspec status` / `instructions apply`（只读）
- **可复核 CRITICAL 数：0**

## 摘要

| 维度 | 状态 |
|------|------|
| 完整性（Completeness） | 15/15 任务；1 MODIFIED + 1 ADDED + 1 REMOVED 需求均有落点 |
| 正确性（Correctness） | 2/2 ADDED/MODIFIED 需求已映射到实现；1 REMOVED 已确认行为消失 |
| 一致性（Coherence） | 设计 D1–D7 与实现一致；入口侧为已声明的下游承接项 |

## 需求映射

### MODIFIED 外部入口基域名的泛解析供给

- `skills/and-machine-manage/scripts/lib/addressing.lib.sh:28`：`addressing_derive_base_domain()` 为 `<HOST>.nip.io` 唯一派生点。
- `addressing.lib.sh:32-51`：守卫要求 `HOST`、拒绝退役键 `BASE_DOMAIN`、校验派生域。
- `addressing.lib.sh:54-71`：映射 / dnsmasq / resolved 内容均由 `ADDR_BASE_DOMAIN` 生成。
- `skills/and-machine-manage/scripts/provision/configure-addressing.sh:19`：供给前置守卫；`:59-67`：同次写入寻址清单。
- `norms/AGENTS-deploy.md:117-121`、`skills/and-machine-manage/references/machine-standards.md §4.10`：规范同步。
- 场景覆盖：泛解析覆盖、缺 HOST 报告、禁止另行声明、幂等、解析属基础设施、验收以配置内容为准 —— 均由 `tests/addressing.test.sh` 覆盖。

### ADDED 机器寻址清单与派生一致性

- `addressing.lib.sh:84-100`：清单内容生成与幂等判据（`schema_version` / `host` / `base_domain`）。
- `addressing.lib.sh:150-178`：清单核对（缺位 / host / 派生值 / 与映射一致），失败给两值。
- `addressing.lib.sh:194-201`：`addressing_ready` 纳入清单核对（fail-closed）。
- `norms/agents-defaults.yaml:204`：清单落点默认值。
- `skills/and-env-ready/scripts/checks/check.sh:347-378`：消费方 M0 同源核对（D7）。
- 场景覆盖：清单随供给发布、缺位 fail-closed、派生不一致、不得成为第二份真相 —— 均由 `tests/addressing.test.sh` 与 `and-env-ready/tests/read-face-contract.test.sh` 覆盖。

### REMOVED 外部入口基域名的自指一致性

- 代码检索：`addressing_bound_address` 与自指一致性守卫已从 `addressing.lib.sh` 移除；`grep '自指'` 在 `norms/` / `skills/` 仅命中无关文本（`AGENTS-openspec.md:13`、`worktree_merge_check.py:76`）。
- 结论：被移除的行为已不存在；`BASE_DOMAIN` 键出现时改为「已退役」硬错误。

## Findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

1. **proposal 的清单形状与 design/spec 不一致**（可复核）：`openspec/changes/derive-base-domain-from-host/proposal.md:14` 写 `{host, base_domain, served}`；`design.md` D3 与 delta spec 的 ADDED 需求只要求 `{schema_version, host, base_domain}`，实现也按后者。建议下次编辑 proposal 时删去 `served`，避免读者误判清单契约。
2. **「供给只写机器域」场景无专门用例**（可复核）：`configure-addressing.sh` 的写落点只有 `ADDR_CONF_FILE` / `ADDR_DNSMASQ_CONF` / `ADDR_RESOLVED_FILE` / `ADDR_MANIFEST_FILE`（均为机器域），但 `tests/addressing.test.sh` 未对该负向不变量做静态断言。属覆盖提示，不阻断。

## 验证限制

- **入口侧 `check --json` 行为不在本仓**：`design.md` Migration Plan 第 5 条与 `tasks.md` Workflow follow-up 已把入口改读清单列为下游承接项；本核对只覆盖 andops 侧（机器域 + 消费方 `and-env-ready`）。
- 主 spec `openspec/specs/and-machine-manage/spec.md` 仍保留归档前旧文本，属预期（archive 时合并 delta）；未将其作为行为证据。

## 判定

无可复核 CRITICAL，准出闭环继续。2 条 SUGGESTION 记账，不阻断。
