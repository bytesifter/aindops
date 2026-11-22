# Tasks

## 1. 模型声明（system-model）

- [x] 1.1 文档更新 `docs/architecture/system-model.md` §2 注记：「环的两个部分」整句替换为「环的三个部分 = skill 部分（调用面）+ 机制部分（执行面）+ 判据部分（判据面）」，并写明三部分不外推到对象登记、权限、接口、缝与分发。验证：§2 检索「三个部分」命中、检索「两个部分」零命中；注记与 §3 表述一致。
- [x] 1.2 文档更新 `docs/architecture/system-model.md` §3：标题与导语改「环的三个部分」；表由 2 行扩为 3 行（skill / 机制 / 判据），列名用「承载形态」并按 D5 声明「载体」只指 §2 的 skill / entry / CLI；删除「两部分缺一，环不闭环」，改为「三部分是八项判据中负责 / 门 / 证据的载体展开，闭环仍按 `../charter.md` §五 判定」；末段补 D4 模型边界三行。验证：表 3 行可检索；「两部分缺一」零命中；`charter` §五 链接可达；design-audit 内容关通过。

## 2. 投影清单（skill-map / loops）

- [x] 2.1 文档更新 `docs/reference/skill-map.md` §1 定位与口径：由「skill 层 + 机制层」扩为「skill 层 + 机制层 + 判据层」，回答句补「判据面消费哪些规范与契约」。验证：§1 两侧表述一致；skill 计数 28 不变。
- [x] 2.2 文档更新 `docs/reference/skill-map.md` §6 导语改三部分并指向 system-model「环的三个部分」；新增 §7「判据层清单（三已建环）」——按 D6 只列规范指针（节）与契约指针，声明不并入 §3 计数，缺口留发布 / 运营两行。验证：§6 导语零「两个部分」；§7 三已建环各有一行、指针均指向存在的文件 / 节；§3 计数行仍为 28。
- [x] 2.3 文档更新 `docs/reference/loops.md` §1 加一条「载体结构见 `../architecture/system-model.md` §3；本文只写八项判据与现状」。验证：新增条目可检索；八字段（目的 / 触发 / 对象 / 负责 / 门 / 处置 / 证据 / 终态）与契约正文零改动（`git diff` 确认）。

## 3. 产品层与导航

- [x] 3.1 文档更新 `docs/charter.md` §五：在八项判据后补一条「三部分载体（skill / 机制 / 判据）是负责 / 门 / 证据的载体展开；本节八项是唯一闭环判据，[禁止] 另立『三部分缺一即闭环』的第二套判据」；§九 闭环红线措辞对齐。验证：§五 与 §九 表述一致；「唯一闭环判据」可检索。
- [x] 3.2 文档更新 `docs/README.md` §6 单一模型行：补「五环（含每环三部分）」。验证：该行含「三部分」；§6 其余纪律条目零改动。
- [x] 3.3 文档更新根 `README.md` 首段：把「由 skill 部分与机制部分构成」替换为三部分表述（调用面 / 执行面 / 判据面）；整篇重写留 B。验证：首段含「三部分」；`D:/code/andops` 等绝对路径仍未清理（记 B 待办，不阻断本 change）。

## 4. 收口验证

- [x] 4.1 运行 `python skills/_shared/tests/check_docs.py .` 与 `python skills/_shared/tests/check_norms.py .`，验证：两条命令 rc=0，docs 页脚与链接无新增 finding、规范无新增 error。
- [x] 4.2 三部分口径一致性核对：在 6 个改动文件内 grep「两个部分」「两部分缺一」应零命中，grep「三个部分」「三部分」命中且表述一致。验证：核对结论写入验证报告（qualify 阶段产出）。
- [x] 4.3 调 `and-design-audit` 对 `system-model.md` 与 `charter.md` 跑位置 / 结构 / 内容三关。验证：0 条不合规；存量欠账（如 charter 缺读者 / 不覆盖）记为 B 待办，不阻断本 change。

## Workflow follow-up

- 本 change 落完后按 A → B → C 顺序推进：B `converge-docs-taxonomy` 消费三部分措辞，C `add-product-philosophy` 消费模型边界。
- 本迭代的三件套（requirements / design / test-plan）与证据由 `and-feature-qualify` 收口时产出；本 change 不写台账。
- 存量 finding 收口留痕：两条 finding（机制载体词汇超出 §2、两部分缺一构成第二套闭环判据）的处置已落 `dev-notes/analysis/20261122-ring-three-parts-audit/report.md`；qualify 收口报告引用该审计报告，未入台账事项（补登 / 由 C 承接）交 master 侧裁决。按 `AGENTS-openspec.md` §二，收口动作不进 tasks 追踪，故列此节。
