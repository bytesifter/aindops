## Why

`AGENTS-article.md` 当前归属于**程序项目层**，但文章写作按产物（articles/）触发、不受项目类型限制——文档项目（.pd-notebook）写正式文章、程序项目写宣传文章，都应有同一套文章规范。现状是文档项目加载不到它（notebook.md 只加载文档项目层），且 `AGENTS-notebook.md` 自相矛盾地"复用 AGENTS-docs.md 文章结构却又声明不加载它"。需要把文章写作规范升级为**横切层**，使其覆盖所有项目的 articles/ 类文章，并吸收校验 skill 中"规范该管"的内容（类型骨架全版、内容质量要求、发布红线、事实核查纪律、事实纪律/出处闸门）。

## What Changes

- **BREAKING**：`AGENTS-article.md` 从「程序项目层」升级为「横切层」——所有项目加载，适用于所有 articles/ 类文章
- **BREAKING**：`AGENTS.md` 路由表——`AGENTS-article.md` 行从程序项目层移到横切层
- **BREAKING**：`AGENTS-notebook.md`——"articles/ 复用 AGENTS-docs.md 文章结构"改为"文章内容质量遵循横切层 AGENTS-article.md，目录结构按本文件 §二"，解除自相矛盾；notebook 定位收紧为「项目结构规范」
- `AGENTS-article.md` 内容补全（吸收 validate-article skill 中属"要求"的部分）：
  - 3.2 类型骨架：吸收 skill `article-types.md` 5 种全版 + 混合型识别
  - 新增 3.4 事实纪律（出处闸门）：三类陈述（出处/观点/推理）+ 紧口径触发词 + 空靶禁令 + meta-narrative 禁令
  - 新增 3.5 内容质量要求：吸收 skill L2 四维（完备/一致/逻辑/可读）
  - 新增 3.6 发布红线：吸收 skill `red-lines.md`（标题党/题文不符/排版混乱/营销/版权等）
  - 新增 3.7 事实核查纪律：吸收 skill L3（断言可追溯/盲区标未验证/禁臆断）
- 评分权重（CSDN 四维 35/30/20/15）与 S/A/B/C 分级**不进规范**，留在 skill（规范管要求、skill 管评分）

## Capabilities

### New Capabilities
- `article-norm`: 技术文章写作规范（横切层）的内容契约——文章结构公式、类型骨架、事实纪律（出处闸门）、内容质量要求、发布红线、事实核查纪律，适用于所有项目的 articles/ 类文章

### Modified Capabilities
- `writing-norms`: 现有层1文章规范能力——其内容迁移/合并入新的横切层 `article-norm`，写作规划规范部分保留
- `validate-article`: 规范归属调整——层3校验 skill 中"属要求"的内容（类型骨架/L2四维/红线/L3纪律）迁入 `article-norm` 规范，skill 保留评分与执行逻辑

## Impact

- 修改规范文件：`AGENTS-article.md`（升级横切层 + 内容补全）、`AGENTS.md`（路由表）、`AGENTS-notebook.md`（引用修正 + 定位收紧）
- 修改主 spec：`writing-norms`、`validate-article` 的规范归属；新增 `article-norm`
- 校验 skill（validate-article）本次**不重构**（抽取式改造推迟，用户确认），skill 文件内容暂不动，仅规范侧完成归属调整
- `AGENTS-docs.md`：程序项目宣传文章自动被横切层 article 规范覆盖，其 articles 结构部分保留，可选加引用
- 不修改任何代码
