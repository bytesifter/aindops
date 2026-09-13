---
name: validate-article
version: 0.2.0
description: "技术文章发布就绪度校验（规范驱动）：运行时经项目根 AGENTS.md 定位规范体系，从适用规范抽取规则集，由固定解释器执行机械项、AI 判定语义项，输出 CSDN 四维加权评分（准确性 35 / 完整性 30 / 清晰度 20 / 规范性 15）与 S/A/B/C 分级报告。当用户要检查/校验/审查一篇技术文章（markdown）质量、发布前自检、或对用户指定的 markdown 文章做合规核查时使用。反触发：非 markdown 文档、纯代码文件、配置文件不校验。"
metadata:
  requires:
    bins: [python3]
  cliHelp: "python3 engine.py <file.md> --ruleset <ruleset.json>"
---

# validate-article 技术文章发布就绪度校验

本 skill 校验一篇技术文章（markdown）是否符合发布标准。**判定标准不在本文件内**：运行时经项目根 `AGENTS.md` 定位规范体系，从适用规范抽取规则集，再据以校验（**规范驱动**）。评分体系（CSDN 四维权重与分级）属校验器自身，不属规范。

**本 skill 目录**：即本 `SKILL.md` 所在目录。`engine.py` 与 `references/` 均在此目录下。调用 `engine.py` 时须用本目录的绝对路径（运行时工作目录是用户项目，不是 skill 目录）。

## 评分体系（权威源：references/scoring-rubric.md）

```
  准确性 Accuracy      35%   ← L3 事实核查
  完整性 Completeness  30%   ← L2 完备性/广度
  清晰度 Clarity       20%   ← L2 逻辑/可读性
  规范性 Convention    15%   ← L1 格式合规
```

分级映射（总分 100）：S ≥ 90 / A ≥ 80 / B ≥ 70 / C < 70。任一发布红线（见 `references/red-lines.md`）命中即降级为 C（一票否决）。

## 工作流

### Step 0：规范定位（门禁）

1. **读项目根 `AGENTS.md`**（唯一入口），定位其指向的规范体系（用户级 `AGENTS.md` 路径），判定项目类型（配置/文档/程序）
2. 按路由表确定**适用规范集**（横切层 + 命中"校验文章"触发的规范）；不假设任何具体规范文件名
3. **规范缺位**（项目无 `AGENTS.md`、或定位不到适用规范）：声明缺位并提示用户，**不臆断、不退回内置规则**
4. 待校验文章路径：以用户显式给定为主；未指定时，仅当当前项目确实存在 `articles/` 或 `docs/` 目录时作可选兜底扫描；两者皆无则提示用户提供路径

### Step 1：规范抽取 + 缓存（规则集）

先查缓存（`cache.py` 由 `sync.sh` 从共享模块 `skills/_shared/skill_cache.py` 拷入本 skill 目录），再按需抽取：

```bash
# 命中: 打印缓存 ruleset 路径, exit 0；未命中: 打印 MISS, exit 1
python3 <本skill目录>/cache.py get <Step 0 得到的适用规范文件...>
```

- **命中（exit 0）**：直接用打印出的路径作为 Step 2 的 `--ruleset`，跳过下面的抽取
- **未命中（exit 1）**：把规则集抽到临时文件并写入缓存，用其返回路径：

```bash
python3 <本skill目录>/cache.py put <适用规范文件...> <tmp-ruleset.json>
```

规则集 schema（抽取产物），每条规则**必引「规范依据（文件 + 节）」**：

```json
{
  "schema_version": 1,
  "source_hash": "<适用规范内容哈希>",
  "rules": [
    {"id": "no-horizontal-rule", "mode": "machine", "primitive": "regex_line_scan",
     "params": {"pattern": "...", "scope": "body", "exclude_setext": true},
     "severity": "error", "dimension": "规范性", "norm": "<规范文件+节>",
     "fix": "delete_line", "desc": "正文禁用水平分割线"},
    {"id": "fact-discipline", "mode": "llm", "severity": "info",
     "dimension": "完整性", "norm": "<规范文件+节>", "desc": "事实纪律三类陈述"}
  ],
  "coverage_gaps": []
}
```

- `mode=machine`：须映射到下方**原语目录**中的 `primitive` + `params`
- `mode=llm`：语义规则，作为 AI 判定清单项（携带规范依据指针）
- **回落**：无法映射到任何原语的规则，标 `mode=llm` 并追加到 `coverage_gaps`（`{id, reason, norm}`），报告显式列出，**不静默丢弃**
- **缓存说明**：key = sha256(各适用规范文件内容 + `SKILL.md` 哈希 + 同目录 `engine.py` 的 `ISA_VERSION`)，由 `cache.py` 计算，LLM 无需手工算；规范或抽取器/原语版本一变自动重抽。缓存根为 `~/.cache/opencode/skill-cache/validate-article/`（`$XDG_CACHE_HOME` 优先），不写 skill 目录

### Step 2：L1 格式合规（确定性，规范性维度 15%）

运行本目录下的 `engine.py`（**用绝对路径**），传入规则集：

```bash
python3 <本skill目录>/engine.py "<文章路径>" --ruleset "<ruleset.json路径>" --format json
```

- `engine.py` 只执行 `mode=machine` 的机械规则；解析输出 `findings`（含 `dimension/rule/severity/issue/line/norm/fixable`）与 `coverage_gaps`
- 每个 error 扣规范性分较多（建议每项 -5），warning 扣较少（建议 -2），扣完为止
- 用户要求修复且确认：加 `--fix` 重跑（仅规则集中标记为可修的安全项；需猜测项只报告不修）

### Step 3：L2 内部质量（AI 判断，完整性 30% + 清晰度 20%）

依据规则集中 `dimension` 为完整性 / 清晰度的规则（`mode=llm` 项 + Step 1 抽取到的结构/事实纪律要求）逐项评估：

| 子维度 | 映射 | 判定来源 |
|--------|------|---------|
| 完备性 | 完整性 30% | 抽取规则集中的完备性要求 |
| 一致性 | 完整性 | 抽取规则集中的一致性要求 |
| 逻辑连贯 | 清晰度 20% | 抽取规则集中的逻辑要求 |
| 可读性 | 清晰度 | 抽取规则集中的可读性要求 |

输出每项：`子维度 / 判断(达标/部分/缺失) / 依据(引用文章具体位置) / 扣分建议`。给依据而非纯打分，允许人工覆核。

### Step 4：L3 事实核查（AI + webfetch，准确性 35%）

依据规则集中 `dimension` 为准确性的规则，从文章抽取可验证的技术断言，对照权威外部源核对：

1. 对可预测 URL 的断言用 `webfetch` 抓权威源（库/版本 → PyPI / GitHub releases；仓库/链接 → GitHub 仓库页；模块/签名 → 官方文档或源码）
2. 无法通过可预测 URL 核对的断言标「未验证」，**绝不**用 AI 自身知识臆断对错
3. 主观类比（如「类似 Spring Boot」）归 L2 可读性，不核查
4. 每条输出：`断言 / 核对源(URL+抓取时间) / 结论(正确/错误/未验证) / 依据`

注意：opencode 当前只有 `webfetch`（抓指定 URL）无 web search，L3 覆盖率受限于「可预测 URL」的断言；诚实标注盲区优于臆断。

### Step 5：汇总报告

按四维加权计算总分，映射 S/A/B/C，输出结构化报告：

```
┌─ 校验报告 ──────────────────────────────────────────┐
│ 文章: <路径>                                         │
│ 规范: <定位到的规范体系 / 适用规范集>                  │
│ 类型: <识别出的文章类型>                              │
│ 总分: XX/100   分级: S/A/B/C                         │
├─ 四维 ──────────────────────────────────────────────┤
│ 规范性  15%  得分 XX  (L1: N errors, M warnings)     │
│   - [error]   第 42 行 ...                            │
│ 完整性  30%  得分 XX  (完备性/一致性)                 │
│   - 部分: <依据>                                     │
│ 清晰度  20%  得分 XX  (逻辑/可读性)                   │
│ 准确性  35%  得分 XX  (N 已核对, M 未验证, K 错误)    │
│   - [错误] <断言> vs <源>                            │
│   - [未验证] <断言>                                  │
├─ 红线 ───────────────────────────────────────────────┤
│ (命中即降 C) 标题党/题文不符/排版混乱/营销引流...      │
├─ 覆盖缺口 ───────────────────────────────────────────┤
│ (无法编译为原语的规则，已回落 AI 判定)                 │
│   - <id>: <reason> (<规范依据>)                       │
└──────────────────────────────────────────────────────┘
```

## 原语目录（ISA，engine.py 支持）

| 原语 | 参数 | 覆盖（示例） |
|------|------|-------------|
| `regex_line_scan` | `pattern`, `scope`(all/outside_fence/body/front_matter), `exclude_setext?` | 正文禁 `---` |
| `heading_sequence` | `max_delta` | 标题跳级 |
| `code_fence_info` | `required` | 代码块须标语言 |
| `filename_pattern` | `pattern` | 文件名 kebab-case |
| `bytes_fact` | `kind`(encoding/bom/eol), `expected` | UTF-8 / LF |
| `wordlist_match` | `scope`(heading/body), `level?`, `words[]` | 标题党词表 |
| `paragraph_stat` | `kind`(no_blank/no_punct), `min_len` | 排版混乱 |
| `fix` 动作 | `delete_line` | 安全项自动修 |

规范出现现有原语表达不了的机械规则时：回落 `mode=llm` + 记 `coverage_gaps`（见 Step 1），由人工决定是否补原语。

## 修复模式

仅 L1 规则集中标记 `fix` 的安全项可自动修（`engine.py --fix`）。需猜测项只报告。L2/L3 发现**永远只报告**，绝不自动改写文章内容。

## 输出语言

报告语言遵循适用规范中的语言政策条款（运行时抽取）。未抽取到语言政策时默认简体中文，技术术语（markdown/ASCII/GitHub 等）与代码标识符保留英文。
