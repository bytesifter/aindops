# 上下文成本解剖：V0 基线（20261130）

- **定位**：把一次长会话的上下文账单拆到可归因的粒度，给出 V0 基线、指标口径与有效优化边界。本报告是分析产物，不改产品行为。
- **主口径**：DSH 会话日志分析时点快照——原会话 `b04e8bb3` 的 20 轮 / 297 次调用（125.2M 上下文读取 / 全价 miss 3.2M / 新注入 1.26MB）。
- **结论**：125.2M 是读取量，97.5% 为缓存读；全价账单主体是 3.2M miss + 0.42M output；88% miss 来自不可控缓存中断；可控切片 <1%。价值在可见性与防膨胀，不是省当前账单。

## 1. 口径与数据源

### 1.1 数据源与字段

- 样本：`~/.dsh/sessions/--D-code-andops--/session-b04e8bb3-43cb-43f6-b38d-354b0eb84901/session.v4.jsonl.zstd`。分析时点快照为 **20 轮 / 297 次调用**；本轮 2026-11-30 复核时原会话已继续追加，全流为 **28 轮 / 477 次调用**（见 §1.3）。
- 日志字段：
  - `assistant/message.data.usage`：`inputTokens`（全价 miss）、`outputTokens`、`cacheReadTokens`；`totalTokens` = 三者之和，**含 cacheRead**。
  - `turn/start`：轮次边界，用于「调用数 / 轮」。
  - `user/message.data.source.kind`：注入来源分桶——`skill-invocation` / `skill-catalog` / `agent-instructions` / `time-context` / `runtime-context` / `user` 等。
  - `tool/call` + `tool/result`：按 `callId` join，取工具名、命令与结果文本。
  - `request/context`：`provider` / `model` 序列，用于判定模型切换与渠道路由。
- 字节口径：注入字节按 `user/message.data` 的 JSON 序列化长度；工具输出按 `tool/result.data.message.content[].text` 的文本长度。两者是「进入上下文的字节」，不是计费 token。
- 解码条件：zstd 多帧需要 `zstandard`（本机 0.25.0）；Python 3.12 无 stdlib `compression.zstd`。分析时点 79 条 andops 会话可解码；本轮复核宿主下 88 条 andops 会话目录（28 条 top-level + 60 条子会话）全量可解码。

### 1.2 去重与分叉剔除

- 2026-11-30 15:23–15:25 连续创建了 5 个「成本」会话（`8a43722c` 与 4 个副本，标题 `(2)`–`(5)`），按**一次误操作**处理：只保留分析主会话，4 个副本剔除。
- 分叉会复制历史并在每条副本上重复注入：剔除后 `skill-invocation` 从 92 次去重到 24 次；此前「分叉放大 3.9 倍」的结论作废，不得据此定优化优先级。
- 工具调用按 `callId` join；同一 `callId` 的 call 与 result 只计一次，避免 call/result 双计。
- accept 预检（2026-11-30，`ledger.py accept`）：D-44 / F-185 / D-45 三条均「受理」；Q2 人判：无理念冲突（用户 2026-11-30 指令照抄 packet）。

### 1.3 快照与全流的关系（必须明示）

- 本报告 §2–§6 用**分析时点快照**（20 轮 / 297 调用），与登记 packet 一致；快照是时点留档，不能拿今天的全流日志反推。
- 2026-11-30 复算全流（`read_across_frames=True`）：28 轮 / 477 次调用 / 上下文 202,863,956 / 全价 miss 4,409,044 / output 548,650。绝对数更大，但**比例结论同向**：缓存读仍占绝大多数，88% 量级的 miss 来自中断，引擎输出仍约 15%，可控切片仍 <1%。
- 因此：需要「当前账单」时用全流命令（§9）；需要「本 packet 的 V0 基线」时用快照。

## 2. 账单结构：125.2M 读取 / 3.2M miss / 1.26MB 新注入

| 项 | 数值 | 说明 |
|---|---:|---|
| 上下文读取（input + cacheRead） | 125,166,330 | 100% |
| 缓存读 `cacheReadTokens` | 121,967,616 | 97.5% |
| 全价 miss `inputTokens` | 3,198,714 | 2.6%，平均 10,770/次 |
| 输出 `outputTokens` | 416,117 | 平均 1,401/次 |
| 全价当量（miss + output） | 3,614,831 | 摊 20 轮 ≈ 180,742/轮 |

- **88% miss 来自缓存中断**：新注入 1.26MB ≈ 388K tokens（按 3.25 B/token），miss 3.2M；差额约 2.81M（≈88%）是历史被重复全价读取，而不是新内容本身。
- 中断尖峰按轮：第 7/8 轮 344K/379K、第 12/14 轮 309K/329K、第 16 轮 581K、第 17 轮 684K、第 20 轮 707K；共 4 组。
- 模型切换只有 2 次（`glm-5.3` → `deepseek-v4.1`），但没有模型切换的轮次同样出现全价尖峰 → 主因是**渠道路由 / cache affinity 不稳定**，用户口径「渠道不停切换」成立。此项不可控，只能通过缩小历史间接减损。
- 口径提醒：125.2M 不是账单金额；`totalTokens` 含 cacheRead，不能直接乘单价当费用。全价主体是 miss + output。

## 3. 注入构成：工具 701KB(56%) / skill 449KB(36%) / 目录 62KB(5%) / 规范 44KB(3%)

| 来源 | 字节 | 占比 | 备注 |
|---|---:|---:|---|
| 工具输出 | 701KB | 56% | `tool/result` content 文本 |
| skill 正文注入 | 449KB | 36% | 19 次 `openspec-explore` × 23.6KB ≈ 448,990B（占 skill 注入 97.8%） |
| 技能目录 | 62KB | 5% | 2 次宿主全量注入 × 30,888B = 61,777B |
| AGENTS 规范 | 44KB | 3% | 4 次 × 11,028B = 44,112B |
| 用户输入 | 5KB | 0.4% | 5,427B |
| time/runtime 等 | ≈19KB | ≈1.5% | 14,606B + 4,418B |

- 五类主来源合计约 **1.26MB**；time/runtime 约 19KB 单列，合计约 1.28MB。
- 本会话自有 `and-*` skill 实际只注入约 5KB（`and-workitem-dispatch`）；**自有 skill 瘦身对本次账单几乎无影响**，价值在防未来膨胀（§8）。
- `openspec-explore` 的 449KB 属于外部产品正文，不是 AndOps 自有加载面；把它算进「skill 成本」会误导优化对象。

## 4. 工具输出归类：引擎 133.6KB(15%) / 评测行为 748KB(85%)

- 工具输出总量按 content 文本口径为 **701KB**：`pwsh` 412.8KB（59%）、`grep` 171.6KB（24%）、`read` 118.8KB（17%）、`edit/write` 12.5KB（约 2%）。
- 按含全部 `tool/result` 字段的另一解析口径（约 881KB）：AndOps 自有引擎（`worktree_inventory.py` / `ledger.py query` / `volume_report.py` / checker / `dsh_source` 等）**57 次调用 133.6KB（15%）**；评测行为（统计脚本、探索、调参、读大文件）**748KB（85%）**。两种口径的百分比一致，绝对数差异来自是否只取 content 文本。
- 单条最大：`grep` 48.8KB（250 matches）、`pwsh` 43KB、`pwsh` 31.2KB、`grep` 19.3KB、`read` 17.6KB。
- 结论：**产品可修的只有引擎 15%**，其余 85% 是评测行为，不应登记为产品缺陷；引擎默认全量 JSON 是接口缺陷（F-185）。content 文本口径下引擎占比约 19%，不影响「少数」判断。

## 5. 调用与增长：297 次 / 峰值 103、58；两轮占 66% 上下文读

- 297 次调用 / 20 轮 = **14.8 次/轮**；峰值第 16 轮 103 次、第 17 轮 58 次、第 1 轮 38 次。
- 平均每次调用读取上下文 **421,435 tokens**（miss 10,770 + cacheRead 410,665）。
- 第 16 + 17 轮合计约 **83M 上下文读**，占 125.2M 的 **66%**。
- 读放大：新注入 1.26MB ≈ 388K tokens，上下文读 125.2M → 约 **323 倍**；新内容只占 0.3%，99.7% 是历史重读。
- 快照关键轮次：第 16 轮 103 次调用、第 17 轮 58 次；两轮合计约 83M 上下文读。第 7/8、12/14、16/17、20 轮出现 miss 尖峰（344K–707K/轮），明细见 §2。全流复算对应轮次另有追加，绝对数更大。

## 6. 有效 vs 无效优化

**判定标准**：① 动的是全价账单（miss + output），不是缓存读；② 我们有控制权。两条同时满足才算有效。

| 优化 | 判定 | 依据与量化 |
|---|---|---|
| 宿主输出上限：`pwsh` 64KB→8KB、`read` 51.2KB→8KB、`grep` 250→50 条 | **有效，第一刀** | 切工具输出 701KB；估算 701→约 300KB，少注入约 400KB（≈123K tokens），并让每次缓存中断重读的历史更小 |
| 引擎默认摘要 + `--full` / `--out` | **有效，第二刀** | 引擎 133.6KB；模型多数只要 count/top-N；减半约省 20K tokens/会话，比例小但属产品接口正修 |
| 调用数软约束（每轮少调、批量读） | **有效但软** | 297→约 200 次可省约 30M 缓存读；主要影响延迟与上下文上限，不是全价账单；先记账、不做门禁 |
| 会话边界（AGENTS/目录变更后开新会话） | **有效但软、受限** | 渠道持续切换时条件不成立；只能间接缩历史 |
| 目录隐藏 / 只注入流程 | **无效（出局）** | 目录在缓存前缀，隐藏省的是便宜的 cacheRead，不是 miss；已证伪「最常用的是能力型 skill」 |
| `openspec` 正文瘦身 | **出局（外部）** | 449KB = 新注入 36%，但属外部产品；用户口径「openspec 不是一个啥好东西」，不在本批 |
| 避免缓存中断 | **不可控** | 88% miss、4 组尖峰，无 owner；只能缩历史间接减损 |
| 分叉纪律 | **出局（一次性）** | 5 个分叉是误操作，剔除后不构成系统性优化 |
| `summary.json` 瘦身 | **零影响** | 不进上下文 |

**可控切片**：工具 cap 约省 400KB ≈ 123K tokens + 引擎摘要约省 67KB ≈ 20K tokens，合计 ≈ 143K tokens；相对 125.2M 上下文读约 **0.11%**，相对 3.2M 全价 miss 约 **4.5%**。按上下文读口径 <1%。真正的大头（openspec 36%、缓存中断 88% miss）都不在可控面。

## 7. 指标口径（V0）

| 指标 | 计算口径 |
|---|---|
| 调用数 / 轮 | `assistant/message` 条数 ÷ `turn/start` 条数 |
| 上下文 / 次 | (`inputTokens` + `cacheReadTokens`) ÷ 调用数 |
| miss 占比 | `inputTokens` ÷ (`inputTokens` + `cacheReadTokens`) |
| 新注入字节 | `user/message.source.kind` 分桶的 JSON 字节 + `tool/result` content 文本字节 |
| 全价当量 | `inputTokens` + `outputTokens`（cacheRead 不计入） |
| 读放大 | 上下文读总量 ÷ 新注入 token（3.25 B/token 估算） |
| 中断成本 | miss 尖峰轮次的增量；快照约 2.8M / 3.2M |

- 单价表缺失时，只能做前后对比与来源占比，不能输出货币金额。
- `totalTokens` 是 input + output + cacheRead 的合计，**不能直接当计费 token**。
- 新注入字节只回答「一次性放进去了多少」，不回答「之后被重读了多少」；后者由调用数 × 上下文/次决定。

## 8. 结论

1. **125.2M 是读取量，不是账单**：97.5% 是缓存读；全价账单主体是 3.2M miss + 0.42M output = 3.62M，摊 20 轮约 18 万/轮。
2. **88% miss 来自不可控缓存中断**：模型只切 2 次，尖峰仍出现 4 组，主因是渠道路由 / cache affinity；没有 owner，不能作为产品需求。
3. **可控切片 <1%**：工具 cap + 引擎摘要合计约 143K tokens，占 125.2M 上下文读约 0.11%，占 3.2M 全价 miss 约 4.5%；自有 skill 本次仅注入 5KB。原 D-25「省 token」的 Why 按实测拿不出数。
4. **价值在可见性与防膨胀**：把调用数 / 上下文/次 / miss 占比 / 新注入字节固化成可复算账本，防止未来 skill 与工具输出膨胀；这不是省当前账单的承诺。
5. **处置落点**：
   - D-25 关闭并拆分：计量 → `D-44`（`derive-context-cost-ledger`），自有加载面预算 → `D-45`（`budget-own-skill-surface`）。
   - 引擎默认全量输出 → `F-185`（`summarize-engine-output`）。
   - F-118 更新证据：原始计量存在（DSH `usage`），派生计量与归因为零；旧 45.6KB 数字已过期，实测 59.2KB。
6. **不登记**：5 个分叉误操作、缓存中断 / 渠道路由、85% 评测行为、目录隐藏 / 只注入流程、`summary.json`、调用数软纪律（等 D-44 有基线后再定）。

## 9. 复算命令

环境：Python 3.12 + `zstandard` 0.25.0（DSH 运行时自带）。路径按本机 `C:\Users\nixgn\.dsh` 示例。

```python
import collections, json, zstandard
p = r"C:\Users\nixgn\.dsh\sessions\--D-code-andops--\session-b04e8bb3-43cb-43f6-b38d-354b0eb84901\session.v4.jsonl.zstd"
rows = [json.loads(l) for l in zstandard.ZstdDecompressor()
        .stream_reader(open(p, "rb"), read_across_frames=True)
        .read().decode("utf-8").split("\n") if l.strip()]

calls = miss = cached = out = turns = 0
for o in rows:
    if o.get("type") == "assistant/message":
        u = o["data"].get("usage") or {}
        calls += 1
        miss += u.get("inputTokens") or 0
        cached += u.get("cacheReadTokens") or 0
        out += u.get("outputTokens") or 0
    elif o.get("type") == "turn/start":
        turns += 1
print(turns, calls, miss, cached, out, miss + cached)
```

> 上段复算的是**当前全流**（28 轮 / 477 调用 / 202.9M / 4.41M / 0.55M）。分析时点快照（20 轮 / 297 调用 / 125.2M / 3.2M / 0.42M）是时点留档，当前日志已追加，不能再用同一命令复现；本报告 §2–§6 的快照数字与 packet 一致。

注入构成与工具输出：

```python
import collections, json, zstandard
rows = [json.loads(l) for l in zstandard.ZstdDecompressor()
        .stream_reader(open(p, "rb"), read_across_frames=True)
        .read().decode("utf-8").split("\n") if l.strip()]

kinds = collections.Counter()
for o in rows:
    if o.get("type") == "user/message":
        src = (o["data"].get("source") or {})
        k = src.get("kind") or "user"
        kinds[k] += len(json.dumps(o["data"], ensure_ascii=False))
print(kinds)

name = {}
for o in rows:
    if o.get("type") == "tool/call":
        d = o["data"]; name[d.get("callId") or d.get("id")] = d.get("name")
per = collections.Counter(); n = collections.Counter()
for o in rows:
    if o.get("type") != "tool/result":
        continue
    d = o["data"]; msg = d.get("message") or {}
    cid = d.get("toolCallId") or msg.get("toolCallId")
    c = msg.get("content"); s = ""
    if isinstance(c, list):
        s = "".join(x.get("text", "") for x in c if isinstance(x, dict))
    elif isinstance(c, str):
        s = c
    per[name.get(cid, "?")] += len(s)
    n[name.get(cid, "?")] += 1
print(per, n)
```

**最后更新**：2026-11-30
**版本**：1.0
