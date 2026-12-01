# 验证报告 feature/relocate-workbench-norm

- 时间：2026-12-01 14:49:00
- 分支：feature/relocate-workbench-norm
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：2.11
- 代码指纹：c78f17ea146c336a5bb9b71c427c64447402ebc4f087fb1943c13c3e39999cfe

## 要点（先看这里）

- 本轮验证：三层全跑且全绿（unit aindops 828 / unit cli 126+2 skipped / systest 29 / e2e 1），静态检查 rc=0，判定器 `allow`，无阻塞。
- 证据：三层 `summary.json`（目标机 ns `aindops-feature-relocate-workbench-norm`）+ 静态 1 件 + 内容面审计 2 面 + 一致性核对（不适用）。
- 需要你处理 / 异常：无；三段过程偏差已在「偏差记账」留痕。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete（2 条均 complete） | `relocate-workbench-norm` 19/19、`rewrite-skill-invocation-article` 12/12，未完成 0 |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 机械值全 `ok`，`reasons` 空 |
| 形态声明 / 复核结果 | 未声明（`not_declared`） | 页脚无 `**形态**` 声明 → 走严格路径，三件套按实产出 |
| 本地镜像同步 | 已同步（12 件） | 本轮改动触及 `skills/`；`local_copy_sync.py` 与 `check_skill_copy_sync.py` 均 0 处不一致 |
| 环境快照 | 115（解析自 `.dsh/machines/active`） | 解析时间 2026-12-01 14:48 |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items` 与 `exempted_changes` 均为空 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | HEAD `1b4901f4` 起（含三件套与准出材料）；工作区干净 |
| 2. 同步主干 | 执行 | `git merge master`：Already up to date（master 无新提交） |
| 3. 冲突解决 | 不适用 | 无冲突 |
| 4. 一致性核对 | 不适用（无 spec delta） | 两条 change 均 `skip_specs`；可复核 CRITICAL 数 0，明细 `consistency-report.md` |
| 5. 推送 | 执行 | `push -u origin feature/relocate-workbench-norm`（`1b4901f4`） |
| 6. 检出 | 执行 | 目标机 `~/.andops/worktrees/andops/feature/relocate-workbench-norm`；base clone fetch 后建树 |
| 7. 单元测试 | 执行 | unit/aindops 828 pass；unit/cli 126 passed + 2 skipped（`summary.json` 指纹一致） |
| 8. 构建/部署 | 执行 | `build`：零镜像清单幂等成功；`up`：ns `aindops-feature-relocate-workbench-norm` |
| 9. 系统内 / 端到端 | 执行 | systest/aindops 29 pass；e2e 1 pass（build → up → check → smoke → recycle） |
| 10. 证据 | 执行 | `latest/{unit,unit,systest,e2e}` 落盘；`runs/` 4 组 junit / rc / summary 回传；静态 `checks/shell-syntax.json` |
| 11. 提交并推送 | 执行 | 目标机证据提交 `92b1e5b4` 已推送；本报告与 C 实例表随最终提交推送 |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 步骤 6 前置 | 本机执行 `deploy.sh check --json` 报「kubectl 不可用」；改在目标机本地执行后 `overall=pass` | 入口约定「目标机本地执行」（`AGENTS-deploy.md` §二 / §三）；本机无 kubectl 属预期 |
| 步骤 9 | e2e 禁止 `--async`，改同步执行 | 入口约束「整项目一份语义保持同步」；按入口回显执行 |
| 步骤 10 | `shell-syntax` 在本机 Git bash 载体执行，未走入口 `test --layer static` | `deploy/project.yaml` `static_checks`；证据指纹 / 口径与当前树一致，引擎判定可比 |
| 步骤 11 | 证据先在目标机提交并推送（`92b1e5b4`），随后本机快进；最终提交与推送在其后 | 证据须随分支携带、目标机工作树须保持干净；两次推送均为同一分支 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.01-relocate-workbench-norm | 全覆盖：R-1..R-4 → D1..D4 / D8 → unit + 静态面；R-5..R-6 → D5..D7 → article 机械规则 | 对齐 | 六项需求均有可观察判据；三层 needed 已由三层证据兑现 |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|---------|
| 2026.12.01-relocate-workbench-norm | norm | aind-norm-audit（八维度口径） | pass（0 阻断 / 1 建议） | `test-reports/content-audit.md` |
| 2026.12.01-relocate-workbench-norm | article | aind-article-validate（本地规范口径） | pass（机械 0 错，3 缺口人工通过） | `test-reports/content-audit.md` |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| 无 | — | 本轮未产生需登记的新缺口 | — |

- 台账承接项：无（本迭代无承接行指向）。

## 三件套内容指纹

| 文件 | sha256 |
|------|--------|
| requirements.md | 442d9d5824a30c6e59a1540b1a047760f17332cde6b8ddd45c27f7c2e99133b2 |
| design.md | badeb506b9a6a2a7c871f9ef35acf7c2462d9dcff00e3f85d60b7fdd50fb1e7f |
| test-plan.md | 2d0675af56eea6caaac81477655551623c6fbc32771c1b883b2798851f7a0f4e |

**最后更新**：2026-12-01
**版本**：0.1
