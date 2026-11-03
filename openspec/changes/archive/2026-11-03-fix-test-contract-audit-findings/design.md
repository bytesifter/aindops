# Design

## Context

9 条 finding 全部有 `<file>:<lines>` 证据（清单唯一权威 = `dev-notes/test-reports/declare-test-activation-and-carrier/consistency-report.md`），在当前 master 逐一复核仍成立。代码面现状：

- **受限解析器同构两份**：gate（`worktree_merge_check.py` `test_units_of` 的键值分支与列表项分支）与入口（`deploy/deploy.sh` 内嵌 Python，`test_units_for` 的同规则解析）。两处都拦了锚点 / 流式 / 缩进（deploy.sh:77 值位 `&`/`*` 检查、:107 layers 流式检查），唯独没拦 value 位折叠指示符——`name: >` 落进 `kv[5:].strip()` 得名 `>`，通过全部形状校验（gate 侧 :440-452 仅查非空与枚举）。
- **tu_err 流转**：gate 结果结构 `{ allowed, reasons[], per_layer, ... }`（:53 契约），`tu_err` 仅在激活层检查（:751 `if tu_err and layer != "e2e"`），unit / systest 双双被表态段显式豁免时损坏声明面不进任何输出。
- **carrier 口径三处**：`AGENTS-test.md` §3.2 必含字段清单（:117，不含 carrier）、模板 `test-report.md`（:42「必带」）、`deploy.sh:192` 注释（援引 §3.2 不存在的「记 null」约定；实际行为 :213 空 = 省略字段）。
- **指针落空**：`AGENTS-test.md` §1.3（:65）「消费契约见 `./norms/AGENTS-deploy.md` §10.1」——§10.1（AGENTS-deploy.md:256-263）只承载 `deploy/project.yaml` 声明面形态，无表态段内容；表态段 fence 格式实际由 §1.3 自身写死。
- **归档失真两处**：归档 design.md :65（决策 3 本仓实现 shared-runner）vs :85（Risks 旧稿「只实现 local 装配」）；测试计划 README :4「义务 4 份」vs :33「三份证据」。
- 入口侧解析器无独立单测面（`deploy/tests/` 仅 entry-contract.test.sh）；gate 侧守卫 39 用例（`test_worktree_merge_check.py`），畸形清单（:327-334）覆盖流式 / 锚点 / 缩进 / 枚举，无折叠。

## Goals / Non-Goals

**Goals:**

- §10.1 折叠禁令在 gate 与入口两份解析器上执行闭环（fail-closed 报行号）
- 声明面损坏在任何路径（含全层豁免）都可见，且不改变豁免合法性判定
- carrier 证据字段约定收敛到 §3.2 单一权威，实现面注释 / 模板措辞对齐
- 消灭两处归档文档失真与一处落空指针

**Non-Goals:**

- 不改门禁判定语义（allowed 判据、三态语义、义务份数对账算法均不动）
- 不给入口解析器新建单测基建（权威锁定在 gate 单测，入口靠同构 + 现有 systest/e2e 回归）
- 不把渲染面 `evidence_emit` 重写为模板结构（仅收敛「声明」，不做行为改写）
- 不处理核对报告外的新发现（如实施中新 finding，另行记账）

## Decisions

- **D1 折叠拦截 = 值指示符单点判定，复用锚点检查位**：在两份解析器已有的值位语法检查处（deploy.sh:77 `startswith(("&", "*"))`、gate 同构位置）把判定集扩为 `&` / `*` / `>` / `|`（前缀匹配即覆盖 `>-` `|2` 等修饰形态）。理由：受限文法（§10.1 合法输入域 = 平铺列表 + 键值对 + `#` 注释）中合法 value 不可能以这四个字符开头，前缀判定无假阳性；单点判定一处扩集两侧同构，逐键分支内检查会漏 `carrier: >` 且代码重复。备选「value 位独立 if」被否：与锚点检查重复，且新增分支易与既有流式检查产生覆盖缝隙。
- **D2 全层豁免可见性 = result 增 `notes[]` 非阻断通道**：`tu_err` 在「所有非 e2e 层均被表态段显式豁免」时写入 `notes`（带行号与 fail-closed 字样），`allowed` 判据仍只看 `reasons`。理由：核对建议明说「附非阻断提示」，豁免是人判的合法通道，改判 blockers 会违反三态语义；新增 key 对消费方（qualify / admit 读 JSON）是 additive 兼容。备选「进 reasons」被否：把合法豁免路径变成 fail，等于架空显式豁免。
- **D3 carrier 口径权威 = 收敛回 `AGENTS-test.md` §3.2**：§3.2 必含字段清单补 `carrier`（unit / systest 随入口装配产出携带；端到端 / 退化单位无声明**省略字段**，不写 null），`deploy.sh:192` 注释改述实际行为并指 §3.2，模板 :42「必带」改「按 §3.2 携带」。理由：字段契约属测试证据规范主题，§六.7 单一权威要求收口在 §3.2；模板是 skill 侧产物示例不是契约权威。备选「权威放模板」被否：模板随包分发、版本漂移，规范才是跨项目契约。
- **D4 §1.3 指针 = 自足化，删落空引用**：消费契约括注改为本节自足表述（表态段由合并门禁机械解析，格式即本节 fence 定义），声明面形态指针维持既有 §1.2 / §1.4 的 §10.1 指针不变。理由：表态段消费契约属测试规范主题，写进 §10.1 属主题越界（备选方案被否）；格式本就在 §1.3 写死，指针原本就无增量信息。
- **D5 模板结构声明 = 改口为「形状示例」**：`test-report.md` :5 的「唯一权威」改为「两件套与字段约定的唯一权威在 `AGENTS-test.md` §3.2；本模板给 report.md 形状示例，渲染面实际结构以入口 `evidence_emit` 为准」，模板正文小节按此口径微调。理由：核对判定其为「既有差异、无行为影响」，收敛声明即可，行为改写超范围。
- **D6 归档勘误 = 只改失真句、留痕不改史**：归档 design.md :85 Risks 行更新为与决策 3 一致的表述（本仓已实现 shared-runner 装配分派），句尾加一行勘误标记（含本 change 名）；测试计划 README :33「三份证据」改为按义务面口径（unit andops / cli 两份 + systest 一份 + e2e 一份 = 4 份）。不动归档 change 的 tasks 勾选历史与其他正文。理由：核对报告明示「留归档前人判或后继修正」，失真会误导读者；只改失真句保持归档的史料性。
- **D7 折叠拦截的测试权威 = gate 单测，入口同构走回归**：`test_worktree_merge_check.py` 畸形清单补折叠用例（`name: >`、`carrier: |`、`name: >-`），断言报「不可解析 + 行号」；入口侧不建新测试基建，以同构补丁 + 现有 systest / e2e 全动词演练回归兜底，并在两处解析器注释中互相指认同构关系（现状已有「§10.1 同规则」注释，维持）。理由：解析逻辑本仓单源两份、gate 侧有现成守卫面；为入口内嵌 Python 另起测试框架属过度建设。

## Risks / Trade-offs

- [值位前缀判定理论上误伤 `>` 开头的合法自定义单位名] → 受限文法本就未定义此类名字的合法形态，fail-closed 是 §10.1 既定方向；单测锁定该判定，误伤时项目改名成本趋零（单位名是项目自声明）
- [`notes[]` 新 key 对既有消费方未知] → additive，`allowed` / `reasons` 契约不变（:53 结构注释同步更新）；消费方按 JSON 字段宽容读取，qualify / admit 无硬编码 schema 校验
- [归档产物改写有「改史」争议] → 核对报告明示授权后继修正，勘误带标记可追溯；只动失真句不动判定性历史
- [报告行号已漂移（文件演进），finding 行号不等于实施行号] → tasks 以符号锚（函数名 / 注释锚 / 唯一短语）定位，不以报告行号为实施依据

## Migration Plan

单分支单轮完成：实现 → 副本同步（skills/ 命中共享引擎与模板，`.opencode/skills/` 随轮镜像）→ gate 单测全量（39 + 新增）→ 经入口分层测试（unit / systest / e2e 按声明义务）。行为变化仅对「声明含折叠指示符」的项目生效，现网 `deploy/project.yaml` 为合法平铺形状不受影响；证据面无字段增删，历史证据对账不受影响。回滚 = revert 本轮实现 commit（无数据迁移、无配置变更）。

## Open Questions

无——剩余未知（如折叠用例的具体断言文案）不改变方案与任务拆分，属实施期细节。
