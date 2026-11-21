# Proposal

## Why

文章是给人读的对外产物，但 `AGENTS-article.md` 现有条款全部是可机械判定的硬规则（URL 一致 / 标题序列 / 出处闸门 / 发布红线），对「AI 味」——模板化节奏、机械对称、读者招呼套式——零判据。此类缺陷两次校验零命中：不是过关，是规则没长眼睛（D-21，51/P1）。

实测（跨 5 项目 42 篇，密度前三均出自本仓）：破折号当万能连接每千字最高 8.3 处；「不是 X 而是 Y」单篇 12 处且三次重写从 4 涨到 12（AI 改稿反强化模板）；连续 6 段加粗断言起首；读者招呼套式跨项目复现；自我指涉开场。写作者只能凭感觉回改，判定不可复核。

## What Changes

- `norms/AGENTS-article.md` 新增「人读面声音」条款（落 §3.5 文体纪律域）：三类负向特征的**正反判据**——① 模板化节奏（破折号万能连接、每节加粗断言起首）、② 机械对称（「不是 X 而是 Y」默认对照）、③ 读者招呼套式（假熟招呼、自我指涉开场）——每类带指纹家族、密度参考线与人写对照示例。
- **修辞豁免边界**写进条款：少量修辞用法不判（对齐 `AGENTS-writing.md` §10.4「不猎杀修辞」）——判据抓的是密度与节奏，不是单处句式。
- §4.2 检查清单增一项。
- 校验侧接线：规则集按新条款重抽取，判据落 `mode=llm` + `coverage_gaps`（SKILL.md 既有回落惯例，本 change 不新增 ISA 原语）；报告形态 = 密度指纹计数作提示位、语义判定作结论、改不改由人。
- 存量 42 篇**不在本 change 改**：收口后跑一轮全量校验落基线报告，改稿按基线排队（follow-up）。

## Capabilities

### New Capabilities

（无——本项目不设 specs，`AGENTS.md` §六.9；本 change 为规范条款修订，无 spec 级行为。）

### Modified Capabilities

（无——同上，`.openspec.yaml` 设 `skip_specs: true`。）

## Impact

- **规范**：`norms/AGENTS-article.md`（新增声音条款小节 + §4.2 一行；不动既有条款）。
- **校验器**：`and-article-validate` 规则集自动重抽取（缓存 key 含规范哈希，条款合入即失效）。
- **存量文章**：本 change 零改动；基线报告为 follow-up 交付。
- **同批联动**：`add-cross-article-ref-clause`（F-90）同改本文件——落点错开（本 change 落 §3.5 文体纪律域，F-90 落系列引用域），两 change 合入后规则集重抽取一次。
- **台账**：D-21 归零；`and-article-validate` 引擎本体缺陷（F-55/F-56）由同批 `fix-engine-silent-pass` 先行修复。
