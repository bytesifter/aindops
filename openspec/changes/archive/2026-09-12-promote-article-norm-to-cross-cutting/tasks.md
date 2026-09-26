## 1. AGENTS-article.md 升级横切层

- [x] 1.1 定位声明：从"归属于程序项目层"改为"归属于横切层"；开篇明确"适用于所有项目的 articles/ 类文章，不受项目类型限制"
- [x] 1.2 更新三层模型描述：明确 layer1（规范）承载文章规范，校验依据来源为 article-norm 规范；移除"校验 skill 自包含与规范无关"的旧表述（或保留但注明判定标准依据规范）
- [x] 1.3 吸收类型骨架全版：将 skill article-types.md 的 5 种骨架 + 混合型识别并入 §3.2 类型骨架
- [x] 1.4 新增 §3.4 事实纪律（出处闸门）：三类陈述（出处/观点/推理）+ 紧口径触发词（业界/很多/普遍/多数/大量）+ 空靶禁令 + meta-narrative 禁令
- [x] 1.5 新增 §3.5 内容质量要求：吸收 skill L2 四维（完备性/一致性/逻辑连贯/可读性）
- [x] 1.6 新增 §3.6 发布红线：吸收 skill red-lines（标题党/题文不符/排版混乱/内容无意义/营销引流/版权侵权）
- [x] 1.7 新增 §3.7 事实核查纪律：吸收 skill L3（断言可追溯/盲区标未验证/禁臆断）
- [x] 1.8 确认评分权重（35/30/20/15）与 S/A/B/C 分级未写入规范，留在 skill

## 2. 路由表与 notebook 修正

- [x] 2.1 更新 AGENTS.md 路由表：将 AGENTS-article.md 从"程序项目层"移到"横切层"
- [x] 2.2 修正 AGENTS-notebook.md：将"articles/ 复用 ./AGENTS-docs.md 的文章结构"改为"文章内容质量遵循横切层 AGENTS-article.md，目录结构按本文件 §二"
- [x] 2.3 收紧 AGENTS-notebook.md 定位：明确为"项目结构规范"（主题目录/temp/目录布局），不承载文章内容质量
- [x] 2.4 检查 AGENTS-docs.md：程序项目宣传文章被横切层覆盖后，其 articles 结构部分保留（不强制加引用）

## 3. 规范与 skill 归属核对

- [x] 3.1 核对 article-norm spec 与 AGENTS-article.md 内容一致：结构公式/类型骨架/自造隐喻/事实纪律/内容质量/红线/事实核查全部覆盖
- [x] 3.2 核对 writing-norms spec 保留写作规划规范，文章规范部分迁至 article-norm
- [x] 3.3 核对 validate-article spec 声明判定标准依据 article-norm、评分独立于规范（skill 文件本次不改）
- [x] 3.4 全文检查简体中文、无中英夹杂（AGENTS-language.md）

## 4. 收尾

- [x] 4.1 运行 openspec validate 确认通过
- [x] 4.2 完成 openspec tasks 勾选与 status 收尾，确认 apply 完成
