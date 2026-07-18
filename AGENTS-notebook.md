# AGENTS-notebook.md 文档项目规范

> 本规范归属于**文档项目层**，仅文档项目（.pd-notebook 标志）加载。

## 一、概述

本规范适用于**文档项目**（学习笔记、文章创作、知识库等以文档为产物的项目），定义项目结构、临时文件管理和加载规范。与 `./AGENTS-docs.md`（代码项目的文档编写规范）职责不同。

### 与 AGENTS-docs.md 的职责区分

| 维度 | AGENTS-docs.md | AGENTS-notebook.md |
|------|---------------|----------------------|
| 面向 | 代码项目的文档 | 文档项目本身 |
| 产物 | 代码在 `src/`，文档在 `docs/` | 文档就是产物 |
| 目录 | `docs/` 按文档类型分 | 按主题分 |
| 受众 | 新手/用户/开发者 | 作者本人 |

## 二、目录结构

### 2.1 推荐结构

```text
notebook/
├── <topic>/              # 按主题分类，一层子目录
│   ├── note-1.md         # 笔记平铺，不嵌套
│   └── note-2.md
├── articles/             # 正式文章
│   ├── drafts/           # 草稿
│   └── published/        # 已发布
├── temp/                 # 临时文件（草稿、摘录、待整理）
├── README.md             # 目录索引
└── openspec/             # 变更记录
```

**规则：**
- 根目录**必须**只放子目录和配置文件，**禁止**在根目录散落 `.md` 文件
- 笔记按主题分目录，子目录内**禁止**嵌套更深层级（一层到底）
- `articles/` 复用 `./AGENTS-docs.md` 的文章结构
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

所有草稿、摘录、待整理材料**必须**放入 `temp/` 目录，**禁止**散落在根目录或主题目录中。

```
temp/
├── draft-xxx.md          # 草稿笔记
├── excerpt-xxx.md        # 摘录材料
└── todo-xxx.md           # 待整理清单
```

### 3.2 清理时机

- OpenSpec change 归档前**必须**清理 `temp/` 中与该 change 相关的临时文件
- 定期（建议每周）清理不再需要的临时文件

## 四、加载规范

文档项目应加载以下规范：

| 层级 | 文件 | 是否必须 |
|------|------|---------|
| 横切层 | `./AGENTS.md` | 必须 |
| 横切层 | `./AGENTS-language.md` | 必须 |
| 横切层 | `./AGENTS-project.md` | 必须 |
| 文档项目层 | `./AGENTS-notebook.md`（本文件） | 必须 |
| 工具层 | `./AGENTS-feishu.md` | 按需（遇到飞书链接时） |
| 工具层 | `./AGENTS-openspec.md` | 按需（执行 openspec 操作时） |

**不加载的规范：**
- 所有语言规范（`AGENTS-java.md`、`AGENTS-ts.md`、`AGENTS-python.md`、`AGENTS-go.md` 等）
- `AGENTS-comments.md`（代码注释规范，归程序项目层）
- `AGENTS-docs.md`（面向代码项目的文档规范，与文档项目语义不同）

**最后更新**：2026-07-18
**版本**：2.0
**相关文件**：./AGENTS.md（路由表）、./AGENTS-project.md（项目类型判定）
**参考规范**：./AGENTS-docs.md（职责区分）、./AGENTS-openspec.md（流程规范）
