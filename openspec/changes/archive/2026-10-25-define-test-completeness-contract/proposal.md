# Proposal

## Why

测试规范的分层与证据契约已稳定运行（2N+1 义务、五桶计数、代码指纹），但探索盘点发现四处完备性缺口：①「什么算一个用例」从未定义——本仓现有证据中 pytest 按原子用例计数、shell 套件整包按 1 例计入，同一 `tests` 字段两种粒度并存（实证：`dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/latest/unit/andops/report.md` 计数口径注释）；②openspec 行为契约的 WHEN/THEN 场景是行为判据的权威形态，但「每个场景是否被至少一个具名测试锁定」无人核对——AI 同时生成场景、测试与实现时，三者可能一致地错；③systest 层定义为「应用作为整体可用」，却没有完备性判据，而部署域已为镜像确立了「清单 ⊇ 全集、fail-closed」范式（`check --json` 判本地 registry ⊇ 镜像清单全集），systest 无对应物；④`AGENTS-test.md` §五 语言专项只覆盖单元层框架（Bun / JUnit / pytest / Go testing）与 Spring 一行，而部署域已落地共享 runner 镜像（python / node 栈）作为 unit / systest 执行载体，「systest / e2e 测试语言与被测应用语言解耦、跟随载体声明」无规范条文。

## What Changes

- `norms/AGENTS-test.md` §3.2 新增**计数口径**：计数单元 = 被测框架的原子用例；套件级执行的按套件计 1 例，且 [必须] 在 `report.md` 标注口径。
- `norms/AGENTS-test.md` 新增**场景覆盖义务**：openspec 行为契约的场景与具名测试的映射 [必须] 完备——每个场景至少被一个具名测试锁定；核对点在验证阶段（准出 / apply），核对结果记入该轮证据。
- `norms/AGENTS-test.md` 新增**接口清单核对义务**：项目 [推荐] 在声明面声明应用接口清单；已声明的，systest 收集方 [必须] 核对「触达清单 ⊇ 接口清单全集」，缺口判 `fail`（fail-closed，与镜像清单核对同构）；未声明的按「不适用」处理，不豁免其余义务。
- `norms/AGENTS-test.md` §五 新增**载体语言规则**：systest / e2e 为黑盒测试，测试语言由项目执行载体声明决定（如共享 runner 栈），与被测应用语言解耦；[禁止] 以应用语言回填载体选择。
- `skills/and-feature-qualify/references/verify-standards.md` 同步一行指针（场景覆盖核对归验证阶段；只加指针不复制正文，守 §六.7）。

显式认账（本 change 不做）：e2e 场景清单化（对称问题）留待后续 change；性能测试义务与性能工具链均不立（属性驱动已由 §一判据可追溯隐含；工具链行等首次真实使用再写）。

## Capabilities

### New Capabilities

无。本 change 为规范文本改写，不引入系统行为。

### Modified Capabilities

无。规范内容（`AGENTS-*.md`）变更按体系元规则 §六.9 走 `skip_specs`，不建行为 spec；`.openspec.yaml` 已声明 `skip_specs: true`。

## Impact

- 受影响文件：`norms/AGENTS-test.md`（§3.2、§五 各增条款 + 完备性义务落点，版本号 2.2 → 2.3）、`skills/and-feature-qualify/references/verify-standards.md`（一行指针）。
- 一致性校验：`check_norms.py`（`skills/_shared/tests/`）须 errors=0；模态标记只用 `[必须]` / `[禁止]` / `[推荐]`；全文简体中文。
- 不改 `AGENTS-deploy.md`（载体已由其 §三 topology 条款覆盖，语言规则归测试主题单一权威）、不改 `agents-defaults.yaml`（接口清单落点属项目声明面，规范只定义务与核对判据）。
- 下游：myagent 等有真实接口的项目承接接口清单声明；`.opencode/skills/` 镜像副本经既有同步机制跟随。
