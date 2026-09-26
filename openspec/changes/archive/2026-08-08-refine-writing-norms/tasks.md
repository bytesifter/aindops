## 1. 重命名文件

- [x] 1.1 重命名 `AGENTS-writing.md` → `AGENTS-article.md`，并更新文件内标题（`AGENTS-writing.md` → `AGENTS-article.md`）
- [x] 1.2 更新 `AGENTS.md` 索引：程序项目层的 `./AGENTS-writing.md` 条目改为 `./AGENTS-article.md`
- [x] 1.3 在 `AGENTS-article.md` 开头加一句与 `AGENTS-docs.md` 的分工说明（docs=文档格式，article=文章内容质量）

## 2. 移除发布节奏

- [x] 2.1 移除 `AGENTS-article.md` 写作规划规范表格中的「发布节奏」行
- [x] 2.2 移除 `AGENTS-article.md` 层2规划描述与 LLM 检查清单中的「/ 节奏」
- [x] 2.3 核对文中不再出现「发布节奏」

## 3. 同步主 spec 与索引

- [x] 3.1 同步主 spec `openspec/specs/writing-norms/spec.md`：写作规划规范结构需求移除「发布节奏」（与 delta spec 一致）
- [x] 3.2 运行 `openspec validate --specs` 验证主 spec 合规

## 4. 验证

- [x] 4.1 确认 `AGENTS-writing.md` 已不存在，`AGENTS-article.md` 存在且无发布节奏
- [x] 4.2 确认 validate-article 未受影响
