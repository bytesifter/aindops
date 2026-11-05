# 测试计划:add-concept-docs-norm

> 本文件是本迭代的测试计划(迭代层权威,`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三);openspec change `add-concept-docs-norm` 与合并门禁(表态段解析)引用本文档。
> 需求文档:`../requirements/add-concept-docs-norm/README.md`(R-1–R-5);技术方案:`../proposals/add-concept-docs-norm/README.md`。
> 最后更新:2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 规范新增条目由守卫套件全量覆盖(check_norms.py 扫描 docs/project 正文模态与引用,check_no_loose_defaults.py 守 defaults 形状),仓库单元套件在目标机 shared-runner 上回归是核心验证面;cli 单位为回归锁
  - layer: systest
    stance: not_needed
    reason: 纯规范内容变更(AGENTS-docs/AGENTS-project/agents-defaults),无运行时行为与构建产物变化,系统内层无对象
  - layer: e2e
    stance: not_needed
    reason: 零工作负载项目,本轮无环境承载用户场景变化,端到端无对象
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`(andops: unit+systest / cli: unit / e2e 恒项目一份);本轮激活 unit 层(andops + cli 各 1 份),systest / e2e 显式豁免(以表态段为准,`norms/AGENTS-test.md` §1.3)。另有 `static_checks`(shell-syntax,unit=andops)随 unit 在同一载体执行(`norms/AGENTS-test.md` §4.4)。

## 二、场景矩阵(unit 层,目标机 shared-runner)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 规范新条目合规 | `check_norms.py` 全量(扫描 AGENTS-docs.md/AGENTS-project.md 新增正文:模态标记 / SHALL-MUST=0 / 引用格式) | 0 errors / 0 warnings | R-1/R-2/R-4 |
| defaults 形状 | `check_no_loose_defaults.py` + 套件内 yaml 面 | 散落常量 0 命中;YAML 可解析 | R-3 |
| 目录/映射登记 grep | `Select-String`(§2.3 concepts 行 / §三 触发行 / §1.8 枚举) | 各命中且格式与既有行一致 | R-2 |
| 声明行 token 可 grep | `Select-String "真值锚"` 对示例文档头部 | 命中且端别唯一 | R-1 |
| 案例引用一致性 | 案例路径与行号 grep(`docs/stateful-inference/{request-journey,state-ownership}.md` L24/L26) | 与提案记录一致 | R-5 |

## 三、计划 → 证据映射

| 计划场景(§二) | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| §二-规范新条目合规 / defaults 形状(R-1/R-2/R-3/R-4) | unit 证据 `latest/unit/andops/`(入口派生,pytest skills/_shared/tests) | qualify 执行 |
| §二-cli 回归锁(本轮未触 cli 面) | unit 证据 `latest/unit/cli/`(npm ci + build + node --test) | qualify 执行 |
| static(shell-syntax) | `latest/checks/shell-syntax.json` | qualify 执行 |
| §二-登记 grep / 声明行 / 案例一致性(R-1/R-2/R-5) | apply 阶段已验证(tasks 1.3/5.1 留痕) + 一致性核对报告复核 | 核对留痕 |

## 四、顺序说明

计划随三方案补齐先于取证提交(证据按 `code_fingerprint` 寻址,树不含计划则证据对不上树)。
