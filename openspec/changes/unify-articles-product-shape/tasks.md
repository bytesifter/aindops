# Tasks

## 1. 规范条款

- [x] 1.1 在 `norms/team/AGENTS-article.md` §2 新增 2.2「articles 产物形态」：系列 `NN-<kebab 主题>.md`（`00` 或 `01` 起，项目内连续；`README.md` 可作索引）、单篇 `<kebab 主题>.md`、多版 `<kebab 主题>-vN.md`，验证：`check_norms.py` rc=0 且条款含三形态与正反例
- [x] 1.2 「文章清单」升级为系列索引义务（篇号 / 篇名 / 文件名 / 状态 / 链接；篇号连续、[禁止] 一号多篇），验证：条款字段与 §2 表头一致，`check_norms.py` rc=0
- [x] 1.3 §4.2 检查清单增「产物形态」一行（指向 2.2），验证：清单行可寻址 2.2；`check_norms.py` rc=0
- [x] 1.4 更新页脚版本，验证：`check_norms.py` 元数据断言 rc=0

## 2. 存量豁免与跨仓复校

- [x] 2.1 新建 `articles/README.md`（项目未建 `norms/project/` 时的项目级声明面）声明本仓存量豁免（`testing-lead-*` 四篇 + 原因 + 复议触发点 + 依据 §2.2），验证：文件存在、`check_norms.py` rc=0、豁免条目逐文件可指认
- [x] 2.2 五项目 `articles/` 只读复校（andops / myagent / myllm-example / ops-tools / opencode-plan-mate），验证：报告逐项目列命名形态 / 结构违规 / 豁免建议，且不写他仓文件
- [x] 2.3 本仓 `articles/` 8 篇逐文件对照新规，验证：豁免清单内不误报，其余或合规或列豁免

## 3. 校验接线与回归

- [x] 3.1 按 `and-article-validate` 流程重抽取规则集：`filename_pattern`（kebab / `-vN`）+ `mode=llm` 系列完整性（篇号连续 / 索引一致），验证：规则集含两规则且 `coverage_gaps` 如实记录
- [x] 3.2 样本验证：`01-x.md` / `x-v2.md` / 单篇 `<kebab>.md` 放行；`a01-x.md`（旧形态）、`X 名称.md`、`x.md` 按规则报 finding 或豁免，验证：finding / 豁免逐条可指认
- [x] 3.3 全量 checker 回归，验证：`check_norms.py` / `check_docs.py` / `check_skill_contracts.py` rc=0

## Workflow follow-up

- 五项目按「改文 / 豁免」二选一，逐项目 follow-up；本 change 只出规范 + 状态矩阵。
- 三件套由 and-iteration-draft 派生；收口走 and-feature-qualify。
