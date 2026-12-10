# add-repo-pin-declaration-clause 验收证据

- 迭代：2026.12.09-naming-term-convergence
- change：`add-repo-pin-declaration-clause`（D-48）
- 日期：2026-12-09

## 一、条款落点（`norms/team/AGENTS-article.md` §3.10）

| 项 | 落点 | 状态 |
|---|---|---|
| 形态表第三行「全文级声明」 | 形态表（原两形态 → 三形态，导语同步改「三种形态之一」） | ✅ |
| 子节「全文级声明（第三形态）」 | 形态表之后、`## 四、` 之前 | ✅ |
| 字段 `repo` / `as-of` / `covers`（可省略、缺省全文；多仓按 `repos` 列表） | 子节 | ✅ |
| 位置（文首或文末皆可；同篇 [禁止] 两处） | 子节 | ✅ |
| 覆盖范围（缺省全文，可显式收窄；精确语法待样本） | 子节 | ✅ |
| 与 `锚形态` 条衔接（覆盖范围内 [禁止] 再要求逐处 as-of） | 子节 + 原条款加「例外」 | ✅ |
| 与 `[禁止] 裸「文件:行号」` 条衔接（覆盖范围内不算裸引用，范围外照原判） | 子节 + 原条款加「例外」 | ✅ |
| 与 `机器校验` 条衔接（合法声明由 `mode=llm` 放行，首版不改引擎） | 原条款加一句 | ✅ |
| 正例 / 反例 | 子节末两条 | ✅ |

## 二、fixture 与机器候选行为（design D7）

fixture 落 `test-reports/fixtures/`：`repo-pin-positive.md`（声明覆盖全文 + 2 处裸 `路径:行号`）、`repo-pin-negative.md`（声明只覆盖 `acme/tool`，正文越界引用 `other/lib`）。

以最小机器规则集（探针，非正式规则集）跑 `skills/aind-article-validate/engine.py`：

| fixture | 候选数 | 观察 |
|---|---|---|
| 正例 | 1 | 候选照出（**未抑制**）——符合 D7「首版引擎零改动」 |
| 反例 | 2 | 候选照出，越界引用与范围内引用一并成为候选 |

结论：机械面**不区分**正例 / 反例，放行全部交由 `mode=llm` 判断——与 design D7 与条款措辞一致。fixture 保留作后续接入 primitive 时的回归样本。

## 三、校验器跟随与 skill 未改

- `git diff --stat -- skills/aind-article-validate` → **0 改动**：规则集运行时自规范抽取，规范修订后自动跟随（本 change 未动 skill，符合 proposal 预期）。
- 新条款为 `mode=llm` 判据，故进入 llm 规则集而非机器候选清单；机器候选行为见 §二。

## 四、规范自洽

| 判据 | 结果 |
|---|---|
| `check_norms.py .` | errors 0 / warnings 11（与 master 基线同数） |
| §3.10 三形态互斥且穷尽 | 是（地址式 / 嵌入式 / 全文级声明；无第四形态、无重叠适用） |
| 与 `:260` / `:261` / `:263` 无矛盾 | 是（三处均以「例外」形式衔接，未改写原判据本体） |
| 同篇两处声明 | 明文 [禁止] |

## 五、遗留（Open Question）

`covers` 的行号区间精确语法未定（design Open Question）。本仓无采用该形态的存量文章，暂缺真实样本；待出现多仓 / 分章引用的实践后另案收敛，不阻断本 change 归档。
