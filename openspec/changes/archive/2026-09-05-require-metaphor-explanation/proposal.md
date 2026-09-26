## Why

文章 `python-syntax-decode.md` 使用作者自造的框架隐喻「解码」（语法解码 / 解码能力 / 解码过程，全文 13 处），在标题与引言**首次出现时未解释**，读者难以理解。公式行话词表（题眼 / 收束）只覆盖有限的公式结构词，查不出「解码」这类**任意自造隐喻**。需要一个**通用规则**：允许自造隐喻，但首次出现必须解释，否则标出。

## What Changes

- **层1规范（writing-norms 能力 + AGENTS-article.md）**：新增「自造隐喻须解释」——允许自造隐喻/修辞，但首次出现必须解释（定义 / 破折号 / 上下文自解释 / 类比）；标准技术术语不需解释；未解释即不合规
- **层3校验（validate-article 能力 + skill）**：L2 新增「自造隐喻首次解释」检查（通用 AI 判断，不需词表）——识别非标准/自造/隐喻性关键表述，检查首次出现是否已解释，未解释则标出并给建议
- 与既有「公式行话禁止」的关系：B 通用（所有自造隐喻首次须解释）覆盖任意自造词；A 更严子集（公式行话额外禁止出现在标题/正文）已存在

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `writing-norms`: 新增「自造隐喻须解释」需求——自造隐喻首次出现须解释，未解释不合规
- `validate-article`: 修改「L2 内部质量检查」需求——新增自造隐喻首次解释检查（通用 AI 判断）

## Impact

- 修改 `AGENTS-article.md`（新增 §3.5 自造隐喻须解释）
- 修改 validate-article skill（`SKILL.md` + `references/article-types.md`），重跑 `sync.sh`
- 修改主 spec `writing-norms` 与 `validate-article`
- 不影响 lint.py、不影响任何代码
