# 迭代：align-release-version-line（产品版本线归位 1.x）

## 范围

- 页脚清单声明 1 条 change，本迭代目录承载其三件套与证据：
  - `align-release-version-line`：把产品版本线归位 1.x——产品 tag 重打为 `1.0.0` / `1.1.0` / `1.2.0` 并删除旧名，`docs/` 页脚改产品版本，发布语义（代际 / 契约版本分离）与版本字段规则落规范。

## 说明

- 迭代与 worktree / 分支不绑定：change 由页脚清单声明，分支名只作执行场地。
- 证据寻址默认落本目录 `test-reports/`。
- 本轮为**规范 / 文档型**迭代：只改 `norms/` 文本、`docs/` 页面、`openspec/config.yaml` 与 git tag；无运行时代码与入口动词变更。测试表决三层 `not_needed`（见 `test-plan.md`），验证面 = 三条静态守卫 + 声明面 `shell-syntax` 静态检查。
- 历史冻结：归档 change、历史迭代、6 份活契约的「AndOps 2.x」头不回改（另案）；旧 tag 名删除后由 `docs/architecture/compatibility.md` §7 映射表解析。
- 迭代三件套是验收面；change 工件（proposal / design / tasks）是施工面，两者互引不替代。

**批次**：2026.11.20
**change 清单**：align-release-version-line
**内容面**：norm
**分支**：feature/align-release-version-line

**最后更新**：2026-11-20
**版本**：0.1
