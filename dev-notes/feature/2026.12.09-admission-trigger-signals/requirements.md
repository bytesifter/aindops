# 迭代需求：admission-trigger-signals

- 分支：feature/admission-trigger-signals
- 批次：2026.12.09

## 需求清单

- R-1 根 `AGENTS.md` §六 按「读者遵守面 / 作者写作面」二分：§六 只留判据句，细则迁出且条款编号冻结
- R-2 新增 `norms/core/AGENTS-norm-authoring.md` 承载写作细则（准入三问 / 事实纪律 / 引用方向 / 元数据 / 元规则增删流程）
- R-3 §六.8 Q2 的中间档落点裁决落地：钩子表不适用元规则，落触发型规范文件
- R-4 触发层加载获得机械信号：触碰路径 → 应加载规范的清单化输出（`triggers:` 段 + 守卫）
- R-5 openspec 准入判据补负向面与规模阈值（`AGENTS-workbench.md` §一 + `admission:` 段）
- R-6 轻量通道：免 worktree / 免 change 直提 `master`，以 commit trailer 留痕 + 守卫硬判
- R-7 `AGENTS-project.md` §5.3 补「开发工作」定义，与 §一 互指，消除「两侧都合规」

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | D-34 定维 D2=5：§六 33 行 / 5,771 字节无条件常驻、每次会话付费；D1=2：档位与自身 Q2 判据不符 |
| R-2 | P1 | 同 R-1；为 R-1 的落点，无此文件则细则无处安放 |
| R-3 | P1 | 同 R-1；Q2 中间档原本无落点（钩子表触发时机与元规则违反时机不相交） |
| R-4 | P1 | D-35 定维 D2=4（触发条件命中判定每轮不可复核）、D4=3（漏加载只能事后审计发现） |
| R-5 | P1 | F-164 定维 D1=3：判据在「该开 / 不该开」两侧都可合规，不可复核 |
| R-6 | P1 | 同 R-5；小改长期无合法落地路径（归档 design 记「另立 change」但从未立项） |
| R-7 | P1 | 同 R-5；§5.3「开发工作」未定义是两侧合规的直接成因 |

## 判据摘要

- R-1：`python skills/_shared/tests/check_norms.py .` rc=0；§六 段字节 ≤3,200 且相对基线 5,771 降幅 ≥40%（实测 3,166 / −45.1%）；§六.1–§六.10 与 `Q1`/`Q2`/`Q3` 锚全部可解析
- R-2：文件存在且 `check_norms` 对它无 error；`check_norm_map.py .` 输出 `OK（成员 49 件；地图 49 行）`
- R-3：新文件 §1.2 含「中间档落点裁决」段；根 `AGENTS.md` §六.8 的 Q2 句写明「代价中等走触发型规范文件」
- R-4：`check_trigger_load.py --paths AGENTS.md` 输出含 `norms/core/AGENTS-norm-authoring.md`；8 个单测通过；`triggers.paths` 12 条且覆盖 skills / deploy / openspec / dev-notes / articles / cli / norms 七类触碰面
- R-5：`admission.lightweight.max_files=3`、`max_changed_lines=60`；§一 含负向面 / 规模阈值 / 免开通道三条
- R-6：`check_lightweight_channel.py` 对合规样例 rc=0、违规样例 rc=1；缺 trailer / 理由空 / 越白名单 / 排除面 / 超文件数 / 超行数 / 行为契约面各 rc=1（9 个单测覆盖）
- R-7：`AGENTS-project.md` §5.3 含「开发工作」定义句并指向 `./norms/flow/AGENTS-workbench.md` §一；`check_norms` rc=0

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 下游项目（随 `aind update` 分发） | 无——新 §六 与两个新规范文件随分发副本生效 | 是（轻量通道改变提交惯例；§六 措辞压缩） | 无 |
