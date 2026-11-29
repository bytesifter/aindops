# Tasks

## 1. 余项消解取证（只读）

- [x] 1.1 复验 ①：`docs/` 下无 `windows-nginx-frontdoor.md`，文件在 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md`，验证：`Test-Path docs/user-guide/windows-nginx-frontdoor.md` = False；`docs/` 递归匹配 `frontdoor|nginx` 0 命中
- [x] 1.2 复验 ②：`docs/technical/` 五个 topic 子目录（mode-system / assessment / report-renderer / shared-engine / norm-ownership），`docs/README.md:97-101` 按子层引用，验证：目录清单 = 5；README 五行可 grep

## 2. 数据类文档补齐

- [x] 2.1 新建 `docs/architecture/data-model.md`：三数据面（台账 / 证据 / 声明）+ 写者 / 读者 + 存储形态（git，无 DB）+ 失效面 + 无 DB 澄清段，验证：`python skills/_shared/tests/check_docs.py .` rc=0，元数据 / 相对链接齐全
- [x] 2.2 `docs/architecture/README.md` 阅读顺序 + 目录树纳入 `data-model.md`，验证：相对链接可达，`check_docs.py` rc=0
- [x] 2.3 `docs/README.md` 文档清单增 `architecture/data-model.md` 一行，验证：`check_docs.py` rc=0
- [x] 2.4 `docs/reference/objects.md` 加「数据 = 架构文档视图，载体归现有四类对象」注记 + 页脚版本，验证：diff 仅注记 / 页脚、五类对象表未改；`check_docs.py` rc=0

## 3. 回归与审计复跑

- [x] 3.1 全量 checker 回归，验证：`check_docs.py` / `check_norms.py` / `check_contracts.py` rc=0
- [x] 3.2 复跑 `and-design-audit` 位置 / 结构关（只读），验证：报告「缺『数据』类文档」不再命中；仍红则记录原因

## Workflow follow-up

- ①/② 的消解证据随报告留痕，不再改文。
- 三件套由 and-iteration-draft 派生；收口走 and-feature-qualify。
