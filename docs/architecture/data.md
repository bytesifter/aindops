# AndOps 数据架构

## 1. 定位与读者

- **本文**：AndOps 的**数据架构**——系统的数据分几类、存在哪、怎么流动、有哪些纪律。
- **读者**：AndOps 维护者与 skill 作者。
- **不覆盖**：组件与装配动作见 `application.md`；部署面目录的物理分布见 `deployment.md`；规则正文见 `../../norms/`。

## 2. 数据形态总述：一切皆文件

AndOps 无数据库、无运行时服务：**数据全部是文本文件**（markdown / YAML / JSON / env），git 即存储引擎与历史。

由此成立的性质：数据可 diff、可审计、可被检查器机器校验（见 `technology.md` §4）；数据分类与仓库目录同构——目录即分类，无独立的数据模式层。

## 3. 四类数据模型

| 类别 | 内容 | 格式 | 位置 |
|------|------|------|------|
| 声明面 | `andops.yaml`（项目对收口 / 看管三件套的**唯一声明**，缺项按「未声明」处理）、`machines/active` + `<id>.env`（机器声明面）、`.andops-manifest.json`（已部署文件清单）、安装登记表 `installs.json`（用户级，不进项目 git） | YAML / env / JSON | 目标项目 `../../.opencode/` 与 `~/.andops/` |
| 证据面 | 测试证据、集成收口报告、环境治理报告、测试计划、迭代需求 / 方案、迭代分析 | markdown + JSON | `../../dev-notes/` |
| 契约面 | skill 行为契约、change 产物（proposal / design / tasks）、change 元数据 | markdown + YAML | `openspec/` |
| 规则面 | 规范正文、可迭代默认值、术语索引 | markdown / YAML | `norms/` |

程序面说明：`../../.opencode/commands/` 与 `../../.opencode/skills/` 是可执行**副本**（随 git 走），属装配产物而非本篇数据模型对象，见 `application.md` §3。

## 4. 存储落点（证据面明细）

| 产物 | 落点 | 产者 |
|------|------|------|
| 测试证据（单元 / 系统内 / 端到端） | 迭代内 `../../dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/test-reports/latest/<层>/<被测单位>/`（`summary.json` + `report.md`；端到端 `latest/e2e/`）；master 集成验证证据随 admit 档案袋落 `../../dev-notes/governance/<YYYYmmdd-HHMMSS>/evidence/`；回落收容批次落根 `../../dev-notes/test-reports/<收容批次>/latest/…` | `and-feature-qualify` |
| 测试证据留档 | 证据根下 `runs/<时间戳>-<指纹前 7 位>/`（迭代内或根布局同构） | `and-feature-qualify` |
| 集成收口报告 | `../../dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md` | `and-feature-admit` |
| 环境治理报告 | `../../dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md` | `and-env-tidy` |
| 三件套（需求 / 技术方案 / 测试计划） | 迭代目录 `../../dev-notes/feature/<YYYY.MM.DD>-<feat_dir>/` 的 `requirements.md` / `design.md` / `test-plan.md`（结构唯一权威 = `../../skills/_shared/templates/dev-notes/`） | 需求 / 方案环节 |
| 迭代身份锚 | 迭代目录 `README.md` 页脚 `**分支**` / `**批次**` / 可选 `**形态**`（目录名只是投影） | 需求 / 方案环节 |
| 迭代分析 | `../../dev-notes/analysis/<YYYYMMDD>-<主题>/report.md` | 团队 |

- 存量史前三树（`dev-notes/requirements|proposals|test-plans/`）已考古还原为 `dev-notes/feature/<merge日期>-<feat_dir>/` 历史迭代目录（`legacy/<树名>/<change名>/`，2026-11-08；见 `../../norms/AGENTS-docs.md` §1.8 与 `../../dev-notes/README.md` §四）。
- 模板双根：skill 产物模板统一在 `../../skills/_shared/templates/`（避免各 skill 自造格式），分发模板唯一根 = `../../cli/templates/`（随 CLI 发版）；[禁止] 第三处模板实体。

## 5. 数据流转

```mermaid
flowchart LR
  S["源仓库<br/>norms / skills / templates"] -->|"and init / and update 装配"| A["声明面<br/>andops.yaml / machines / manifest"]
  A -->|"skill 运行读取（缺项按未声明）"| K["and-* skill 执行"]
  K -->|"证据写回"| E["证据面<br/>dev-notes/ 测试与治理报告"]
  E -->|"报告单独提交并推送"| G["git 远端"]
  G -.->|"clone / git 检出"| W["其他开发者工作区"]
```

- 装配产生声明面；skill 运行时只读声明面，缺项不臆断（声明面缝，见 `application.md` §4）。
- 执行产出写回证据面：测试证据由 `and-feature-qualify` 落盘，治理 / 收口报告由 `and-feature-admit`、`and-env-tidy` 落盘。
- 每次收口 / 看管的**报告单独提交并推送**；提交纪律（含 `git add` 边界）见 `../../norms/AGENTS-deploy.md`。
- 闭环无中心库：git 即总线，副本与证据随 git 到达全部工作区。

## 6. 数据纪律

- **声明缺项不臆断**：`andops.yaml` 缺项按「未声明」处理（声明面缝）。
- **模板双根**：证据格式出自 `../../skills/_shared/templates/`（skill 产物模板唯一根），skill 不得自造格式；分发模板唯一根 = `../../cli/templates/`，[禁止] 第三处模板实体。
- **报告单独提交**：治理 / 收口报告独立成提交并推送，提交粒度约束见 `../../norms/AGENTS-deploy.md`。
- **登记表损坏不静默重建**：`~/.andops/installs.json` 非法时报错停止，不自动重建（见 `../../cli/README.md`）。

**最后更新**：2026-11-08
**版本**：1.1
**相关文件**：application.md（装配与声明面缝）、deployment.md（部署面目录分布）、../../norms/AGENTS-test.md（测试证据分层）、../../cli/README.md（登记表结构）
