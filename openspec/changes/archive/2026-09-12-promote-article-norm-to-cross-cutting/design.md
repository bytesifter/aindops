## Context

本文档为用户级规范仓库（/home/xin-cheng/code/myagents.md）的规范调整 change。动机见 proposal.md（Why）。现状：`AGENTS-article.md` 错放程序项目层，文档项目加载不到；`AGENTS-notebook.md` 自相矛盾（复用 AGENTS-docs.md 却声明不加载）；validate-article skill 中"属要求"的内容（类型骨架/L2四维/红线/L3纪律）在 skill 而不在规范。约束：规范管要求、skill 管评分；skill 抽取式重构推迟。

## Goals / Non-Goals

**Goals:**
- 将 `AGENTS-article.md` 升级为横切层，覆盖所有项目的 articles/ 类文章
- 补全规范要求：事实纪律（出处闸门）、类型骨架全版、内容质量四维、发布红线、事实核查纪律
- 修正 `AGENTS-notebook.md` 的自相矛盾，定位收紧为"项目结构规范"
- 更新 `AGENTS.md` 路由表

**Non-Goals:**
- 本次不改 validate-article skill 文件（抽取式重构推迟，用户确认）
- 本次不改 `AGENTS-docs.md`（程序项目宣传文章自动被横切层覆盖，可选加引用）
- 评分权重/分级不进规范（留在 skill）

## Decisions

### 决策1：AGENTS-article.md 升级为横切层

**选择**：将 `AGENTS-article.md` 从程序项目层移到横切层，所有项目加载。

**理由**：文章写作按产物（articles/）触发、不受项目类型限制。文档项目写正式文章、程序项目写宣传文章，都需同一套文章规范。横切层是所有项目都加载的层，能一次覆盖全部场景。

**替代方案**：并进 AGENTS-notebook.md——否决，notebook 是文档项目专属，程序项目会失去文章规范，复刻当前错位。

### 决策2：新增 article-norm 能力承载文章规范

**选择**：新建 `article-norm` 能力承载文章本身的质量规范（结构公式/类型骨架/事实纪律/内容质量/红线/事实核查），`writing-norms` 保留写作规划规范。

**理由**：明确职责边界——writing-norms 管"规划怎么写"，article-norm 管"文章本身怎么达标"。既有 2026-09-05 归档 change 用 writing-norms 承载文章规范，但那些要求本质属文章内容，迁到 article-norm 更清晰。

### 决策3：事实纪律用紧口径

**选择**：出处闸门采用紧口径——含「业界/很多/普遍/多数/大量」等共识或量化标记、且伪装客观的断言，必须有出处，否则删除或改写为观点/观察/推理。

**理由**：用户确认紧口径。宽松口径挡不住"很多团队已经"这类编造量化断言。

### 决策4：评分体系留在 skill

**选择**：CSDN 四维权重（35/30/20/15）与 S/A/B/C 分级不进规范，留在 validate-article skill。

**理由**：规范管"要求"（必须/禁止），评分是校验器自身的评分透镜。用户明确"规范不涉及权重"。

### 决策5：skill 本次不重构

**选择**：validate-article skill 文件本次不动，仅规范侧完成归属调整（声明判定标准依据 article-norm）。

**理由**：抽取式重构（让 skill 运行时读规范）推迟，用户确认。先让规范到位，skill 后续对齐。

## Risks / Trade-offs

- [**skill 与规范暂时不同步**] 规范已含事实纪律等新要求，但 skill 暂不查 → 本次是"规范先行"，skill 抽取式重构是后续 change，已记录为 Open Question
- [**AGENTS-docs.md 未改**] 程序项目宣传文章结构部分保留原样 → 横切层 article 规范已自动覆盖其内容质量，结构部分仍由 docs.md 管，职责不冲突
- [**归档后 writing-norms 内容可能冗余**] 部分文章规范要求从 writing-norms 迁到 article-norm → 按决策2的职责边界清理，迁移时保留规划部分

## Migration Plan

- 本 change 完成后：`AGENTS-article.md` 升级横切层 + 内容补全；`AGENTS.md` 路由表更新；`AGENTS-notebook.md` 引用修正；主 spec 新增 `article-norm`、调整 `writing-norms`/`validate-article`
- 后续（独立 change）：validate-article skill 抽取式重构，对齐 article-norm
- 回滚：规范文件可 git 还原；主 spec 删除 article-norm 增量

## Open Questions

- validate-article skill 抽取式重构（运行时读规范）的具体方案——推迟，作为后续 change
- `AGENTS-docs.md` 是否补一句"宣传文章内容质量遵循 AGENTS-article.md"——低频场景，默认不做，可后续追加
