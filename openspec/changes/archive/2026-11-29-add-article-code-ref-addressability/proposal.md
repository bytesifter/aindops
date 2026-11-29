# Proposal

## Why

文章引用示例代码时常见裸「本仓库 + 文件:行号」引用——他仓 `myllm-example/articles/a15-tool-call-payloads.md` 全文 8 处（`tool_call.py:160-162` 等），无仓库地址、代码未嵌入。读者无从定位核对，§3.4「可核实」的出处义务落空；§4.2 与 `and-article-validate` 都没有代码引用判据，`and-article-validate` 无法拦截此类引用（D-40，41/P2，用户 2026-11-26 口径「文章不能写成 a15 这种形式」）。

## What Changes

- **新增 §3.10「代码引用可定位」**：引用示例代码 [必须] 二选一——
  1. **地址式**：仓库地址（github / gitee）+ 文件路径 + 行号或 commit 锚；
  2. **嵌入式**：代码块嵌入文章（含语言标注）。
  [禁止] 裸 `文件:行号`（无仓库地址且未嵌入）。
- **锚形态**：随文引用用行号；跨篇 / 系列引用用 commit 永久锚（与 §3.9 可寻址同口径）；行号漂移以正文 as-of 或 commit 锚兜底。
- **校验接线**：`regex_line_scan` 抓 `path:line` 形态，`mode=llm` 判同一引用块内是否有仓库地址或代码块；coverage_gaps 如实记录。
- **§4.2 检查清单**增「代码引用可定位」一行；页脚版本随改。
- **存量**：本仓 `articles/` 粗扫 0 命中裸代码引用；他仓 8 处复校列为 follow-up，不在本 change 改文。

## Capabilities

无——规范条款修订，不改变产品行为；`.openspec.yaml` 已设 `skip_specs: true`。

## Impact

- **规范**：`norms/team/AGENTS-article.md` 新增 §3.10 / §4.2 / 页脚。
- **校验器**：`skills/and-article-validate/` 规则重抽取（机械形态 + llm 研判）。
- **他仓**：`myllm-example` 8 处存量复校为 follow-up。
