## 1. 重写 AGENTS-article.md（层1规范）

- [x] 1.1 §2 写作规划规范：更新公式定义——移除非正文元信息块，开篇（核心观点）编号进序列
- [x] 1.2 §3 文章规范：重写标题内容化（所有 H2 统一连续编号 `## 一、二、…`），新增连贯正文结构（无独立元信息块）
- [x] 1.3 清理公式段名相关（题眼 / 收束 / 学什么 / 前置依赖 / 延伸思考），更新或删除公式渲染规则、正文禁行话

## 2. validate-article skill

- [x] 2.1 `references/article-types.md`：更新文章结构——单一连贯编号正文，检出非正文元信息块；移除公式段名词表
- [x] 2.2 `SKILL.md`：L2 更新——标题统一编号、连贯正文结构、检出元信息块

## 3. 部署

- [x] 3.1 重跑 `sync.sh` 部署 validate-article 到 `~/.config/opencode/skills/`

## 4. 同步主 spec 与验证

- [x] 4.1 同步主 spec `writing-norms`（标题内容化 MODIFIED + 公式渲染/正文禁行话 REMOVED + 连贯正文结构 ADDED）
- [x] 4.2 同步主 spec `validate-article`（L2 MODIFIED——统一编号/连贯正文/检出元信息块，移除公式行话）
- [x] 4.3 运行 `openspec validate --specs` 验证主 spec
- [x] 4.4 用一篇文章验证新结构（单一编号正文、无元信息块）能被检出
