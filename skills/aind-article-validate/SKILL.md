---
name: aind-article-validate
version: 0.4.4
description: "技术文章校验（多源独立评审）：默认依项目本地规范校验（运行时经项目根 AGENTS.md 抽取规则集），可选按配置注册的外部平台标准（CSDN 等网页）独立评审打分。每源独立报告、不混合分数。当用户要检查/校验/审查一篇技术文章（markdown）质量、发布前自检、或按指定平台标准做发布评审时使用。反触发：非 markdown 文档、纯代码文件、配置文件不校验。"
metadata:
  requires:
    bins: [python3]
---

# aind-article-validate 技术文章校验（多源独立评审）

本 skill 校验一篇技术文章（markdown）的发布就绪度。**判定标准不在本文件内**：所有判定来源——本地规范或外部平台标准——都在运行时抽取（**规范驱动**）。默认仅基于项目本地规范校验（findings + 红线 hard-fail，无外部评分）；可按配置注册的外部平台标准做独立评审打分。

**执行入口 vs 操作对象**：执行入口 = 用户**手动触发**；操作对象 = 一篇技术文章（markdown 路径）。
**标准权威源**：本目录 `sources.yaml`（源注册表）+ `references/red-lines.md`（红线映射机制，随 skill 分发）。

## 目标（终态，AI 判定）

对每个选中源产出一份**独立校验报告**（findings 按维度分组 + 红线 hard-fail 段 + 可选评分段 + 覆盖缺口段）；多源运行不混合分数、不汇总；报告事实清楚到人可决策是否发布。

## 执行入口

用户手动触发；调用 `engine.py` / `cache.py` 时 [必须] 用本 skill 目录的**绝对路径**（运行时工作目录是用户项目，不是 skill 目录；`engine.py`、`sources.yaml`、`cache.py` 与 `references/` 均在本目录下）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `validate` | 能力 | 知识 | observe→assess | — | — | report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `object`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `<文章路径>` | 可选 | 无（以用户显式给定为主） | 路径 | skills/aind-article-validate/engine.py --ruleset | 取声明默认 |
| `--sources <names>` | 可选 | `norm` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |
| `--fix` | 可选 | 关闭 | 布尔 | skills/aind-article-validate/engine.py --fix | 取声明默认 |

- `<文章路径>`：待校验的 markdown 文章
- `--sources <names>`：选择源子集；`all` = norm + 全部已注册 url 源
- `--fix`：（用户要求修复且确认后）仅重跑规则集中标记可修的安全项

输出为逐源独立报告（语言遵循适用规范的语言政策条款，未抽取到时默认简体中文；机器字段保留英文）。


## 安全红线（永久 · 不随档位放宽）

- **L2/L3 永远只报告**：[禁止] 自动改写文章内容；需猜测项只报告不修。
- **唯一可写动作**：`engine.py --fix` 仅修规则集中标记 `fix` 的安全项，且 [必须] 用户要求修复并确认后才执行。
- **规范缺位不臆断**：本地源定位不到适用规范时 [必须] 声明缺位并提示，[禁止] 臆断、[禁止] 退回内置规则。
- **评分元数据全部来自源文本**：`scoring` 仅当源自身定义了权重/分级/扣分规则才填充，skill [禁止] 内置、[禁止] 臆造；分级含义按源自身定义，[禁止] 附加「可直接发布」等非源语义。
- 事实核查 [禁止] 用 AI 自身知识臆断对错：无法通过可预测 URL 核对的断言一律标「未验证」。

## 需要做的事（义务）

- **[门禁] 源选择**：读本目录 `sources.yaml` 确定所选源（用户显式 `--sources`；默认 `norm`；`all` = norm + 全部 url 源）；**本地源**读项目根 `AGENTS.md`（唯一入口）定位规范体系、判定项目类型、按路由表确定适用规范集，不假设任何具体规范文件名；**URL 源**逐个 `webfetch` 抓取源文本，失败或解析不到正文 → 该源报告标注「抓取/抽取失败」，不阻塞其他源；本地源规范缺位 → 声明缺位即停（见停止）；待校验文章路径未指定时，仅当当前项目确实存在 `articles/` 或 `docs/` 时作可选兜底扫描，两者皆无则提示用户提供路径。
- **[义务] 规则集抽取 + 缓存（每源一份）**：本地源以适用规范文件为抽取输入；URL 源把抓取文本写入缓存根临时文件（`<缓存根>/fetched-<源名>.txt`）；先查缓存再按需抽取（`cache.py get/put`，命中打印路径 exit 0，未命中打印 MISS exit 1）；规则集 schema（schema_version 2）每条规则**必引「规范依据（文件 + 节）」**——`mode=machine` 须映射到原语目录中的 `primitive` + `params`，`mode=llm` 为语义判定清单项；无法映射到任何原语的规则回落 `mode=llm` 并追加 `coverage_gaps`（`{id, reason, norm}`），报告显式列出，[禁止] 静默丢弃；`dimension` 取值随源，不强制映射固定四维；缓存 key = sha256(抽取输入 + `SKILL.md` 哈希 + `engine.py` 的 `ISA_VERSION`)，缓存根 `~/.cache/opencode/skill-cache/aind-article-validate/`（`$XDG_CACHE_HOME` 优先），不写 skill 目录；**规则集溯源（F-57）**：缓存条目按 `sha256(ruleset)` 版本化保留（`<source-key>-<ruleset-hash>.json` + latest 指针），`source_hash` 记抽取输入 key、`ruleset_hash` 记规则集内容哈希；同源两次抽取结果不同时保留两份条目、报告写明所用哈希，[禁止] 以覆盖写使差异不可见；复跑指定哈希时 `cache.py get --ruleset-hash <hash>` 命中对应副本。
- **[义务] L1 格式合规（确定性）**：运行 `engine.py`（绝对路径）传规则集，只执行 `mode=machine` 机械规则；解析输出 `findings`（含 `dimension/rule/severity/issue/line/norm/fixable`）与 `coverage_gaps`。
- **[义务] L2 内部质量（AI 判断）**：依据规则集中内部质量类规则（`mode=llm` 项 + 抽取到的结构/事实纪律要求）逐项评估，子维度与判定来源随抽取结果不预设固定映射；每项输出 `子维度 / 判断(达标/部分/缺失) / 依据(引用文章具体位置)`，给依据而非纯打分，允许人工覆核。密度 / 节奏类判定（coverage_gaps 记回落者）[必须] 附指纹计数（如每千字密度、同款开场段数），跨篇引用类判定 [必须] 附被引定位（篇 + 节 + 原句）——结论引用可复核事实，不悬空（判据见 ./norms/team/AGENTS-article.md §3.5）。
- **[义务] L3 事实核查（AI + webfetch）**：从文章抽取可验证技术断言，对照权威外部源核对——库/版本 → PyPI / GitHub releases，仓库/链接 → GitHub 仓库页，模块/签名 → 官方文档或源码；主观类比归 L2 可读性不核查；每条输出 `断言 / 核对源(URL+抓取时间) / 结论(正确/错误/未验证) / 依据`。
- **[义务] 独立报告（每源一份）**：报告体例（findings 按维度分组 / 红线 hard-fail / 评分 / 覆盖缺口）见 `references/red-lines.md` 与源自身定义；默认 norm 源规则集无 `scoring` → 报告不含评分段；多源运行逐源输出，不混合分数。报告头 [必须] 记 `source_hash` / `ruleset_hash`（来自 `engine.py` 输出的同名字段；L2/L3 无 engine 时记规则集文件哈希），供跨机复跑对拍。

## 停止（目标塌）

- 本地源定位不到适用规范（规范缺位）→ 声明缺位并提示即停，[禁止] 臆断、[禁止] 退回内置规则。
- URL 源抓取失败 → 该源标注「抓取/抽取失败」记账继续（不阻塞其他源）；全部源失败 → 报告失败即停。

## 标准驱动

- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。
- 红线 → hard-fail 映射机制（判定来源、machine/L2 分工、超范围不查）[必须] 运行时引用 `references/red-lines.md`。
- 源清单与注册方式以本目录 `sources.yaml` 为唯一权威（norm / csdn / csdn-rules 等，按需增删；JS 渲染页 webfetch 抓不到正文则留注释不注册）。
- 规则集 schema（schema_version 2）、缓存键与缓存根口径见义务条目与 `sources.yaml` 注记；原语目录（ISA）见下方额外章。

## 反触发

- **非 markdown 文档**、纯代码文件、配置文件 → 不触发本 skill。
- 文章写作 / 生成 → 不在本 skill 范围（写走 `AGENTS-article.md` 规范与写作流程）。

## 与共享模块的协作边界

- 本 skill 不依赖 `./skills/_shared/` 运行时模块；`engine.py` / `cache.py` 为 skill 私有确定性脚本（机械层），L2/L3 推理层留 AI 指令。

## 源模型（权威源：本目录 sources.yaml）

```
  sources.yaml（skill 全局注册表，随 skill 部署）
    norm        type: local   项目本地规范（经项目根 AGENTS.md 运行时定位）
    csdn        type: url     CSDN《标注专家质量判定标准》——含权重/分级/扣分表，可打分
    csdn-rules  type: url     CSDN《社区内容创作规范》——发布红线清单，无评分
    ...（按需增删；JS 渲染页如掘金小册 webfetch 抓不到正文则留注释不注册）
```

- 每个选中源**独立**执行完整校验、独立出报告；多源运行**不混合分数、不汇总**
- 评分**随源而定**：仅当源文本自身定义了权重/分级/扣分规则时才打分

## 原语目录（ISA，engine.py 支持）

| 原语 | 参数 | 覆盖（示例） |
|------|------|-------------|
| `regex_line_scan` | `pattern`, `scope`(all/outside_fence/body/front_matter), `exclude_setext?` | 正文禁 `---`；`pattern` 按**行首锚定**解释（`match`），须自锚定 `^`（如 `^.*TODO`）才能命中行中位置，未锚定记 coverage_gap |
| `heading_sequence` | `max_delta` | 标题跳级 |
| `code_fence_info` | `required` | 代码块须标语言 |
| `filename_pattern` | `pattern` | 文件名 kebab-case |
| `bytes_fact` | `kind`(encoding/bom/eol), `expected` | UTF-8 / LF |
| `wordlist_match` | `scope`(heading/body), `level?`, `words[]` | 标题党词表 |
| `paragraph_stat` | `kind`(no_blank/no_punct), `min_len` | 排版混乱 |
| `fix` 动作 | `delete_line` | 安全项自动修 |

规范出现现有原语表达不了的机械规则时：回落 `mode=llm` + 记 `coverage_gaps`（见义务），由人工决定是否补原语。
