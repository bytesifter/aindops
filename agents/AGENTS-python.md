# AGENTS-python.md Python代码专项规范

## 一、Python项目规范概述

本规范适用于所有Python项目开发，**所有Python项目必须严格遵守**，适用于人工开发及AI辅助开发全流程。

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

```text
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

**文档字符串（docstring）格式规范：**

注释通用原则详见 `./AGENTS-comments.md`，本节定义 Python 特有的 docstring 格式。

**格式要求：**

- 使用三重双引号 `"""..."""` 格式
- 采用 Google 风格
- 必须包含 `Args:` 段落（有参数时），每个参数一行，格式为 `param_name (type): 描述`
- 必须包含 `Returns:` 段落（有返回值时），格式为 `type: 描述`
- 必须包含 `Raises:` 段落（可能抛出异常时），格式为 `ExceptionType: 触发条件`

**适用范围：**

- 所有模块（文件开头）
- 所有类（`class` 定义下方）
- 所有公共函数和方法（`__init__` 除外，其参数在类 docstring 中说明）

**示例：**

```python
def find_by_id(user_id: str) -> Optional[User]:
    """根据用户ID查询用户信息。

    Args:
        user_id (str): 用户唯一标识，不能为空字符串。

    Returns:
        Optional[User]: 用户信息，不存在时返回 None。

    Raises:
        ValueError: 当 user_id 为空字符串时抛出。
    """
    if not user_id:
        raise ValueError("user_id 不能为空")
    return user_repository.find_by_id(user_id)
```

**反例：**

```python
# ❌ 错误：无意义的 docstring
def get_name(user):
    """获取用户名。"""
    return user.name
```

对于属性访问、简单的 getter/setter 等自解释方法，如果逻辑简单且命名清晰，可不添加 docstring。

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


```bash
# LLM识别Python项目示例
if [ -f "pyproject.toml" ]; then
  echo "检测到Python项目"
fi
```

### 5.2 规范应用声明
根据识别结果，LLM必须明确声明应用的规范：
- **Python项目**："检测到Python项目，应用 `./AGENTS-python.md` 规范"

> **Monorepo 环境**：当在 Monorepo 根目录操作时，优先遵循 `./AGENTS-project.md` 的项目形态判定流程，先确认子项目归属再应用对应规范。

### 5.3 Python项目检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别Python项目类型
- [ ] **规范选择声明**：明确声明应用的Python规范

#### Python特定约束检查
- [ ] **uv使用检查**：确认使用uv，禁止pip
- [ ] **配置文件检查**：确认使用`pyproject.toml`，禁止`requirements.txt`
- [ ] **Python版本检查**：确认使用Python 3.10+语法
- [ ] **布局合规性检查**：确认使用 src-layout，`src/` 下为嵌套包目录 `src/<package_name>/`
- [ ] **代码风格检查**：确认遵循PEP 8规范
- [ ] **类型注解检查**：强制要求
- [ ] **文档字符串检查**：确认函数和类有文档字符串

#### 任务完成时检查
- [ ] **规范符合性**：检查工作是否符合本规范要求
- [ ] **质量验证**：运行Python项目的lint/test等质量检查

**最后更新**：2026-05-10
**版本**：2.0  
**相关文件**：./AGENTS.md（主索引）  
**参考规范**：PEP 8、PEP 484（类型注解）、PEP 517（构建系统）