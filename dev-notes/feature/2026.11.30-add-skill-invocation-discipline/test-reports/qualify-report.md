# 验证报告 feature/add-skill-invocation-discipline

- 时间：2026-12-01 10:36:00
- 分支：feature/add-skill-invocation-discipline
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：f4cfd642a7176c48add07ff4b0419d4baa139acddf30f99cf9e288b160be8193

## 要点（先看这里）

- 本轮验证：静态面全绿（`shell-syntax` + 规范 / 文档检查器 + 文章机械规则），三层按计划表态 `not_needed`，判定器 `allow`，无阻塞。
- 证据：静态 1 项（`checks/shell-syntax.json`）+ 内容面审计 2 面（norm / article）+ 一致性核对（不适用，无 spec delta）。
- 需要你处理 / 异常：无；两处记录性偏差已在「偏差记账」留痕，交准入侧复判。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 引擎 `--completeness-only`：total 14 / done 14 / incomplete 0，verdict `complete` |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`，`reasons` 空；语义结论见「三件套语义对齐结论」 |
| 形态声明 / 复核结果 | 未声明（`not_declared`） | 页脚无 `**形态**` 声明 → 走严格路径，三件套按实产出 |
| 本地镜像同步 | 不适用（本轮未改 skills/） | 本轮改动面 = `norms/` 1 + `articles/` 2 + `openspec/` 4 + `dev-notes/`；未触及 `skills/` |
| 环境快照 | 115（解析自 `.dsh/machines/active`） | 解析时间 2026-12-01 10:35；本仓零工作负载，环境层不执行 |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items` 为空，`exempted_changes` 为空（advisory 非阻断） |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | HEAD `8baa4d03`；本轮改动已全部入提交（无未提交件，见步骤 11） |
| 2. 同步主干 | 执行 | `git merge master` → 快进无冲突，master `320a0d31` 已并入 |
| 3. 冲突解决 | 不适用 | 合并无冲突，无需解法 |
| 4. 一致性核对 | 不适用（无 spec delta） | `skip_specs: true`，无需求级行为可对；可复核 CRITICAL 数 0，明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | `git push -u origin feature/add-skill-invocation-discipline`（见步骤 11 后再次推送） |
| 6. 检出 | 不适用 | 计划三层 `not_needed`；本仓零工作负载（`openspec/config.yaml` context：deploy/ 空镜像清单），无被测单位 |
| 7. 单元测试 | 不适用 | 计划表态 `not_needed`（人判，确认人=用户，2026-12-01）；`test` 动作 skip_policy「无 needed 层 → not_applicable」 |
| 8. 构建/部署 | 不适用 | 同上；无镜像清单与运行时对象 |
| 9. 系统内 / 端到端 | 不适用 | 同上；不改部署入口与运行链路 |
| 10. 证据 | 执行 | 静态证据 `test-reports/latest/checks/shell-syntax.json`（rc=0，指纹 / 口径可比）+ 本报告 + 一致性报告 + 内容面审计 |
| 11. 提交并推送 | 执行 | 验证产物提交后再次 push，使 `test-reports/` 成为分支一部分 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 4 | 一致性核对按 `skip_specs` 记不适用，未跑 openspec 需求级核对 | verify-standards §四（无 spec delta，无需求可核；不阻断闭环） |
| 步骤 6–9 | 引擎 `program_surface = ambiguous`；标准对 ambiguous 要求照旧全跑，实际按计划表态豁免三层、未部署 | 计划 `test-stances` 三层 `not_needed`（人判 2026-12-01）+ test skip_policy「无 needed 层 → not_applicable」+ 本仓零工作负载；留痕交 admit 复判 |
| 步骤 10 | `shell-syntax` 载体为本机 Git bash（系统无 bash、WSL 无发行版），与声明 `unit: andops` 的共享 runner 载体不同 | `deploy/project.yaml` `static_checks`；证据 `code_fingerprint` / `fingerprint_scheme` 与当前树可比，引擎判定通过；载体差异如实留痕 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.30-add-skill-invocation-discipline | 全覆盖：R-1 → D1/D5/D6 → 静态面判据（`check_norms`）；R-2 → D4 → 文章机械规则；R-3 → 判据摘要 → 检查器结果；R-4 → 机械检查 | 对齐 | 四项需求均有可观察判据；三层 `not_needed` 与 R 面无冲突，验证义务由静态面 + 内容面审计承接 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.11.30-add-skill-invocation-discipline | norm | and-norm-audit（八维度口径） | pass（0 阻断 / 3 建议） | `test-reports/content-audit.md` |
| 2026.11.30-add-skill-invocation-discipline | article | and-article-validate（本地规范口径） | pass（机械 0 错，3 缺口人工通过） | `test-reports/content-audit.md` |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 待登记 | F | `norms/flow/AGENTS-openspec.md` §二 引用不存在的钩子行「三类任务各至少一项」，「三类任务自动归类」全仓无消费者 | 承接 change `relocate-workbench-norm`（拟立，待 master 侧登记） |
| 待登记 | F | 同文件命名与内容错位：内容为工作台治理，却挂在「执行 openspec 操作」触发点，准出 / 准入只能经指针够到 | 同上 |
| 待登记 | F | `skills/_shared/tests/norm_keywords.yaml` 将「钩子表」映射到 §四（实为 §三），陈旧锚点 | 同上 |

- 台账承接项：无（本迭代无承接行指向）。
- 内容面审计报告按「调而不记」禁令已在本节落实（norm / article 两行均给报告路径）。

## 三件套内容指纹

| 文件 | sha256 |
|------|--------|
| requirements.md | 3dfa36e5f621bd4a92762000a9ea4a50b2e41478f6dc6d97e738e0587216c9e5 |
| design.md | d8dbbb14eb90505c8417810ec972d702ccefe4f407d3cdd809cdaf38e9054403 |
| test-plan.md | de8892b007c9296e78dab8630e2b0c01a0b5dc70d4c1545a1c0ce3be71e258a5 |

**最后更新**：2026-12-01
**版本**：0.1
