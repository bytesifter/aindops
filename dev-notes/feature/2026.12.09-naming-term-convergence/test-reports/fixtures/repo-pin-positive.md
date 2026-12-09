# 全文级声明正例（fixture）

本文件用于验证 `norms/team/AGENTS-article.md` §3.10「全文级声明」形态的判定：声明存在且覆盖全文，正文裸 `路径:行号` 应被放行。

## 一、为什么用这个形态

正文需要保持行文连贯，逐处内联仓库地址会打断叙述，因此把仓库定位收拢到一处声明。

正文引用 `src/tool_call.py:160-162` 定义了 payload 组装入口；同一仓库的 `src/runner.py:88` 负责调度。

```repo-pins
repos:
  - repo: https://github.com/acme/tool
    as-of: v1.2
```

## 二、边界

以上两处引用均落在声明的全文覆盖范围内，按 §3.10 视同地址式合规；若后续引入另一仓库的引用，必须改声明或改用地址式。
