# AGENTS-python.md Python 代码专项规范

## 一、Python 项目规范概述

本规范适用于所有 Python 项目开发，所有 Python 项目必须严格遵守，适用于人工开发及 AI 辅助开发全流程。

## 二、项目结构与命名

### 2.1 项目结构规范

**布局默认：** 默认使用 **src-layout**（源代码置于 `src/` 目录下），默认结构见 `./norms/agents-defaults.yaml` 的 `layout.python`（`structure`）。src-layout 能有效分离源代码与项目配置文件，避免导入路径冲突，符合 PEP 517/518 现代 Python 项目实践。

- **src/**：源代码目录，包含所有业务逻辑。正式项目必须使用嵌套包目录结构，即 `src/<package_name>/`，其中 `<package_name>` 与 `pyproject.toml` 中的项目名称一致，且包目录内必须包含 `__init__.py` 文件
- **tests/**：测试目录，按功能模块组织测试文件
- **scripts/**：构建、部署、工具脚本目录
- **docs/**：文档目录，包含 API 文档、设计文档等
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

### 2.2 文件命名规范
- Python 文件使用小写字母和下划线：`module_name.py`
- 测试文件以`test_`开头：`test_module_name.py`
- 类名使用大驼峰：`ClassName`
- 函数名使用小写字母和下划线：`function_name`
- 常量使用大写字母和下划线：`CONSTANT_NAME`

## 三、代码风格与质量

### 3.1 语言版本
- 语言版本默认见 `./norms/agents-defaults.yaml`，以项目 `pyproject.toml` 的 `requires-python` 声明为准

### 3.2 代码规范
- 严格遵循 PEP 8 规范
- 使用 black（行宽=88）和 ruff 进行格式化和代码检查
- 导入顺序：标准库 → 第三方库 → 本地模块，每类之间空行分隔
- 公共 API [必须] 包含文档字符串（范围与例外见下方 docstring 小节）

**文档字符串（docstring）格式规范：**

注释通用原则详见 `./norms/AGENTS-comments.md`，本节定义 Python 特有的 docstring 格式。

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
- 通用代码规范（命名、复杂度、死代码等）见 `./norms/AGENTS-code.md`

### 3.4 单一真相来源（元信息）
- 项目版本号[必须]通过 `importlib.metadata.version("project_name")` 读取，禁止在 `__init__.py`、`cli.py` 或 banner 中定义副本
- 服务名称、协议版本等运行时信息[必须]通过 Config 或专用常量模块获取

### 3.5 敏感字段统一管理
- 敏感字段列表（token, password, secret 等）[必须]在唯一一个模块中定义，其他模块通过 import 引用
- 禁止在不同模块中复制同一份列表

### 3.6 常量与魔法数字
- 命名风格使用 `UPPER_SNAKE_CASE`；通用规则见 `./norms/AGENTS-code.md`

### 3.7 模块去重
- 创建新模块前搜索 `src/` 是否存在相同功能；通用规则见 `./norms/AGENTS-code.md`

### 3.8 类型注解与 mypy 严格模式
- 所有函数参数和返回值[必须]包含完整类型注解
- mypy [必须]使用严格模式（strict），[禁止]产生类型检查错误

### 3.9 测试覆盖率
- 通用测试要求见 `./norms/AGENTS-code.md`

### 3.10 禁止 print() 代替 logging
- 禁止使用 `print()` 输出程序运行状态信息
- 所有运行时输出[必须]使用 `logging` 模块

### 3.11 包结构完整性
- 所有包目录[必须]包含 `__init__.py` 文件
- 新建包目录时自动创建对应的 `__init__.py`

## 四、包管理与依赖（强制使用 uv）

### 4.1 统一使用 uv
所有 Python 项目必须使用 uv 进行包管理，[禁止] 使用 pip。

### 4.2 命令规范
- ✅ **正确**：`uv sync` 安装依赖
- ✅ **正确**：`uv add` 添加新依赖
- ❌ [禁止]：`pip install`、`python -m pip install`、任何包含 pip 的命令
- ❌ [禁止]：`uv pip install`（uv 的 pip 模式）

### 4.3 配置文件
- ✅ **正确**：使用 `pyproject.toml` 作为主要依赖配置文件
- ❌ [禁止]：使用 `requirements.txt` 作为主要依赖文件
- ⚠️ **可选**：`requirements.txt` 仅作为兼容性文件，由 `pyproject.toml` 生成

### 4.4 虚拟环境
- ✅ [推荐]：`uv venv` 创建虚拟环境
- ✅ [推荐]：`uv sync` 同步依赖到虚拟环境

### 4.5 依赖锁定
- ✅ [推荐]：`uv lock` 生成锁文件
- ✅ [推荐]：`uv.lock` 作为锁文件（自动生成）

### 4.6 命令对比表
| 操作 | 正确命令（使用 uv） | 错误命令（禁止使用） |
|------|-------------------|-------------------|
| 安装依赖 | `uv sync` | `pip install` |
| 添加包 | `uv add requests` | `pip install requests` |
| 创建虚拟环境 | `uv venv .venv` | `python -m venv .venv` |
| 同步依赖 | `uv sync` | `pip install -r requirements.txt` |
| 生成锁文件 | `uv lock` | `pip freeze > requirements.txt` |

## 五、质量门禁

以下检查项为 Python 项目特化，通用门禁见 `./norms/AGENTS-project.md` §6.2：

| 检查类别 | 检查内容 | 失败处理 |
|---------|---------|---------|
| 版本一致性 | 新增/修改代码中的版本号是否与 pyproject.toml 一致 | 统一到 pyproject.toml 单一来源 |

**最后更新**：2026-09-12
**版本**：2.2  
**相关文件**：../AGENTS.md（主索引）  
**参考规范**：PEP 8、PEP 484（类型注解）、PEP 517（构建系统）