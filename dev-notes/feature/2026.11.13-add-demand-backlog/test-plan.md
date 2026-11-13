# 迭代测试计划：add-demand-backlog

受众面声明（`norms/AGENTS-writing.md` §11.1）：机器读面 = 骨架各节（门禁机械读取，含 `test-stances` 表态段）；人读面 = 正文；交接面 = 无。

- 分支：feature/add-demand-backlog
- 批次：2026.11.13

## 覆盖取舍

- 本轮改动 = 规范 / 文档体系变更（norms、docs、dev-notes 台账）+ 新增独立 checker（python）。代码交付唯一物是 checker 与其测试，由 `unit` 层（pytest + 全仓守卫脚本）前置拦截回归。
- 零入口（`deploy/deploy.sh`）、零部署脚本、零运行时改动：shell 契约矩阵（systest）与部署域全动词链（e2e）的被测对象未变，表态显式豁免而非留证据空缺——豁免是事前判断，有据可查。
- `R-3` 引用面零残留与 `R-5` 旧名扫描由确定性守卫覆盖（`git grep` 白名单校验 + `check_skill_contracts`），归入 unit 层证据面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "新增 check_demand_backlog.py 与 12 项 pytest 是本轮唯一代码交付，须在目标机跑绿并留指纹证据；check_norms / check_skill_contracts / 旧名扫描同属确定性回归面"
  - layer: systest
    stance: not_needed
    reason: "本轮零入口与部署脚本改动（deploy/ 与 shell 契约矩阵被测对象未变）；skills/ 改动为新增独立 checker 与示例 docstring，不触及入口契约"
  - layer: e2e
    stance: not_needed
    reason: "本轮零运行时改动（无入口 / 声明面 / 镜像变化），部署域全动词链演练对象未变"
```

## 通过标准

- unit：`test --layer unit` 两单位均 `status=pass`（andops / cli），`summary.json` 的 `code_fingerprint` = 本轮树指纹；静态检查 `shell-syntax` rc=0；checker 评分列断言（13 项 pytest）全绿。
- systest / e2e：表态豁免（`not_needed` + 非空理由），不产生证据义务；G3 对账按豁免通道。
- 门禁：合并门禁 `allowed=true`（三件套齐备 + 迭代绑定 + needed 层证据齐）。
