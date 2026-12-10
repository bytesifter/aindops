# 产品理念：坐标会换，判据不变

真值锚：精确端

## 1. 定位与读者

- **本文**：产品理念的概念文档——论证 1.0 到 1.3 的三次组织坐标变化，以及跨版本不变的五条判据；产品身份断言见 [`../../charter.md`](../../charter.md) §二。
- **读者**：决策者、维护者、skill 作者。
- **不覆盖**：规则正文见 `../../norms/`；版本号语义与 tag 映射见 [`../../architecture/compatibility.md`](../../architecture/compatibility.md) §7；历史过程不叙事，只在附录 A 给版本线与指针。
- **断言标注**：① 可核实（附版本 / tag / 文件指针）；② 观点（明示判断）；③ 文内推理（由前文推出）。正文结论依赖版本事实时 [必须] 带版本戳。

## 2. 结构性矛盾

产品换过三次组织坐标：1.0 以规范 + skill + CLI 为坐标（①，附录 A 第 1 行）；1.1 以过程环（4 阶段 / 7 环节 / 2 回边）为坐标（①，附录 A 第 2 行）；1.2 以对象线（知识 / 交付 / 环境 / 治理 / 分发）为坐标（①，附录 A 第 3 行）；1.3 以活动环为第一轴、对象登记为第二轴（①，[`../../architecture/system-model.md`](../../architecture/system-model.md) §10）。

每次换轴都伴随一次身份叙事重写，旧叙事还会留在载体上——1.2 时代的旧身份文案（以「AI 原生」为标签）直到本 change 仍写在 CLI 的描述里（①）。这说明问题不在文案，在结构：**把坐标当身份，换轴就要重造产品**（③）。

## 3. 必要形态：坐标与判据分离

把「组织坐标」与「判据」分成两类东西：

- **坐标可变**：当前坐标 = 活动环第一轴 + 对象登记第二轴 + 每环三部分（调用面 / 执行面 / 判据面）；定义见 [`../../architecture/system-model.md`](../../architecture/system-model.md) §3。
- **判据不变**：五条不变量——规则可加载、动作可调用、产出可判定、对象可回收、能力可自举（② 归纳；身份断言见 [`../../charter.md`](../../charter.md) §二）。

换轴时保留判据，身份就不必重造：1.1 的「证据贯穿全环」、1.2 的「临时对象回收、成果对象固化」、1.0 的「规则可加载 + 动作可调用」，在 1.3 都还有落点（①，附录 A）。

## 4. 代价

- 撤下 AI-native 身份叙事；旧标签已随 2026-12-01 `rename-aindops-surface` 迁移清零（CLI 包 `@aindops/cli`、命令 `aind`、声明面 `aindops.yaml`、主目录 `~/.aindops`、skill 前缀 `aind-*`）。**命名口径**：`AINDops` 是专名，[禁止] 展开为 `AI native for DevOps`；不再以 AI-native 取词（`../../charter.md` §二 身份条已裁）。
- 对象线从第一轴降为第二轴，1.2 的 `lines/` 文档不并存，只由 tag `1.2.0` 保留（①）。
- 1.2 换轴时 business / data 架构文档被 system-model / lines 取代，未承接，形成 F-41③ 的存量缺口（①）。
- 发布环与运营环模板已定义、AINDops 实例未建，当前闭环不完整（①，[`../../charter.md`](../../charter.md) §七）。
- 精确端代价：版本事实会过时，必须带 as-of 并定期复核（②）。

## 5. 边界

- 不把任何一版坐标当作永恒身份；坐标随认知迁移是常态（③）。
- 不以 AI-native 作为产品组织原则；AI 是环中的执行者（①，[`../../charter.md`](../../charter.md) §二）。
- 不承诺未建环；不把「可判定」说成「全自动」——AI 执行能力当前约 L2-L3，判据仍有一部分靠 AI 判 + 人留痕（②，[`../../../articles/ai-native-software-engineering-shape-v2.md`](../../../articles/ai-native-software-engineering-shape-v2.md)）。
- 不是通用工作流引擎；不引入插件运行时与动态代码加载（①，[`../../architecture/compatibility.md`](../../architecture/compatibility.md) §8）。

## 附录 A：版本线（as-of 2026-11-22）

| 版本 | tag | 坐标（第一轴） | 留下的判据载体 | 撤下 / 降位 | 证据 |
|---|---|---|---|---|---|
| 1.0.0 | `1.0.0`（2026-10-27） | 规范 + skill + CLI | 规范路由、skill、自举安装器、五类架构文档 | — | `git show 1.0.0:README.md`；`git ls-tree 1.0.0 docs/architecture` |
| 1.1.0 | `1.1.0`（2026-11-13） | 过程环（4 阶段 / 7 环节 / 2 回边） | 方法论愿景、立项材料（charter）、五类架构延续 | — | `git show 1.1.0:docs/charter.md` §三；`git ls-tree 1.1.0 docs/architecture` |
| 1.2.0 | `1.2.0`（2026-11-17） | 对象线（知识 / 交付 / 环境 / 治理 / 分发） | 对象生命周期、契约族、system-model | 过程环降为方法论愿景；五类架构被 system-model / lines 取代（business / data 未承接） | `git show 1.2.0:docs/charter.md`；`git ls-tree 1.2.0 docs/architecture` |
| 1.3.0 | 在途（tag 待打） | 活动环（定义 / 实现 / 环境 / 发布 / 运营） | 对象登记第二轴、每环三部分（拟） | 对象线降为第二轴；AI-native 身份叙事撤下；business / data 仍缺 | [`../../architecture/system-model.md`](../../architecture/system-model.md) §10 |

## 附录 B：证据与指针

- 版本 / tag 事实：`git tag -l` → `1.0.0` / `1.1.0` / `1.2.0`；`1.3.0` 发布事件待打（[`../../architecture/compatibility.md`](../../architecture/compatibility.md) §7）。
- **衰减率条款**：本页事实以 as-of 2026-11-22 为准；失效顺序为**符号 > 行号 > 取值**——tag 名与文件符号优先，行号只作辅助定位，取值随版本升级会变。
- 相邻文档：[`../../charter.md`](../../charter.md)（身份断言）、[`../../architecture/system-model.md`](../../architecture/system-model.md) §3 / §10（三部分与版本线）、[`../../architecture/compatibility.md`](../../architecture/compatibility.md) §7（版本策略）、[`../../README.md`](../../README.md)（文档地图）。

**最后更新**：2026-12-10
**版本**：1.3.0
