# AGENTS-python.md Python代码专项规范

## 一、Python项目规范概述

本规范适用于所有Python项目开发，**所有Python项目必须严格遵守**，适用于人工开发及AI辅助开发全流程。对于以`-example`结尾的Python示例项目，请参考本规范「七、示例项目简化规范」章节。

## 二、项目结构与命名

### 2.1 项目结构规范

**布局标准：** 所有 Python 正式项目统一使用 **src-layout**（源代码置于 `src/` 目录下），禁止使用 flat-layout（代码置于项目根目录）。src-layout 能有效分离源代码与项目配置文件，避免导入路径冲突，符合 PEP 517/518 现代 Python 项目实践。

- **src/**：源代码目录，包含所有业务逻辑。正式项目必须使用嵌套包目录结构，即 `src/<package_name>/`，其中 `<package_name>` 与 `pyproject.toml` 中的项目名称一致，且包目录内必须包含 `__init__.py` 文件
- **tests/**：测试目录，按功能模块组织测试文件
- **scripts/**：构建、部署、工具脚本目录
- **docs/**：文档目录，包含API文档、设计文档等
- **examples/**：示例代码、命令行工具目录
- 命令行入口脚本可以放在根目录，便于直接执行

**pyproject.toml 包发现配置：** 使用 src-layout 时，必须在 `pyproject.toml` 中正确配置包发现（package discovery），确保构建工具能识别源代码位置。

```toml
# 使用 hatchling（推荐）
[tool.hatch.build.targets.wheel]
packages = ["src/<package_name>"]

# 使用 setuptools
[tool.setuptools.packages.find]
where = ["src"]
```

**目录结构示意：**

```
# src-layout（正式项目标准）
project/
├── src/
│   └── mypkg/               # 嵌套包目录
│       ├── __init__.py
│       ├── core.py
│       └── utils.py
├── tests/
├── pyproject.toml
├── README.md
└── uv.lock

# flat-layout（禁止使用）
project/                     # ❌ 代码直接放在根目录
├── mypkg/
│   ├── __init__.py
│   ├── core.py
│   └── utils.py
├── pyproject.toml
├── README.md
└── uv.lock
```

### 2.2 文件命名规范
- Python文件使用小写字母和下划线：`module_name.py`
- 测试文件以`test_`开头：`test_module_name.py`
- 类名使用大驼峰：`ClassName`
- 函数名使用小写字母和下划线：`function_name`
- 常量使用大写字母和下划线：`CONSTANT_NAME`

## 三、代码风格与质量

### 3.1 语言版本
- 项目**必须**使用 Python 3.10 及以上版本
- pyproject.toml 中 `requires-python` **必须**设为 `>=3.10`

### 3.2 代码规范
- 严格遵循 PEP 8 规范
- 使用 black（行宽=88）和 ruff 进行格式化和代码检查
- 导入顺序：标准库 → 第三方库 → 本地模块，每类之间空行分隔
- 函数和类**必须**包含文档字符串

### 3.3 代码质量
- 保持函数简短，单一职责原则
- 避免过度复杂的嵌套和逻辑
- 使用有意义的变量和函数名
- 删除未使用的导入和代码

### 3.4 单一真相来源（元信息）
- 项目版本号**必须**通过 `importlib.metadata.version("project_name")` 读取，禁止在 `__init__.py`、`cli.py` 或 banner 中定义副本
- 服务名称、协议版本等运行时信息**必须**通过 Config 或专用常量模块获取

### 3.5 敏感字段统一管理
- 敏感字段列表（token, password, secret 等）**必须**在唯一一个模块中定义，其他模块通过 import 引用
- 禁止在不同模块中复制同一份列表

### 3.6 常量与魔法数字
- 模块级别常量使用 `UPPER_SNAKE_CASE` 命名
- 所有非 0/1/-1 的数字字面量**必须**定义为常量
- 业务魔术数字（如 0.3、500、1024、10000）**必须**有注释说明含义

### 3.7 模块去重
- 创建新 `.py` 文件前，**必须** grep 搜索 `src/` 中是否存在相同功能的模块
- 如果存在 90% 以上功能重叠：合并到现有模块
- 如果存在 50%-90% 重叠：考虑重构提取公共部分
- 如果 <50% 重叠：可以新建，但须在 commit message 中说明为何不能复用

### 3.8 类型注解与 mypy 严格模式
- 所有函数参数和返回值**必须**包含完整类型注解
- mypy **必须**使用严格模式（strict），**禁止**产生类型检查错误

### 3.9 测试覆盖率
- 单元测试覆盖率**必须**达到 80% 以上
- 新增功能模块对应测试覆盖率 ≥80%，修改区域同标准

### 3.10 禁止 print() 代替 logging
- 禁止使用 `print()` 输出程序运行状态信息
- 所有运行时输出**必须**使用 `logging` 模块

### 3.11 包结构完整性
- 所有包目录**必须**包含 `__init__.py` 文件
- 新建包目录时自动创建对应的 `__init__.py`

## 四、包管理与依赖（强制使用uv）

### 4.1 统一使用uv
所有Python项目必须使用uv进行包管理，**禁止使用pip**。

### 4.2 命令规范
- ✅ **正确**：`uv sync` 安装依赖
- ✅ **正确**：`uv add` 添加新依赖
- ❌ **禁止**：`pip install`、`python -m pip install`、任何包含pip的命令
- ❌ **禁止**：`uv pip install`（uv的pip模式）

### 4.3 配置文件
- ✅ **正确**：使用 `pyproject.toml` 作为主要依赖配置文件
- ❌ **禁止**：使用 `requirements.txt` 作为主要依赖文件
- ⚠️ **可选**：`requirements.txt` 仅作为兼容性文件，由 `pyproject.toml` 生成

### 4.4 虚拟环境
- ✅ **推荐**：`uv venv` 创建虚拟环境
- ✅ **推荐**：`uv sync` 同步依赖到虚拟环境

### 4.5 依赖锁定
- ✅ **推荐**：`uv lock` 生成锁文件
- ✅ **推荐**：`uv.lock` 作为锁文件（自动生成）

### 4.6 命令对比表
| 操作 | 正确命令（使用uv） | 错误命令（禁止使用） |
|------|-------------------|-------------------|
| 安装依赖 | `uv sync` | `pip install` |
| 添加包 | `uv add requests` | `pip install requests` |
| 创建虚拟环境 | `uv venv .venv` | `python -m venv .venv` |
| 同步依赖 | `uv sync` | `pip install -r requirements.txt` |
| 生成锁文件 | `uv lock` | `pip freeze > requirements.txt` |

## 五、LLM工作流与检查

### 5.1 Python项目识别
LLM进入项目后，必须识别Python项目特征：
- 检查是否存在 `pyproject.toml` 配置文件
- 检查是否存在 `uv.lock` 锁文件
- 检查是否为示例项目（项目名称以`-example`结尾）

```bash
# LLM识别Python项目示例
if [ -f "pyproject.toml" ]; then
  echo "检测到Python项目"
fi
```

### 5.2 规范应用声明
根据识别结果，LLM必须明确声明应用的规范：
- **正式Python项目**："检测到正式Python项目，应用 `AGENTS-python.md` 规范"
- **Python示例项目**："检测到Python示例项目，应用 `AGENTS-python.md` 简化规范"

> **Monorepo 环境**：当在 Monorepo 根目录操作时，优先遵循 `AGENTS-project.md` 的项目形态判定流程，先确认子项目归属再应用对应规范。

### 5.3 Python项目检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别Python项目类型（正式/示例）
- [ ] **规范选择声明**：明确声明应用的Python规范

#### Python特定约束检查
- [ ] **uv使用检查**：确认使用uv，禁止pip
- [ ] **配置文件检查**：确认使用`pyproject.toml`，禁止`requirements.txt`
- [ ] **Python版本检查**：确认使用Python 3.10+语法
- [ ] **布局合规性检查**：
  - 正式项目：确认使用 src-layout，`src/` 下为嵌套包目录 `src/<package_name>/`
  - 示例项目：确认使用扁平模块 `src/core.py`，无需包目录
- [ ] **代码风格检查**：确认遵循PEP 8规范
- [ ] **类型注解检查**：正式项目强制，示例项目推荐
- [ ] **文档字符串检查**：确认函数和类有文档字符串

#### 任务完成时检查
- [ ] **规范符合性**：检查工作是否符合本规范要求
- [ ] **质量验证**：运行Python项目的lint/test等质量检查

### 5.4 Python项目执行示例

#### 场景：正式Python项目开发
```
用户：开发一个新的数据处理工具

LLM执行：
1. 检查项目名称：data-processor（非example项目）
2. 识别技术栈：包含.py文件，检测到Python项目
3. 选择规范：AGENTS-python.md
4. 声明规范："检测到正式Python项目，应用AGENTS-python.md规范"
5. 检查关键约束：
   - 必须使用uv：使用`uv sync`，禁止`pip install`
   - 必须使用`pyproject.toml`，禁止`requirements.txt`
   - 遵循PEP 8规范和类型注解
6. 执行开发，持续验证规范符合性
```

#### 场景：Python示例项目开发
```
用户：创建一个数据处理工具示例项目 data-processor-example

LLM执行：
1. 检查项目名称：data-processor-example（以-example结尾）
2. 识别技术栈：Python项目
3. 选择规范：应用AGENTS-python.md简化规范（七、示例项目简化规范）
4. 声明规范："检测到Python示例项目，应用AGENTS-python.md简化规范"
5. 应用简化原则：
   - 使用扁平模块 src/core.py，无需 __init__.py
   - 只实现核心数据处理功能，省略错误处理和日志
   - 单文件不超过200行
6. 执行开发，持续验证简化原则
```

## 六、开发实践与示例

### 6.1 新项目初始化
```bash
# 创建新Python项目
mkdir my-python-project
cd my-python-project

# 初始化pyproject.toml
uv init

# 添加依赖
uv add requests pandas numpy

# 创建虚拟环境
uv venv .venv

# 激活虚拟环境（根据系统）
# Windows: .venv\Scripts\activate
# Unix: source .venv/bin/activate
```

### 6.2 现有项目迁移
对于使用pip的现有项目，迁移到uv：
```bash
# 删除旧虚拟环境（如果存在）
rm -rf .venv

# 使用uv重新创建环境
uv venv .venv

# 同步依赖
uv sync

# 验证迁移
uv run python -c "import requests; print('迁移成功')"
```

### 6.3 最佳实践
1. **依赖管理**：使用`uv add`添加依赖，保持`pyproject.toml`整洁
2. **版本控制**：将`uv.lock`文件加入版本控制
3. **环境隔离**：为不同项目使用独立的虚拟环境
4. **代码质量**：配置pre-commit hooks自动检查代码规范
5. **文档维护**：保持代码文档和项目文档同步更新

## 七、示例项目简化规范

### 7.1 适用条件

本章节适用于所有以 `-example` 结尾的 Python 示例项目。示例项目的核心目的是**学习参考**与**快速验证概念**。

### 7.2 核心原则

- **不做重度架构设计**：禁止复杂分层、抽象、设计模式堆砌
- **不做完整功能实现**：只实现核心功能点，边缘功能可省略
- **不做生产级优化**：性能、安全、错误处理等可简化
- **保持可读性**：代码必须简洁、清晰，便于理解核心逻辑

### 7.3 项目结构简化

| 维度 | 正式项目 | 示例项目 |
|------|---------|---------|
| src 结构 | 嵌套包目录 `src/<package_name>/`，含 `__init__.py` | **扁平模块** `src/core.py`，无需包目录和 `__init__.py` |
| 包发现配置 | 需在 `pyproject.toml` 中配置 | **无需配置**（示例项目不涉及包发布） |
| 测试 | 完整测试套件 | 1-2个核心功能测试即可 |
| 文档 | 完整文档体系 | 仅需 README.md + 核心功能说明 |
| 脚本 | 完整构建脚本 | 可省略 |
| 示例 | 丰富示例 | 可省略 |

**最小化项目结构：**
```
project-example/
├── src/
│   └── core.py            # 核心功能模块（扁平）
├── README.md              # 项目说明（必须）
└── pyproject.toml         # 依赖配置（必须，使用uv）
```

### 7.4 代码规模控制

- **单个文件**：不超过 200 行代码
- **核心模块**：不超过 3 个主要函数/类
- **示例代码**：不超过 100 行，能完整演示核心功能

### 7.5 代码内容简化

**可省略：**
- 复杂的错误处理（用简单异常代替）
- 性能优化代码
- 日志记录系统
- 配置文件解析
- 数据库连接池等基础设施

**必须保留：**
- 核心算法/逻辑
- 基本输入输出
- 关键参数说明
- 详细中文注释（每段逻辑前加注释说明意图）

### 7.6 其他要求

- 示例项目**必须**使用 uv（同正式项目要求），**禁止**使用 pip
- 类型注解**推荐保留**以辅助理解，但不做强制要求
- README.md 必须包含：项目简介、核心功能、快速开始、使用示例

---

**最后更新**：2026-05-10  
**版本**：3.0（合并示例项目规范）  
**相关文件**：AGENTS.md（主索引）  
**参考规范**：PEP 8、PEP 484（类型注解）、PEP 517（构建系统）