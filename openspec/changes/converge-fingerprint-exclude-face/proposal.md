# Proposal：指纹排除面收敛——记账面出树 + 规范-实现单一权威

## Why

两个已登记缺陷同吃一张排除面且互相放大（本批派发 F-93 + F-79，承接 `2026.11.23-converge-fingerprint-exclude-face`）：

- **F-93（P0，总分 69）**：`openspec/changes/<活跃>/tasks.md` 不在指纹排除面——「取证 → 勾任务」是迭代每轮必做动作（D2=5），计入指纹使每轮取证后勾任务必过期 → 全量重验成结构性保证（myagent 实测代码零变更纯重验 ~49 分钟 / 轮；andops 侧同型 ~12 分钟 × 2 层）。且排除面**规范-实现分叉**：`norms/AGENTS-test.md` §3.2 明文「`docs/` 保持计入」，实现 `FINGERPRINT_EXCLUDES` 已排除 `docs` / `articles`（F-27 关闭行，ce82e525）——同一排除面两权威各说各话，给两侧对拍埋二次漂移风险。
- **F-79（P1，总分 66）**：迭代 `lifecycle.json`（C 表运行时清单）不在排除面——qualify 的 C 表对齐（D 表写入）使既有证据指纹失效，「取证 → 写表 → 证据失效」成自指循环（实测两次漂移 `8c05c320` → `9b79500d` → `037d5b02`、两轮重取证）。
- **并行迭代使能缺口**：多批并行迭代下，master 侧台账（`dev-notes/issues.md` / `backlog.md`）由其他批的 dispatch 提交改动；计入指纹则各批 admit 面的 master 指纹互踩（错并行先例 F-132 的台账冲突是同族现象）。

**为什么是现在**：实现侧注释（`skills/_shared/worktree_merge_check.py:334`）早已声明扩面政策——「considered-deferred：`openspec/changes/` 活跃目录与台账单文件同性质，**无实测失败不扩，出现即扩**」。F-93 / F-79 即该「实测失败」，扩面条件按既定政策成立。同时 F-139 已交付 `fingerprint_scheme` 三态可比 + bootstrap 双指纹通道，上次撤池根因「指纹口径不可观测」已修（原 change `converge-fingerprint-exclude-face` 于 2026-11-21 撤出回池，master 期望 `e4daaf0` / 分支期望 `a2cdfab` vs 证据 `901f4ce` 三方不可诊断），本轮重提具备可观测基础。

## What Changes

- **排除面增量（记账面出树）**：`FINGERPRINT_EXCLUDES` 增 `tasks.md` / `lifecycle.json` / `issues.md` / `backlog.md` 四个路径段——进度勾选、运行时清单、治理台账是记账产物，不是被测与一致性对象。
- **规范-实现单一权威化**：改写 `norms/AGENTS-test.md` §3.2「代码指纹」条为与实现一致的单一口径——追认 `docs` / `articles` 排除（交付内容非被验证对象，F-27 先例），新增记账面排除段闭集声明；「迭代三件套保持计入」**不变**（faf43de 教训：三件套是被验证对象的一部分）。
- **防漂移守卫**：增机械对拍断言——规范侧声明的排除段闭集与实现侧 `FINGERPRINT_EXCLUDES` 常量逐段相等，分叉即红；把「两权威各说各话」变成「一权威 + 机械投影」。
- **scheme 切换联动（如实报红，非静默）**：排除面变更经 F-139 机制自动产生新 scheme；存量证据判 `incomparable`（双方口径留痕），在途迭代按新口径重取；本 change 自身是 gate-changing change，走 bootstrap 双指纹通道（design D3）。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改指纹排除面口径与规范-实现对拍守卫，属实现面 + 规范面内容变更，无 spec 级行为声明；`skip_specs: true`，依据 `norms/AGENTS-openspec.md` §一「规范内容变更必须走 skip_specs」）。

### Modified Capabilities

- 无。

## Impact

- **代码**：`skills/_shared/worktree_merge_check.py`（`FINGERPRINT_EXCLUDES` 常量及其注释块；如采默认值单源方案则含默认值读取与兜底，见 design）；`deploy/deploy.sh`（准出中经人裁决补入，design D6 / F-02 前置：`iter_dir()` 声明制兼容，否则入口拒跑新迭代致本轮取证不可达）。
- **规范**：`norms/AGENTS-test.md` §3.2「代码指纹」条（单一口径改写）；如采默认值单源方案，`norms/agents-defaults.yaml` 增排除面段（可迭代默认值集中地，`AGENTS.md` §六.5）。
- **测试**：`skills/_shared/tests/` 排除段行为用例（记账面变更不使指纹变、被测面变更必使指纹变）+ 规范-实现排除面对拍守卫用例。
- **连带成本（一次性）**：scheme 变更使全部存量证据 `incomparable`（三态判定如实报红并留双方口径），在途迭代收口前按新口径重取；三件套计入面不受影响。
- **迭代产物**：`dev-notes/feature/2026.11.23-converge-fingerprint-exclude-face/`（README 页脚 `**批次**` + `**change 清单**` 声明本批唯一 change，判据 `norms/AGENTS-docs.md` §1.8）。
- **台账**：F-93、F-79（已锁定，`状态=已派发(converge-fingerprint-exclude-face)`）。
- **风险**：本 change 是 gate-changing change——必须先落 bootstrap 通道再自用（同 `make-fingerprint-scheme-comparable` 先例，顺序反了会被自己的门禁拦死）；`tasks.md` / `lifecycle.json` 路径段排除的误伤面已核（全仓 `tasks.md` 仅存在于 `openspec/changes/` 下、`lifecycle.json` 仅存在于迭代目录，其中一处已在 `test-reports/` 排除段内）。
