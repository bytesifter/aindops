## 1. 建立共享规范

- [x] 1.1 创建 `AGENTS-code.md`（程序项目层），承载跨语言通用代码规范：文件命名统一（kebab-case）、常量与魔法数字、错误/异常处理原则、复杂度与嵌套控制、测试要求、重复实现检查；首行声明归属与「语言特有内容见各语言规范、注释原则见 `./AGENTS-comments.md`」，验证：文件存在且仅含跨语言通用条目
- [x] 1.2 `AGENTS.md` §二 程序项目层登记 `AGENTS-code.md`，验证：路由表出现该文件且层归属正确

## 2. 语言文件瘦身（通用段改指针）

- [x] 2.1 `AGENTS-java.md`：通用段（常量与魔法数字、复杂度、测试、去重）改指针 `./AGENTS-code.md`；保留 Gradle、DDD、record、Javadoc 格式，验证：无跨语言通用规则正文
- [x] 2.2 `AGENTS-ts.md`：通用段改指针；保留 Bun、strict、ESM、类型系统，验证：同上
- [x] 2.3 `AGENTS-python.md`：通用段改指针；保留 uv、mypy、docstring、PEP，验证：同上
- [x] 2.4 `AGENTS-go.md`：通用段改指针；保留 go 工具链、并发/errgroup、错误包装，验证：同上
- [x] 2.5 `AGENTS-ts-vue.md`、`AGENTS-java-spring-cloud.md`：核对并删除与 `AGENTS-code.md` 或其他语言重复的通用段，改为指针，验证：无重复通用正文

## 3. 校验与收尾

- [x] 3.1 运行 `openspec validate extract-shared-code-norm --strict`，验证：无 ERROR
- [x] 3.2 运行 `.githooks/check-spec-consistency.sh`，验证：输出 `OK`
- [x] 3.3 扫描四语言文件的「代码风格/质量」段，验证：不再出现跨语言重复的通用规则正文（命名原则、常量、错误处理原则、测试要求）
