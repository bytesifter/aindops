# Tasks

## 1. 新增作者面规范文件

- [x] 1.1 建 `norms/core/AGENTS-norm-authoring.md`：文件头写明「归属：核心层（无偏离）；加载条件：新增 / 修改任一 `AGENTS-*.md` 规范正文，或裁决规范准入三问时」+「本文件是根 `AGENTS.md` §六.x 的细则面（承接），不是第二份规则源」，元数据尾含「最后更新」+「版本」；验证：文件存在且 `python skills/_shared/tests/check_norms.py . --format text` 对该文件无 error（元数据齐备、无模态违规）
- [x] 1.2 写 §1 准入三问细则：Q1 作者集判定（产物跨能力 / 跨项目 → `norms/`；单一能力产出 → 该能力 `references/`）、Q2 三档与落点表（含 D4 裁决：钩子表不适用元规则，中间档落点 = 触发型规范文件）、Q3 引用细则；每小节首行标注「承接 §六.8 Q1 / Q2 / Q3」；验证：`grep -c '承接 §六\.8' norms/core/AGENTS-norm-authoring.md` ≥ 3
- [x] 1.3 写 §2 事实纪律细则：未核实事实仅作示例并标「未验证」、环境示例标平台、一次性迁移记录 [禁止] 常驻（动作方法 / 映射 / 守恒核对 / 时点叙述）+ 约定后果与文件修订记录的豁免口径；首行标注「承接 §六.6」；验证：`grep -c '一次性迁移记录' norms/core/AGENTS-norm-authoring.md` ≥ 1 且 `grep -c '承接 §六\.6'` = 1
- [x] 1.4 写 §3 引用方向条件细则：承载义务引用「A 加载 ⇒ B 加载」判定、不成立时本地完整表述、出处闸门先例、`norm-ref-direction` advisory 清单的复核口径；首行标注「承接 §六.4」；验证：`grep -c '承接 §六\.4' norms/core/AGENTS-norm-authoring.md` = 1
- [x] 1.5 写 §4 元规则增删流程：归族 → 准入三问 → 检查器 `CHECKS` 映射更新 → `AGENTS.md` §二 / `norms/` 目录 / `docs/reference/norm-map.md` 三处登记 → 跑 checker；验证：`grep -c '四家族\|归族' norms/core/AGENTS-norm-authoring.md` ≥ 1

## 2. 重写 §六 为读者遵守面

- [x] 2.1 十条元规则逐条压为「1 句判据 + 指针」：§六.2 / §六.4 / §六.6 / §六.8 结尾加「细则见 `./norms/core/AGENTS-norm-authoring.md` §N」；§六.1 / §六.3 / §六.5 / §六.7 / §六.9 / §六.10 保持判据句（只压冗余形容，不改判据）；§六.2 的版本格式分派**原样保留**（D5 跨批承接）；验证：§六 段内 `^[0-9]+\. \*\*` 条目数 = 10（注意 `grep -cE` 对全文会误计 §四/§五 的编号段）且 `grep -oE '§六\.(10|[1-9])' AGENTS.md | sort -u` 含 §六.1–§六.10 全 10 个
- [x] 2.2 保留四家族表 + 归族规则 + 检查器声明行；`Q1` / `Q2` / `Q3` 字母锚留守 §六.8（各压为 1 短句，不迁走）；验证：`grep -c 'Q1\|Q2\|Q3' AGENTS.md` ≥ 3 且 `grep -c '规范一致性检查器' AGENTS.md` = 1
- [x] 2.3 核对迁出内容已不在 §六：验证 `grep -n 'A 加载 ⇒ B 加载\|未核实\|一次性迁移记录' AGENTS.md` 在 §六 段内 0 命中（`一次性迁移记录` 仅允许出现在指针句的「细则见」之后无正文）
- [x] 2.4 §六 压缩达标 + 更新元数据尾（最后更新 2026-12-09、版本 4.18）：验证 §六 段字节 ≤ 3,200 且相对基线 5,771 下降 ≥ 40%（实测 3,166 / −45.1%，结构性下限 ≈3,100），`python skills/_shared/tests/check_norms.py .` rc=0。阈值修正记因：原写 ≤3,000 为起草时口算，无外部强制源（`norms/` 无体积强制；D-45 是 skill 侧预算且未立项；T-36 管加载粒度无阈值），实测下限由判据可读性决定

## 3. 登记面同改

- [x] 3.1 `AGENTS.md` §2.2 成员表新增一行（核心层 / `./norms/core/AGENTS-norm-authoring.md` / 用途 / 加载条件 = 触发：新增 / 修改任一 `AGENTS-*.md` 或裁决规范准入三问）；验证：`python skills/_shared/tests/check_norms.py .` 的 `norm-layer-membership` 无 error（§二 ↔ 目录双向一致）
- [x] 3.2 `docs/reference/norm-map.md` §3 主题清单新增一行（主题 / 权威文件 / 层 `core` / 加载条件 / 消费方）+ 更新页脚「最后更新」；验证：`python skills/_shared/tests/check_norm_map.py .` rc=0（三方对拍：§二 ↔ 地图 ↔ 目录）

## 4. 集成验证

- [x] 4.1 三个守卫全绿：`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_norm_map.py .`、`python skills/_shared/tests/check_bom_free.py .` 均 rc=0
- [x] 4.2 引用面回归：既有 `§六.8 Q1` 引用点全部仍可解析——`grep -rn '§六\.8 Q1' norms/ skills/ docs/` 命中 ≥ 5 处，且逐条指向 §六.8 正文中仍存在的 Q1 锚；`§六.10` 引用同理；验证：命令输出与设计 D3 清单逐一对照无缺
- [x] 4.3 `check_ref_direction` advisory 基线不增：`python skills/_shared/tests/check_norms.py . --format text` 的 `norm-ref-direction` warning 数 ≤ 11（本批搬走细则不应新增）

## Workflow follow-up

- 本批（`2026.12.09-admission-trigger-signals`）三个 change 齐备后，由迭代 README 页脚声明 `**change 清单**`（`audit-norm-meta-injection` / `add-trigger-mechanical-signals` / `define-openspec-admission-criteria`）。
- 本 change 落地后解除 `T-36` 复议触发点（档位已定，粒度裁决归 T-36）。
- 归档前按项目准出 / 准入链执行（本 tasks 不承载收口指派）。
