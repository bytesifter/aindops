# Tasks：add-deploy-wait-semantics

> 本 change 为纯规范内容变更（无「实现代码」任务）：测试下限按 `AGENTS-openspec.md` §二 不适用，无需豁免声明；实现跟进（本仓入口等待谓词修复 / 目标项目 spec 对齐）由承接表登记、各仓自建 change，不在本清单。验证锚点：`check_norms.py` 全量、`check_skill_contracts.py`、`openspec validate`、`and-norm-audit` 重跑。文档影响分析（`AGENTS-docs.md` §三）：命中「契约 / 破坏性变更影响下游项目」行 → 任务 3.1 承接表；其余映射行（API / 配置 / 架构 / 愿景）不命中。

## 1. 规范正文（norms/AGENTS-deploy.md）

- [x] 1.1 在 §3.2 之后追加「§3.3 等待语义（早失败义务）」，条文按 design.md D2 草案落笔（可润措辞、不得改变义务强度与边界）：等待类动作定义 + 早失败义务（提前终止并使所在动词非零退出、指明失败对象与首要原因、[禁止] 以等待超时作为唯一失败出口）+ 判定权威（判定出自被等对象真实终态；事件 / 日志线索 [禁止] 单独构成判定；线索缺失 / 延迟 / 不可读 [禁止] 改变判定与超时兜底）+ 非目标段（不要求事件驱动 / watch 机制、不设数值时长阈值、判据枚举属实现、与 `./norms/AGENTS-test.md` §3.2 的主题边界）。验证：新节模态标记全为 [必须] / [禁止] / [推荐]；`Select-String -Path norms\AGENTS-deploy.md -Pattern "SHALL|MUST"` 相对基线（RFC2119 对照表行）零新增命中。✓（SHALL/MUST 0 命中；节号 L105/L121/L144 顺序未顺移；全文件模态命中 108 处全在 [必须]/[禁止]/[推荐] 三档）
- [x] 1.2 元数据随升：文件结尾「最后更新」2026-11-05、「版本」4.1 → 4.2。验证：文末「最后更新 / 版本」各恰好一行（§六.2 禁止重复行）。✓（L304/L305 各一行，2026-11-05 / 4.2）

## 2. 术语索引（norms/AGENTS-glossary.md）

- [x] 2.1 §二 名词索引追加两行：「等待类动作」（概念：入口内以「等待对象到达终态」为语义的执行段）、「早失败义务」（概念：可判定失败必须提前非零退出、禁止超时唯一出口），权威指针均为 `./norms/AGENTS-deploy.md` §3.3，摘要一行不复述定义（glossary 指针式风格）。验证：新行列数与既有行一致；`Select-String -Path norms\AGENTS-glossary.md -Pattern "§3.3"` 命中 2 行。✓（两行插入「执行读面」之后，§3.3 命中 2；全表列数一致；glossary 元数据随编辑按 §六.2 升 2026-11-05 / 0.9 → 1.0）

## 3. 下游承接项登记（dev-notes/requirements/add-deploy-wait-semantics/README.md）

- [x] 3.1 新建承接表 README：头部注记（迭代层需求文档权威、openspec change 引用本文档、判据正文 [禁止] 复制）+ 承接表两行——① andops 本仓：`deploy/deploy.sh` 的 `job_run` 等待谓词跟进（complete ∨ failed 任一终态即返回；现行「只等 complete 烧满 3600s」在 §3.3 生效后即违例）；② 目标项目仓：`deploy-access-chain` / `deploy-orchestration` 等 spec 的义务正文降级为引用 §3.3，仅留项目特有面（等待点清单、探针绑定）。验证：文件含两行承接表；全文不含 §3.3 条文复制（仅指针引用）；判据唯一权威标注为 `norms/AGENTS-deploy.md` §3.3。✓（承接表 2 行；条文关键词零命中；头部标注判据唯一权威 + 引用关系三行）

## 4. 全量校验与审计回归

- [x] 4.1 规范检查器全量：`python skills/_shared/tests/check_norms.py` 与 `python skills/_shared/tests/check_skill_contracts.py`。验证：两命令退出码 0（新节模态 / 元数据 / 引用合规；skill 引用面零破坏——只增节不改号）。✓（`check_norms.py .` 退出码 0、errors 0 / warnings 0——首跑传 `norms` 致根 AGENTS.md 定位失败属用法偏差，脚本要求 norm_root=仓库根；`check_skill_contracts.py` 退出码 0、四面 / 旧名 / 模态 / 章结构 / frontmatter 全 0 命中）
- [x] 4.2 工作台校验与锚点复核：`openspec validate add-deploy-wait-semantics --type change`；`Select-String -Path norms\AGENTS-deploy.md -Pattern "^### 3\.[123]"` 确认节号顺序 3.1 → 3.2 → 3.3、既有锚未顺移。验证：validate 退出码 0（skip_specs 记 INFO）；节号序列符合预期。✓（validate 退出码 0、零 delta 合法；节号 L105 / L121 / L144）
- [x] 4.3 `and-norm-audit` 八维度重跑：重点核对 ② 交叉引用（glossary 两行 ↔ deploy.md §3.3 新锚可达）、⑥ 元数据（版本随升）、⑧ 可执行性（非目标段机制边界清晰）。验证：审计报告无新增违规、确证问题数为 0。✓（八维度 8 通过；确定性双脚本 exit=0；新增锚 test.md §3.2=L108、deploy.md §3.3=L144 实测可达；确证 / 待确认 / 通用项均为 0）
