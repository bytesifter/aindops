# 测试计划:add-prose-style-norm

> 本文件是本迭代的测试计划(迭代层权威,`norms/AGENTS-docs.md` §1.8 + `norms/AGENTS-test.md` §三);openspec change `add-prose-style-norm` 与合并门禁(表态段解析)引用本文档。
> 需求文档:`../requirements/add-prose-style-norm/README.md`(R-1/R-2);技术方案:`../proposals/add-prose-style-norm/README.md`。
> 最后更新:2026-11-05

## 一、层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: 本迭代触碰守卫代码(check_norms.py L63 豁免常量与注释正名),仓库单元套件在目标机 shared-runner 上全量回归是核心验证面;cli 单位为回归锁
  - layer: systest
    stance: not_needed
    reason: 纯规范内容 + 守卫常量变更,无运行时行为与构建产物变化,系统内层无对象
  - layer: e2e
    stance: not_needed
    reason: 零工作负载项目,本轮无环境承载用户场景变化,端到端无对象
```

义务对账基准 = 声明面 `deploy/project.yaml` `test_units`(andops: unit+systest / cli: unit / e2e 恒项目一份);本轮激活 unit 层(andops + cli 各 1 份),systest / e2e 显式豁免(以表态段为准,`norms/AGENTS-test.md` §1.3)。另有 `static_checks`(shell-syntax,unit=andops)随 unit 在同一载体执行(`norms/AGENTS-test.md` §4.4)。

## 二、场景矩阵(unit 层,目标机 shared-runner)

| 场景 | 方式 | 期望 | 对应需求 |
|------|------|------|---------|
| 改名后守卫常量正确 | `test_check_norms.py` + `check_norms.py` 全量(RFC2119 对照表豁免 writing.md) | 单测全绿;全量 0 errors / 0 warnings | R-2 |
| 旧名残留扫描清零 | `check_skill_contracts.py`(台账加载 + 边界匹配) | 旧名 0 命中(仅台账行,镜像除外) | R-2 |
| 镜像一致 | `check_skill_copy_sync.py` | 0 处不一致 | R-2 |
| 文风新节合规 | `check_norms.py` 全量覆盖 writing.md 新节(模态 / 加粗 / 中英夹杂) | 全绿 | R-1 |
| defaults 形状 | `check_no_loose_defaults.py` + 套件内 yaml 面 | 散落常量 0 命中 | R-1 |

## 三、计划 → 证据映射

| 计划场景(§二) | 实际用例 / 证据 | 状态 |
|--------------|----------------|------|
| §二-守卫常量(R-2) | unit 证据 `latest/unit/andops/`(入口派生,pytest skills/_shared/tests) | qualify 执行 |
| §二-旧名清零 / 镜像一致 / 新节合规 / defaults 形状(R-1/R-2) | 同上套件(含契约守卫与散落常量守卫) | qualify 执行 |
| §二-cli 回归锁(R-2 未触面) | unit 证据 `latest/unit/cli/`(npm ci + build + node --test) | qualify 执行 |
| static(shell-syntax) | `latest/checks/shell-syntax.json` | qualify 执行 |

## 四、顺序说明

计划随三方案补齐先于取证提交(证据按 `code_fingerprint` 寻址,树不含计划则证据对不上树)。
