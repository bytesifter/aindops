## 1. 扩展 .gitignore 白名单

- [x] 1.1 在 `.gitignore` 加入 `!skills/` 与 `!skills/**`

## 2. 扩展 pre-commit 白名单

- [x] 2.1 在 `.githooks/pre-commit` 的 `ALLOWED_PATTERNS` 中加入 `skills/.*`

## 3. 验证

- [x] 3.1 验证 `skills/validate-article/` 不再被忽略（`git check-ignore` 退出码 1，未被忽略）
- [x] 3.2 验证 pre-commit 白名单对 `skills/validate-article/SKILL.md` 匹配
- [x] 3.3 确认 validate-article 源文件内容未改动
