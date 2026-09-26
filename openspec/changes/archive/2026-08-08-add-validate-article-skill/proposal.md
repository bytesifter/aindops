## Why

用大模型批量生成技术文章时，产出会偏离平台发布标准。myagent 项目已踩过坑（文章放错目录、用了被禁的 `---` 分割线，见 `fix-article-01-compliance`）。需要一个跨项目共享的校验能力，且校验标准必须接地到真实技术博客平台（CSDN）的官方质量体系，而不是自造公式（自造的「7 段式」经审视站不住：它把结构段和贯穿技法混为一谈）。现在做是因为文章系列已开始用 LLM 产出，质量漂移会复发。

## What Changes

- 新增共享用户级 opencode skill `validate-article`，校验技术文章（markdown）的发布就绪度，跨项目可用
- 校验分三层，映射 CSDN 官方四维评分体系（准确性 35% / 完整性 30% / 清晰度 20% / 规范性 15%）：
  - **L1 格式合规**（规范性 15%）：确定性脚本 `lint.py`，纯 stdlib，检查 `AGENTS-docs.md §1.4` 格式规则 + CSDN 审核红线（标题党 / 排版混乱 / 题文不符）
  - **L2 内部质量**（完整性 30% + 清晰度 20%）：skill 内 AI 判断，含文章类型识别、该类型结构骨架、完备性 / 广度、内部一致性、逻辑连贯、可读性
  - **L3 事实核查**（准确性 35%）：skill 内 AI + `webfetch`，抽取技术断言（库 / 版本 / 函数签名 / 链接）核对权威源（官网 / GitHub / PyPI / release 页）
- 输出：四维加权评分 + S/A/B/C 分级报告；L1 安全项（如删除 `---`）支持 `--fix`，L2/L3 永远只报告
- 源放 `myagents.md` 规范体系 `skills/validate-article/`，symlink 部署到 `~/.config/opencode/skills/validate-article/`

## Capabilities

### New Capabilities

- `validate-article`: 技术文章发布就绪度校验能力。覆盖格式合规（L1，确定性）、内部质量（L2，AI 判断）、事实核查（L3，AI + web）三层，输出 CSDN 四维加权评分与 S/A/B/C 分级报告

### Modified Capabilities

（无 —— 本 change 引入全新能力，不修改任何现有 spec 行为）

## Impact

- 新增 `skills/validate-article/` 目录（`SKILL.md` + `lint.py` + `references/`）
- 新增 symlink：`~/.config/opencode/skills/validate-article/` -> 源目录
- 不影响任何现有 `AGENTS-*.md` 规范文档，不影响任何代码
- 依赖 opencode `webfetch`（L3 事实核查）；`lint.py` 纯 stdlib 无外部包依赖
