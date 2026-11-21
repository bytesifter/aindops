# Tasks

## 1. 复现路径回填（先查后改）

- [x] 1\.1 编写测试（取证）：`git log --all -S "andops.yaml" -- cli/` 与 2026-11-13 12:56 前后提交定位写点来源；核对该版本是否已有 `resolveInitTarget` 守卫；结论按 design D5 三分类落 design Context / Findings；验证：结论带具体提交 SHA 与版本号，未核实部分标「未验证」

## 2. 候选清单单一权威

- [x] 2\.1 编写测试：新增守卫（`skills/_shared/tests/check_declaration_uniqueness.py` 或并入 `check_skill_contracts.py`）用例——某文件出现「`.opencode` + `.dsh` 成对候选清单」字面且未走 defaults / 未在白名单 → 红；白名单项缺 reason → 红；defaults `hosts.dirs` 被删 → 红；验证：跑新用例先红（现状 6 处副本全裸）
- [x] 2\.2 实现代码：`norms/agents-defaults.yaml` 新增 `hosts` 段（`dirs` / `marker`）；`skills/_shared/declaration_root.py` 与 `declaration_root.sh` 改为读该段（解析失败回落内置兜底同值 + stderr 记因，design D1）；验证：2.1 用例对这两处转绿，`test_declaration_root.py` 既有三态用例全绿
- [x] 2\.3 实现代码：`cli/src/hosts.ts` / `cli/src/commands.ts:327-328` / `cli/src/opencode.ts:69` 收敛——内联候选清单字面删除，改为由 `HOST_PROFILES` 派生或读 defaults（形态按 design Open Questions 的裁决）；验证：2.1 用例转绿，`cli` 既有测试（init 双面拒绝 / update 只更新既有面）全绿
- [x] 2\.4 文档：`skills/_shared/references/base-definition.md` §六 候选集改为指针（「候选集取 `../agents-defaults.yaml` 的 `hosts` 段」），三态语义与 `[禁止] 自动删除` 原句保留；验证：`check_base_definition.py` / `check_norms.py` rc=0，§六 语义逐句未变

## 3. 写点白名单断言

- [x] 3\.1 编写测试：守卫用例——某处新增 `fs.writeFile(path.join(hostDir, "andops.yaml"), ...)` → 红；白名单内的唯一写点（`cli/src/opencode.ts` 声明面计划写函数）→ 过；白名单项缺 reason → 红；验证：跑新用例先红（现状无写点断言）
- [x] 3\.2 实现代码：守卫增写点判定（写调用 + 目标表达式含 `andops.yaml`，含经 `declarationPath()` 间接构造；design D3）；写点收敛为单函数并登记白名单 + reason；验证：3.1 用例转绿

## 4. 分裂处置与巡检

- [x] 4\.1 编写测试：`test_declaration_root.py` 增用例——双面时输出含处置三要素（保留哪份 / 依据 / 删除命令）、退出码仍为 2、[禁止] 出现任何删除动作（桩断言无 `rm` / `unlink` 调用）；验证：跑新用例先红（现文案只有「请删除多余的一份」）
- [x] 4\.2 实现代码：`declaration_root.py` / `.sh` 双面分支补处置三要素（design D4），三态与退出码不变；验证：4.1 用例转绿
- [x] 4\.3 文档：`skills/and-env-diagnose/SKILL.md` 配置面红项补「声明面分裂」处置建议（三要素，只读不删）；验证：与 design D4 一致，无自动删除表述

## 5. 集成验证

- [x] 5\.1 编写测试并全量验证：`python -m pytest skills/_shared/tests/` 全量 + `check_declaration_uniqueness`（新项）+ `check_base_definition.py` + `check_skill_copy_sync.py` + `cli` 测试全跑；验证：全绿零 fail；清单副本计数 = 1（defaults 段）+ 白名单项；写点计数 = 1；`openspec validate harden-declaration-face-uniqueness` 通过

## Workflow follow-up

- 台账 F-39 状态推进（已派发 → 已修 / 关闭）由 master 侧台账单写者在收口链执行（[禁止] feature 侧直改 `dev-notes/issues.md`）。
- 实施完成后按项目流程准出 / 归档（上层治理能力从 `openspec list` 发现 complete 状态驱动）。
- 自动仲裁 / 自动删除（design D4 否决项）与 `sweep` 类连带清理是两个独立议题，实施期如被触发须先登记台账，[禁止] 在本 change 内顺手扩面。
