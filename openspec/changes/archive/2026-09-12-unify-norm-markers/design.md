## Context

动机见 `proposal.md` - Why。承接 B1「模态标记统一」：标准已立、执行未做。当前 `openspec/` 有活动 change（`centralize-structures-in-defaults` 与本 change），两者独立、可分别归档。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**
- 全量模态词统一为方括号
- 中英 / 中文数字间空格统一
- 加检查防回退

**Non-Goals:**
- 不改结构归属（属 `centralize-structures-in-defaults`）
- 不改规则语义，只改标记与排版
- 不碰代码块内容

## Decisions

### 决策1：只换「模态词」，不换普通强调

**选择**：仅 `必须`/`禁止`/`推荐`/`参考` 四个模态词由加粗改方括号；其他 `**加粗**` 是强调，保持。

**理由**：模态标记与普通强调语义不同；全量去加粗会误伤强调。

### 决策2：空格 sweep 须 fence-aware

**选择**：中文与英文 / 数字之间补半角空格，但**跳过代码块（``` 包裹）与行内代码（反引号）**。

**理由**：代码 / 标识符内加空格会改变语义。

### 决策3：加机器检查

**选择**：`check-spec-consistency.sh` 增加「规范正文 SHALL NOT 出现加粗模态词」检查（`\*\*(必须|禁止|推荐|参考)\*\*`）。

**理由**：防回退；可机器判定，适合 hook。

## Risks / Trade-offs

- [空格 sweep 误改代码] → fence / 行内代码跳过；改后抽样核对
- [误把强调当模态] → 只匹配四个模态词
- [量大易漏] → tasks 逐文件列点，末项扫描「无加粗模态残留」
- [方括号在句中读感] → 与既有的 article/code/docs 现状一致，可接受

## Migration Plan

- apply：逐文件换模态词 → 空格 sweep → 扩展脚本 → 扫描校验
- 回滚：规范文件与脚本可 git 还原
- 归档：无 spec 变更（`skip_specs`）

## Open Questions

（无）
