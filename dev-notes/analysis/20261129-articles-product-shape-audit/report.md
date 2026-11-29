# 报告：五项目 articles 产物形态只读复校（2026-11-29）

## 入口指纹

- branch：`feature/converge-article-docs`
- worktree：`D:\code\andops\.agents\worktrees\converge-article-docs`
- host：`LAPTOP-54A5IK37`
- session：`session-de986dfc-1ff6-47b9-9df5-5b62b61dbbce`

## 方法

- 只读扫描五个同级项目的 `articles/*.md`，排除 `README.md` / `publish-ledger.md`（非文章）。
- 命名分类：`numbered`（`^\d{2}-`）/ `a-series`（`^a\d+-`）/ `versioned`（`-vN.md`）/ `descriptive`。
- 结构判定：H2 是否全部连续编号（`^## [一二三四五六七八九十]+、`）；非正文元信息块（`## 题眼` / `## 学什么` / `## 前置依赖` / `## 总结` / `## 延伸思考` / `## 背景` 等）。
- 不写他仓文件；计数为只读扫描事实，语义处置建议由各项目决定。

## 总表

| 项目 | 文章数 | 命名形态 | H2 编号 | 元信息块 | 判定 / 建议 |
|---|---:|---|---|---|---|
| andops | 8 | descriptive 6 / versioned 2 | 63/63 | 0 | 存量豁免 `testing-lead-*` 4 篇；其余合规 |
| myagent | 27 | numbered 23（`00`–`22`）/ descriptive 4 | 203/219 | 01/02/03 各 5 | 编号主体合规（`00` 起）；`syntax-decode-*` 3 篇无篇号；结构违规 4 篇 |
| myllm-example | 15 | a-series 15 | 114/114 | 0 | 命名不合规（`aNN-`），需改名或项目豁免；缺 `a04`/`a05` 需索引说明 |
| ops-tools | 2 | descriptive 2 | 14/14 | 0 | 合规 |
| opencode-plan-mate | 1 | descriptive 1 | 12/13 | 1 | 命名合规；`## 背景` 非编号 → 结构违规 |

## 逐项目明细

### andops（本仓）

| 文件 | 形态 | 判定 |
|---|---|---|
| `ai-native-skill-development-survey.md` | 单篇 | 合规 |
| `ai-native-software-engineering-shape.md` | 单篇 | 合规 |
| `ai-native-software-engineering-shape-v2.md` | 多版 `-v2` | 合规 |
| `ai-native-software-engineering-shape-v3.md` | 多版 `-v3` | 合规 |
| `testing-lead-map.md` | 历史系列（无篇号） | 豁免 |
| `testing-lead-test-design.md` | 历史系列（无篇号） | 豁免 |
| `testing-lead-test-layers.md` | 历史系列（无篇号） | 豁免 |
| `testing-lead-management.md` | 历史系列（无篇号） | 豁免 |

豁免依据与复议点见 `articles/README.md`（本仓项目级声明面）。§3.1 / §3.4 / §4.2 其余检查项仍逐篇适用。

### myagent

- 编号 23 篇：`00-harness-overview.md` … `22-content-paths-comparison.md`——`00` 是正文首篇，不是索引；本复校据此把规范定为「`00` 或 `01` 起」，不强制 `00` 专位。
- 描述名 4 篇：`syntax-decode-async.md` / `syntax-decode-structure.md` / `syntax-decode-type.md`（共享前缀系列但无篇号，需豁免或改名）；`llm-context-compression-intro.md`（单篇，合规）。
- 结构违规 4 篇：`01-agent-cognition.md` / `02-asyncio-foundation.md` / `03-react-loop.md` 各含 `## 题眼` / `## 学什么` / `## 前置依赖` / `## 总结` / `## 延伸思考`；`09-agent-lifecycle.md:324` 含 `## 结语：…`（非编号）。合计 16 个非编号 H2（219 中）。

### myllm-example

- 15 篇均为 `a01-`…`a17-` 形态（缺 `a04` / `a05`）——与 §2.2 的 `NN-` 形态不一致，需改名或项目层豁免；篇号缺口须在系列索引说明。
- H2 114/114 全部编号，未见元信息块。

### ops-tools

- `ocr-deep-dive.md` / `registry-beginner-guide.md` 两篇描述名单篇；H2 14/14；合规。

### opencode-plan-mate

- `opencode-plugin-dev-guide.md` 单篇；`## 背景`（第 5 行）非编号 H2 → 结构违规（12/13）。

## 机器规则验证（§2.2）

规则集：[ruleset.json](ruleset.json)（`filename_pattern` 机械规则 + 系列完整性 `mode=llm`；`coverage_gaps` 记录「单篇 vs 系列成员需写作规划索引」）。

| 样本 | 机械结果 | llm 判定 |
|---|---|---|
| `01-x.md` | pass | 系列篇号形态合法 |
| `00-x.md` | pass | `00` 起合法（项目内一致即可） |
| `x-v2.md` | pass | 多版形态合法 |
| `x.md` | pass | 单篇合法 |
| `a01-x.md` | pass（kebab） | 旧 `a` 前缀系列，未声明豁免 → 改名或豁免 |
| `我的文章.md` | finding | — |
| `X 名称.md` | finding | — |

`a01-x.md` 的机械层放行是设计内的：单篇 vs 系列成员无法仅凭文件名判定，故系列语义落 `mode=llm`；finding 由 llm 规则出，`coverage_gaps` 已如实记录该缺口。

## 处置建议（follow-up，均不在本 change 改他仓）

1. **andops**：4 篇 `testing-lead-*` 已入 `articles/README.md` 豁免；其余 4 篇合规，无需动。
2. **myagent**：`syntax-decode-*` 3 篇二选一（改名 `NN-` / 项目豁免）；`01/02/03/09` 的结构治理归项目侧。
3. **myllm-example**：15 篇 `aNN-` 二选一（改名 `NN-` / 项目豁免）；补 `a04`/`a05` 缺号说明。
4. **opencode-plan-mate**：`## 背景` 改为编号 H2 或并入开篇。

**最后更新**：2026-11-29
**版本**：1.0.0
