## 1. SKILL.md 语言策略内联

- [x] 1.1 删除 `skills/validate-article/SKILL.md:103` 的「遵循 D8」引用，将语言策略（面向用户内容用简体中文、技术术语与代码标识符保留英文）直接写入「输出语言」章节

## 2. SKILL.md 输入定位去硬编码

- [x] 2.1 改写 `SKILL.md` Step 0：待校验文章路径以用户显式给定为主，`articles/`、`docs/` 仅当目录确实存在时作可选兜底扫描，两者皆无时提示用户提供路径
- [x] 2.2 更新 `SKILL.md` front-matter `description`：将「对 articles/ docs/ 下的 .md 做合规核查」改为「对用户指定的 markdown 文章（或项目内 articles/、docs/ 目录下的文章）做合规核查」

## 3. 同步归档 spec

- [x] 3.1 若 `add-validate-article-skill` 已归档，更新 `openspec/specs/validate-article/spec.md` 的「跨项目可用」需求描述；否则更新 `openspec/changes/add-validate-article-skill/specs/validate-article/spec.md`

## 4. 验证与部署

- [x] 4.1 全量检查 `SKILL.md` 不再出现「D8」「articles/ 下定位」「docs/ 下定位」等耦合表述
- [x] 4.2 运行 `bash /home/xin-cheng/code/myagents.md/skills/validate-article/sync.sh` 重新部署到 `~/.config/opencode/skills/validate-article/`
- [x] 4.3 确认 `~/.config/opencode/skills/validate-article/SKILL.md` 与源一致（无 D8、无 articles/ 硬编码）
