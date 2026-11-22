# Tasks

## 1. 规范声明（AGENTS-docs）

- [x] 1.1 文档更新 `norms/AGENTS-docs.md` §1.2：按有无清单加 `reference/`；新增一条「契约类文档（接口 / 证据 / 声明 schema）的文档投影落 `docs/reference/contracts/`，[禁止] 计入 `docs/architecture/`（不在架构类型枚举内）」。验证：§1.2 含 `reference/` 与契约落点句；`check_norms.py .` rc=0。
- [x] 1.2 文档更新 `norms/AGENTS-docs.md` §1.8 层 2 目录枚举：在 technical 与 concepts 之间加入 `reference`。验证：层 2 行含 `reference`；层 2 其余枚举零改动；`check_norms.py .` rc=0。

## 2. 文档地图（docs/README）

- [x] 2.1 文档更新 `docs/README.md` §2：保留六行 `| **type** |`，增「规范类型（AGENTS-docs §1.3）」列；表后声明类型 / 落点权威在 norms，本文只做投影。验证：六行仍在且顺序不变；新增列六行均填；`check_docs.py .` rc=0。
- [x] 2.2 文档更新 `docs/README.md` §3：标题改「阅读路径（与 §1.8 四层产物分层正交）」，表后加一句正交说明。验证：标题含「阅读路径」；§1.8 四层表述只出现一次且为指针。
- [x] 2.3 文档更新 `docs/README.md` §4 目标树：`contracts/` 移入 `reference/`；`technical/` 改 `<topic>/README.md`；删 `user-guide/windows-nginx-frontdoor.md`；`concepts/` 标「待建」。验证：树内路径与磁盘一致（`Test-Path` 逐项）；无 `architecture/contracts` 与 `technical/<name>.md` 形态。
- [x] 2.4 文档更新 `docs/README.md` §5 清单状态：改「已建 / 待建 / 待裁决」口径；增 `reference/contracts`；删 windows-nginx；产品状态只指 `charter` §七。验证：§5 无「1.3 未改 / 已适配」字样；`reference/contracts` 行存在。
- [x] 2.5 文档更新 `docs/README.md` §6：增一条「类型模型不在本文维护：类型 / 落点 / 结构权威在 `AGENTS-docs` §1.2 / §1.3 / §1.8，本文只做投影」。验证：§6 含该条；其余纪律条目零改动。

## 3. 契约族迁移

- [x] 3.1 用 `git mv` 把 `docs/architecture/contracts/` 9 文件迁至 `docs/reference/contracts/`，更新 `contracts/README.md` 首行路径文本。验证：`docs/architecture/contracts/` 不存在；9 文件在 `docs/reference/contracts/`；`git status` 显示 rename。
- [x] 3.2 重算契约页内链接：`../system-model.md` → `../architecture/system-model.md`；`../deployment.md` / `../compatibility.md` → `../architecture/...`；`../../reference/{loops,objects,report-schemas}.md` → `../{loops,objects,report-schemas}.md`；`../../../skills/...` 不变。验证：9 文件内无 `../system-model` 裸链；`check_docs.py .` rc=0。
- [x] 3.3 文档更新 `docs/architecture/README.md`：阅读顺序第 5 行改指 `../reference/contracts/README.md`；§3 边界与 §4 树移除 contracts 块并注明已迁参考层。验证：架构 README 无 `architecture/contracts` 链接；`check_docs.py .` rc=0。

## 4. technical topic 化

- [x] 4.1 用 `git mv` 把 5 个 technical 文件迁为 `docs/technical/<name>/README.md`（mode-system / assessment / report-renderer / shared-engine / norm-ownership）。验证：5 个 topic 目录存在且各含 README；旧平铺文件不存在；`git status` 显示 rename。
- [x] 4.2 重算 technical 页内链接（深度 +1）：`../../skills/...` → `../../../skills/...`；`../architecture/...` → `../../architecture/...`；`../reference/...` → `../../reference/...`；contracts 引用同步新路径。验证：5 页无 `../architecture/system-model` 裸链；`check_docs.py .` rc=0。
- [x] 4.3 更新外部引用：`docs/reference/mode-matrix.md`、`docs/user-guide/maintainer.md`、`docs/user-guide/project-owner.md`、`docs/reference/report-schemas.md`、`docs/reference/objects.md`、`docs/technical/report-renderer` / `norm-ownership` 页内的 technical / contracts 链接。验证：全仓 live docs 无 `technical/[a-z-]+\.md` 与 `architecture/contracts` 旧形态；`check_docs.py .` rc=0。

## 5. windows-nginx 迁出

- [x] 5.1 用 `git mv` 把 `docs/user-guide/windows-nginx-frontdoor.md` 迁 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`；文件头补一行「主机运行证据，非产品文档；host 标签待定」。验证：docs/user-guide 无该文件；目标文件存在且首行注明身份。
- [x] 5.2 从 `docs/README` §4 树与 §5 清单删除该文件行。验证：docs/README 检索 `windows-nginx` 零命中。
- [x] 5.3 迁移后代码引用修复：`skills/_shared/tests/test_session_ops_wiring.py` 的 reclaim 投影路径由 `docs/architecture/contracts/reclaim.md` 改为 `docs/reference/contracts/reclaim.md`，并同步 `.dsh/skills` 副本。验证：该测试 12 passed；`check_skill_copy_sync.py` 绿。

## 6. 存量文档欠账

- [x] 6.1 文档更新 `docs/charter.md` §一：补「读者」「不覆盖」两条。验证：§一 含两行；`check_docs.py .` rc=0。
- [x] 6.2 文档更新 `docs/reference/skill-map.md`：4 处 ASCII 图 fence 开标注 `text`。验证：文件内未标注 fence 零处；图内容零改动。
- [x] 6.3 文档更新 `docs/reference/skill-map.md` §6.3：把「废弃」行拆为「回收动词 [有]」与「意图入口 (缺)」两行，后者锚 `charter` §七 / `loops` §4。验证：两行存在；缺口行含「未登记 / (缺)」。

## 7. 契约投影补齐

- [x] 7.1 文档更新 `docs/reference/contracts/evidence.md` §4：补 `fingerprint_scheme` 字段行；表后补四态（comparable / incomparable / missing / stale）指针到 `evidence-contract` §二。验证：字段行存在；指针可达；未复述四态定义。
- [x] 7.2 文档更新 `docs/reference/contracts/report.md`：补 `check_report_schema` 执行点指针（JSON 走 `report.py validate`，markdown 骨架走 `check_report_schema.py --type`）。验证：执行点句存在；指针可达。

## 8. 根 README 重写

- [x] 8.1 重写根 `README.md`：简介 / 特性（五环闭环、三部分载体、判定与放行分离、证据可复核、环境可回收、自举分发）/ 工作方式（五环 + 三部分小图，指针 system-model）/ 仓库内容（AGENTS.md、norms、skills、cli、deploy、openspec、docs、articles、dev-notes）/ 快速开始（`--repo <本仓库>` 占位符）/ 文档导航 / 协作约定。验证：含「特性」节；`D:/code/andops` 零命中；无新增断链（`check_docs.py` 不扫根 README，用 grep 抽查导航链接）。

## 9. 收口验证

- [x] 9.1 运行 `python skills/_shared/tests/check_docs.py .`、`python skills/_shared/tests/check_norms.py .`、`python -m pytest skills/_shared/tests/test_check_docs.py -q`。验证：三条 rc=0；无新增 finding / error。
- [x] 9.2 文档移动完整性核对：`git status` rename 列表 = 契约 9 + technical 5 + windows-nginx 1；全仓 live docs 旧路径零命中。验证：核对结论写入验证报告（qualify 产出）。
- [x] 9.3 调 `and-design-audit`（design 面，docs 全量）与 `and-norm-audit`（norms 改动）。验证：结论落报告；存量项（concepts 未建 / docs/reference 类型已裁）给去向。

## Workflow follow-up

- `windows-frontdoor` host 标签收敛为实际 `<hostname>` 待定。
- 根 README 标题与身份句归 C `add-product-philosophy`；本 change 保留现状。
- 本迭代三件套与证据由 `and-feature-qualify` 收口产出；本 change 不写台账。
