# Proposal

## Why

两笔文档卫生债务（F-148 / F-198）叠加在 `docs/` 与规范投影面上：

- **F-148**：`docs/reference/mode-matrix.md` 与 `docs/reference/skill-map.md` 的页脚「最后更新」停在 2026-11-20 / 11-21，而两文件在 2026-12-09 的 `5d66e268` 有正文改动；`norms/core/AGENTS-skill.md:101` 的「14 / 16 / 17」计数示例已被后续 change 删除（现为「[禁止] 维护第二份清单或计数」），示例过期子项已消解，只剩页脚时点。
- **F-198**：6 处 `docs/**` 页脚「版本」写的是文件修订号 / 非产品版本（1.4.0 / 2.0.0 / 2.0.0 / 2.2.0 / 1.1.0 / 1.0.0），而产品版本为 `1.3.0`（`docs/architecture/compatibility.md` §7）；另有 3 处示例含个人绝对路径 `D:/code/andops`，违反「文档环境无关」判据。

页脚时点 / 版本是复核文档时效的唯一机械锚；写错即让「文档是否随改」审计失真，示例路径让读者无法在他人环境复现。

## What Changes

- 6 处 `docs/**` 页脚「版本」统一为产品版本 `1.3.0`（`AGENTS-docs.md` §1.4：该文档最后一次内容变更所属发布；6 文件最后内容变更均落在 1.3.0 发布窗）。
- 8 处页脚「最后更新」校正为该文件最后一次内容变更日（git 实测：2026-11-30 / 2026-12-09），不再停在过期日期。
- `docs/getting-started/installation.md` 2 处、`docs/getting-started/quick-start.md` 1 处的个人绝对路径 `D:/code/andops` 改为占位符 `<AINDops 仓库路径>`。
- F-148 的「计数示例过期」子项复核为**已由后续 change 消解**（`AGENTS-skill.md` 示例已删、`mode-matrix.md:5` 的 29 为唯一投影），本 change 不重写正文、只修页脚。
- 回归：全 `docs/**` 检索 `D:/code/andops` 0 命中；`check_bom_free` 0 处。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；纯文档卫生修订，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，文档结论与规则不变。）

## Impact

- `docs/reference/contracts/norm-ownership.md`、`docs/reference/contracts/README.md`、`docs/technical/norm-ownership/README.md`、`docs/user-guide/project-owner.md`、`docs/getting-started/installation.md`、`docs/reference/norm-map.md`、`docs/reference/mode-matrix.md`、`docs/reference/skill-map.md`、`docs/getting-started/quick-start.md`。
- 无代码 / skill / norms 改动；无下游迁移。

## 触碰路径

```text
docs/reference/contracts/
docs/technical/norm-ownership/
docs/user-guide/project-owner.md
docs/getting-started/
docs/reference/norm-map.md
docs/reference/mode-matrix.md
docs/reference/skill-map.md
```
