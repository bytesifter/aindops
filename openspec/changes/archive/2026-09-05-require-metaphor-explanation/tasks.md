## 1. 层1规范 AGENTS-article.md

- [x] 1.1 新增 §3.5 自造隐喻须解释：允许自造隐喻，但首次出现须解释（定义 / 破折号 / 上下文 / 类比）；标准术语不需解释；未解释不合规

## 2. validate-article skill

- [x] 2.1 `references/article-types.md`：新增「自造隐喻首次解释」检查说明 + 解码例子（识别自造隐喻，检查首次是否解释）
- [x] 2.2 `SKILL.md`：L2 可读性行更新，说明自造隐喻首次解释检查

## 3. 部署

- [x] 3.1 重跑 `sync.sh` 部署 validate-article 到 `~/.config/opencode/skills/`

## 4. 同步主 spec 与验证

- [x] 4.1 同步主 spec `writing-norms`（ADDED 自造隐喻须解释需求）
- [x] 4.2 同步主 spec `validate-article`（L2 MODIFIED，加自造隐喻首次解释检查）
- [x] 4.3 运行 `openspec validate --specs` 验证主 spec
- [x] 4.4 用 `python-syntax-decode.md` 验证能检出「解码」首次未解释（标题/引言）
