# AGENTS-notebook.md 文档项目结构规范

> 归属：**团队层**（团队约定，团队可整份改，项目可声明特例）；加载条件：文档项目（`.pd-notebook` 标志，见 `../AGENTS.md` §二）。本规范只定义主题目录 / `temp/` / 目录布局等结构规则，不承载文章内容质量（后者见 `./AGENTS-article.md`）。
> 类型：**规范正文**

## 一、概述

本规范适用于**文档项目**（学习笔记、文章创作、知识库等以文档为产物的项目），定义项目结构、临时文件管理和加载规范。与 `./norms/core/AGENTS-docs.md`（代码项目的文档编写规范）职责不同。

### 与 AGENTS-docs.md 的职责区分

| 维度 | AGENTS-docs.md | AGENTS-notebook.md |
|------|---------------|----------------------|
| 面向 | 代码项目的文档 | 文档项目本身 |
| 产物 | 代码在 `src/`，文档在 `docs/` | 文档就是产物 |
| 目录 | `docs/` 按文档类型分 | 按主题分 |
| 受众 | 新手/用户/开发者 | 作者本人 |

## 二、目录结构

### 2.1 推荐结构

结构见 `./norms/agents-defaults.yaml` 的 `layout.notebook`。

**规则：**
- 根目录[必须]只放子目录和配置文件，[禁止]在根目录散落 `.md` 文件（`README.md` 目录索引除外）
- 笔记按主题分目录，子目录内[禁止]嵌套更深层级（一层到底）
- `articles/` 目录结构按本文件 §二 布局；文章内容质量遵循团队层 `./AGENTS-article.md`
- `temp/` 统一管理临时文件

### 2.2 子目录命名

| 目录类型 | 命名规则 | 示例 |
|---------|---------|------|
| 主题目录 | **kebab-case** | `python/`、`system-design/` |
| 笔记文件 | **kebab-case** | `async-io.md`、`cache-strategy.md` |
| 文章目录 | 固定为 `articles/` | `articles/` |
| 临时目录 | 固定为 `temp/` | `temp/` |

## 三、临时文件管理

### 3.1 存放规则

临时文件的通用存放规则与根目录禁令见 `./norms/core/AGENTS-project.md` §5.2；文档项目的草稿、摘录、待整理材料均放入 `temp/` 目录。

```
temp/
├── draft-xxx.md          # 草稿笔记
├── excerpt-xxx.md        # 摘录材料
└── todo-xxx.md           # 待整理清单
```

### 3.2 清理时机

- OpenSpec change 归档前[必须]清理 `temp/` 中与该 change 相关的临时文件
- 定期（建议每周）清理不再需要的临时文件

## 四、加载规范

文档项目按 `../AGENTS.md` §二 加载：核心层横切文件 + 文档项目条件文件 + 触发加载项（存在 `articles/` 类文章时加载 `./AGENTS-article.md`）。

**不加载的规范：**
- 程序项目条件文件（层成员见 `../AGENTS.md` §二）

**最后更新**：2026-09-12
**版本**：3.1
**相关文件**：../AGENTS.md（路由表）、./norms/core/AGENTS-project.md（项目类型判定）
**参考规范**：./norms/team/AGENTS-article.md（文章内容质量）、./norms/core/AGENTS-docs.md（职责区分）、./norms/flow/AGENTS-workbench.md（流程规范）
