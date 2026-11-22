# Tasks

## 1. 指纹口径与三态比较（设计 D1/D2）

- [x] 1.1 编写测试：`skills/_shared/tests/test_worktree_merge_check.py` 增「口径哈希稳定性」「三态判定（comparable / incomparable / missing）」「旧证据无 scheme 归 missing」用例；验证：先跑出失败断言（TDD 红）
- [x] 1.2 实现 `fingerprint_scheme(excludes, algo)`（排除段排序 + 稳定序列化后 sha256 取前 12 位）；验证：1.1 的口径稳定性用例转绿
- [x] 1.3 实现证据指纹比较三态并接入 `_evidence_result`、`checks_status`、`layer_status`、`_absent_reason` 四处；验证：1.1 的三态用例全绿，`incomparable` 的 reason 含双方 scheme 与 fp 前 7 位
- [x] 1.4 入口证据写入增 `fingerprint_scheme`：`deploy/deploy.sh:411` 的 `summary.json` 与 `:434` 的 markdown 报告行；验证：跑一次 `deploy.sh test`（或离线伪造摘要）后 summary 含该字段
- [x] 1.5 文档更新：`evidence-contract.md` 增 `fingerprint_scheme` 字段与三态语义（`gate-contract.md` 属 `worktree_gate.py` 契约、不改；三态语义并入证据契约）；验证：`check_contracts.py` 与 `check_skill_contracts.py` 绿

## 2. 判定器绑定 HEAD（设计 D4）

- [x] 2.1 编写测试：判定器内容与 `HEAD` blob 一致时不阻断；工作区未提交改动判定器时 `allowed=false` 且 reason 含「判定器与 HEAD 不一致」；验证：新增用例先红
- [x] 2.2 实现 `judge` 入口自校验（只校 `worktree_merge_check.py` 自身，常量缓存单次进程内结果）；验证：2.1 用例转绿
- [x] 2.3 文档更新：`gate-rubric.md` §二 记「判定器身份 = HEAD blob」与口径三态 finding（`gate-contract.md` 属另一模块、不改）；验证：`check_norms.py` 绿

## 3. gate-changing change 的 bootstrap 通道（设计 D3）

- [x] 3.1 编写测试：diff 触碰门禁规则文件集时判「需 bootstrap」，未触碰时判「不需」；bootstrap 只解锁口径自指、不豁免层证据；验证：新增用例先红
- [x] 3.2 实现触发判定（规则文件集闭集）与双指纹留痕字段（分支口径 fp + master 口径 fp + `bootstrap: true`）；验证：3.1 用例转绿
- [x] 3.3 文档更新：`gate-rubric.md` §五 增 bootstrap 处置态、`verify-standards.md` 增「双指纹留痕 + 合并后 master 复核」义务；验证：`check_skill_contracts.py` 绿
- [x] 3.4 集成验证：以本 change 自身为样例跑一次 bootstrap 判定，产出含两枚 fp 的判定摘要入库 `dev-notes/feature/2026.11.22-skill-evidence-engine/test-reports/`；验证：摘要内两枚 fp 与 `bootstrap: true` 均可读

## 4. 迭代形态读取 ref 化（设计 D5）

- [x] 4.1 编写测试：同一分支「工作树直读」与 `--ref master` 两种口径下 `read_iter_form` 结论一致；`--ref` 模式下纯文档迭代不再被误判「三件套缺失」；验证：新增用例先红
- [x] 4.2 实现 `read_iter_form_at(dirpath, iteration, ref)`（复用 `_read_at`），`read_iter_form` 降为 `ref="HEAD"` 包装，`_pure_exempt_now` / `_pure_doc_exempt_now` 传同一 ref；验证：4.1 用例转绿
- [x] 4.3 文档更新：`worktree_merge_check.py` 模块头「形态读取」口径注记与 `verify-standards.md` 对应句；验证：`check_norms.py` 绿

## 5. 完整性第 3 项窗口类（设计 D6）

- [x] 5.1 编写测试：tasks 行尾 `<!-- window -->` / `<!-- cross-domain -->` 标注与正文关键词派生优先级；verdict 增 `windowed` / `cross-domain` 两态且 `undecidable` / `incomplete` / `complete` 语义不变；验证：新增用例先红
- [x] 5.2 实现标注解析与 `completeness_verdict` 增量字段（`window` / `cross_domain` 计数 + 两态）；验证：5.1 用例转绿
- [x] 5.3 文档更新：`gate-rubric.md` §三 增「窗口内任务 / 跨域交接」类与处置表、`verify-standards.md` 同步；验证：`check_skill_contracts.py` 绿

## 6. 回归与集成

- [x] 6.1 全量跑 `skills/_shared/tests/test_worktree_merge_check.py` 与 `check_contracts.py` / `check_skill_contracts.py` / `check_norms.py`；验证：全部 rc=0
- [x] 6.2 以本树为样例跑一次完整判定（`worktree_merge_check.py judge`），核对三态、判定器自校验、bootstrap 三处新增行为在同一份结果里共存且不互相冲突；验证：结果含 `comparable` 或 `incomparable` 明确态，无「证据缺失」误报

## Workflow follow-up

- 归档前满足项目评审要求（由上层治理能力从 `openspec list` 的 `complete` 状态驱动）。
- 合并后由 master 侧复核对 bootstrap 演示证据的判定结论。
