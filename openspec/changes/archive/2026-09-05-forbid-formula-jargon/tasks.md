## 1. 层1规范 AGENTS-article.md

- [x] 1.1 §3.1 标题内容化：补「公式段名禁止出现在读者可见标题（即使内容化），须用读者友好词替代」
- [x] 1.2 §3.2 公式渲染规则：明确「功能 + 内容」前缀只能用读者友好词（总结 / 核心观点），不得用公式段名（收束 / 题眼）
- [x] 1.3 新增正文行话规则：公式段名禁止在正文以 meta 视角使用（回到题眼→回到核心观点；用一个类比收束→用一个类比总结）

## 2. validate-article skill

- [x] 2.1 `references/article-types.md`：标题内容化扩展——检出标题中嵌入的公式行话词（即使已内容化）
- [x] 2.2 `references/article-types.md`：新增正文行话检查，列出公式行话词表（题眼/收束/学什么/前置依赖/延伸思考）→ 读者友好替代
- [x] 2.3 `SKILL.md`：L2 可读性/标题内容化行更新，说明检出嵌入行话 + 正文行话，词表在自身 references

## 3. 部署

- [x] 3.1 重跑 `sync.sh` 部署 validate-article 到 `~/.config/opencode/skills/`

## 4. 同步主 spec 与验证

- [x] 4.1 同步主 spec `writing-norms`（标题内容化/公式渲染 MODIFIED + 正文行话 ADDED）
- [x] 4.2 同步主 spec `validate-article`（L2 MODIFIED，加行话检出）
- [x] 4.3 运行 `openspec validate --specs` 验证主 spec
- [x] 4.4 用 `python-syntax-decode.md` 验证能检出 `收束`/`题眼` 残留（词表覆盖全部行话词，文章 3 处残留行 109/626/698 可被检出）
