## Why

文章 `python-syntax-decode.md` 仍有公式行话漏进读者可见内容：`## 八、收束：读框架源码的语法速查表`（收束在标题，虽已内容化但用了行话词）、正文 `回到题眼`、`用一个类比收束`。现行「标题内容化」检查只拦**纯功能标签**（单独的 `## 收束`），拦不住「已内容化但仍含行话词」的标题，也完全不查正文行话。公式段名（题眼 / 收束 / 学什么 / 前置依赖 / 延伸思考）是作者自造的内部行话，读者不懂，需从层1规范禁止 + 层3校验检出。

## What Changes

- **层1规范（writing-norms 能力 + AGENTS-article.md）**：
  - §3.1 标题内容化：公式段名禁止出现在读者可见标题中，即使标题已内容化；须用读者友好词替代
  - §3.2 公式渲染：明确「功能 + 内容」前缀只能用读者友好词（总结 / 核心观点），不得用公式段名（收束 / 题眼）
  - 新增正文行话规则：公式段名也禁止在正文以作者 meta 视角使用
- **层3校验（validate-article 能力 + skill）**：
  - 标题内容化扩展：检出标题中嵌入的公式行话词（即使已内容化）
  - 新增正文行话检查：L2 AI 检出正文中的公式行话 meta 使用
  - 行话词表（题眼 / 收束 / 学什么 / 前置依赖 / 延伸思考）在 skill 自身 references（自包含，可分发）

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `writing-norms`: 修改「标题内容化」与「公式渲染规则」需求——公式段名禁止出现在读者可见标题（即使内容化），且不得在正文以 meta 视角使用；新增正文行话需求
- `validate-article`: 修改「L2 内部质量检查」需求——标题内容化扩展为检出嵌入的公式行话词，并新增正文行话检查

## Impact

- 修改 `AGENTS-article.md`（§3.1 / §3.2 / 新增正文行话）
- 修改 validate-article skill（`SKILL.md` + `references/article-types.md`），重跑 `sync.sh`
- 修改主 spec `writing-norms` 与 `validate-article`
- 不影响 lint.py、不影响任何代码
