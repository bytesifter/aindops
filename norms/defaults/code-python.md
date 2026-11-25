# Python 代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**默认值层**（AndOps 出默认、项目可覆盖；覆盖公式见根 `AGENTS.md` §二）；父规则（跨语言通用 / 注释原则）见 `norms/core/AGENTS-code.md`（项目经根 `AGENTS.md` 指针回读）。

- 版本接线：`pyproject.toml` 的 `requires-python`；未声明取 `toolchain.python`
- 代码风格 / 命名遵循 PEP 8（https://peps.python.org/pep-0008/）与 Google Python Style Guide；构建遵循 PEP 517 / 518
- [必须] 工具链统一 uv（[禁止] pip / `uv pip install`）；采用 src-layout（`src/<package_name>/`，与 `pyproject.toml` 项目名一致）
- [必须] 禁止 `print()` 代替 `logging`；函数参数与返回值[必须]完整类型注解，mypy [必须]strict
- 版本号单一真相来源（`importlib.metadata.version`）；敏感字段列表（token / password / secret 等）[必须]在唯一模块定义
- [必须] 依赖安装经 PyPI 加速镜像源（如 `https://mirrors.aliyun.com/pypi/simple/`），[禁止] 默认直连 `pypi.org`
- 注释格式：docstring（Google 风格，`Args:` / `Returns:` / `Raises:`），原则见 §二
- 静态检查工具：`ruff`（lint + format）+ `mypy`；推荐命令 `ruff check . && ruff format --check . && mypy src`
- 项目结构默认见 `./norms/defaults/agents-defaults.yaml` 的 `layout.python`

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
