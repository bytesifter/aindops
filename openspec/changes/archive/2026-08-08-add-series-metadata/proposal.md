## Why

写作规划缺少系列级元信息（项目地址、CSDN 专栏 / 专题 URL）。文章写作时需引用示例项目仓库（如 gitee bytesifter/myagent）与系列专栏，但这些地址散落各处，各篇易写得不一致或找不到。应在写作规划中记录权威的系列元信息，使后续每篇文章写作都能一致引用。

## What Changes

- `writing-norms` 能力新增「系列元信息」为写作规划的必含部分：**项目地址**（示例项目仓库）与 **CSDN 专栏 / 专题 URL**
- `AGENTS-article.md` 写作规划规范表新增「系列元信息」行
- 系列元信息为系列级记录，文章写作时从规划引用，保持一致

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `writing-norms`: 修改「写作规划规范结构」需求——写作规划 SHALL 包含系列元信息（项目地址 + CSDN 专栏 / 专题 URL），使后续文章写作能一致引用

## Impact

- 修改 `AGENTS-article.md`：写作规划规范表加「系列元信息」行
- 修改主 spec `openspec/specs/writing-norms/spec.md`
- 不影响 validate-article skill、不影响任何代码
- 既有 myagent 写作规划（层2）后续应补充项目地址与 CSDN 专栏 URL
