# 单元层测试报告 —— align-machine-component-image-names

> 对象：`configure-k8s.sh` 改名规则 + 新增守卫 `tests/image-name-align.test.sh`。
> 编排机：Windows（Git Bash）；日期：2026-10-16。

## 用例与结果

| 项 | 方法 | 用例数 | 通过 | 失败 |
|----|------|-------|------|------|
| 改名静态合规 | `tests/image-name-align.test.sh`（无吃段 + 域级替换 + local-path 保留 `rancher/`） | 5 | 5 | 0 |
| 改名映射 | 同上（`改写(src) == <R>/<seed 本地名>`，遍历 `baseline.env` 的 `DEPLOY_IMAGES`） | 9 | 9 | 0 |
| 负向 | 同上（注入吃段改名 → 守卫失败） | 1 | 1 | 0 |
| 脚本语法 | `bash -n`（`skills/and-machine/**`） | 28 | 28 | 0 |
| 契约 | `openspec validate align-machine-component-image-names --strict` | 1 | 1（`skip_specs` 接受） | 0 |
| 副本同步 | `and update --yes` 后 `diff -rq skills/and-machine .opencode/skills/and-machine` | 1 | 1（IDENTICAL） | 0 |

**合计：用例 45，通过 45，失败：0。**

## 覆盖率

- 改名规则（calico / ingress-nginx / local-path）三类均有静态 + 映射断言；映射覆盖全部 9 个组件镜像。
- 负向用例证明守卫能捕获"吃段"回归。

## 关键风险

1. **[低] `baseline.env` 承载 seed 名单一权威**：映射以 `DEPLOY_IMAGES` 本地目标为准；若权威变更需同步守卫（守卫会失败提示）。
2. **[低] 目标机差异**：单元在 Git Bash；真机 Ubuntu 26.04。

**最后更新**：2026-10-16 ｜ **版本**：1.0
