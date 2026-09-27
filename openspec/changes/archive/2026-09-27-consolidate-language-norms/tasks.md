# Tasks

## 1. 重组 AGENTS-code.md（跨语言 + 注释 + 语言小节）

- [x] 1.1 编写 `norms/AGENTS-code.md` 第一部分「跨语言通用」（迁移原 AGENTS-code.md 44 行内容，微调保持精简）与第二部分「注释原则」（迁移原 AGENTS-comments.md 核心原则/禁止模式/标记格式/AI 注释策略）；验证：文件含「一、跨语言通用」与「二、注释原则」两节，且原 code 全部规则条目无遗漏
- [x] 1.2 编写「三、各语言小节」的 TypeScript 小节（原 298 行 → ≤15 行）：引用 TS 官方文档 + ESLint/Prettier 链接；保留团队增量（Bun 强制禁 npm/pnpm/yarn、strict 强制、@/ 别名、JSDoc 中文要求）；删除命名表/工具配置块/初始化教程；验证：grep 到 TS 官方链接与「Bun」强制条目，且无 npm 相关命令表残留
- [x] 1.3 编写 Vue 小节（原 283 行 → ≤15 行）：引用 Vue 官方 Style Guide 链接；保留增量（功能自治目录、Composition API + script setup 强制、Pinia 禁 Vuex、scoped、300 行约束）；验证：grep 到 Vue Style Guide 链接与 Pinia 强制条目
- [x] 1.4 编写 Java 小节（原 298 行 → ≤15 行）：引用 Google Java Style Guide + Effective Java 链接；保留增量（Gradle 强制禁 Maven、阿里云镜像仓库、DDD 四层包结构约定）；验证：grep 到 Google Java Style 链接与 Gradle 强制条目、DDD 分层描述
- [x] 1.5 编写 Spring Cloud 小节（原 318 行 → ≤15 行）：引用 Spring / Spring Cloud Alibaba 官方链接；保留增量（@ConfigurationProperties 禁散落 @Value、OpenFeign 强制、Result\<T\> 统一返回体、Data ID 命名规则）；验证：grep 到官方链接与 @ConfigurationProperties / OpenFeign 强制条目
- [x] 1.6 编写 Python 小节（原 175 行 → ≤15 行）：引用 PEP 8 / PEP 517 / Google Python Style Guide 链接；保留增量（uv 强制禁 pip、src-layout、禁止 print 代替 logging、单一真相来源、敏感字段统一管理）；验证：grep 到 PEP 链接与 uv 强制、禁 print 条目
- [x] 1.7 编写 Go 小节（原 262 行 → ≤15 行）：引用 Go 官方 + Effective Go 链接；保留增量（golangci-lint、禁止第三方测试框架、cmd/internal/pkg 布局）；验证：grep 到 Effective Go 链接与 golangci-lint 条目
- [x] 1.8 更新 `norms/AGENTS-code.md` 尾部元数据（版本 v1.0、最后更新 2026-09-27）；验证：文件尾部含「版本」字段

## 2. 删除旧规范文件

- [x] 2.1 用 `git rm` 删除 7 个旧文件（AGENTS-comments.md、AGENTS-java.md、AGENTS-java-spring-cloud.md、AGENTS-ts.md、AGENTS-ts-vue.md、AGENTS-python.md、AGENTS-go.md）；验证：`norms/` 下 7 个文件不存在，且这些文件名不再出现在路由表之外的其他文件正文

## 3. 更新路由表与引用

- [ ] 3.1 更新 `AGENTS.md` §二 程序项目层表：9 行 → 2 行（`AGENTS-code.md` 描述改为「跨语言通用 + 注释 + 各语言小节」、`AGENTS-docs.md` 保留）；验证：§二 程序项目层仅剩 code / docs 两行，且与 norms/ 实际文件一致
- [x] 3.2 更新 `norms/AGENTS-project.md`：§4.2 规范映射表「构建配置 → 语言规范文件」改为「构建配置 → AGENTS-code.md 对应语言小节」、§4.1/§7.1 示例文本与尾部「参考规范」路径更新；验证：全文 grep 无指向已删除 7 文件的 `AGENTS-(java|ts|python|go|...).md` 引用
- [x] 3.3 更新 `norms/AGENTS-docs.md` 与 `norms/AGENTS-openspec.md` 中对被删文件的引用（如有指向 comments/code 的路径改为新结构）；验证：两文件内无失效路径

## 4. 验证与归档

- [x] 4.1 全量 grep 验证：`norms/`、`AGENTS.md`、`README.md`、`cli/` 内无指向已删除 7 个规范文件的路径引用；验证：grep 零匹配
- [ ] 4.2 运行 `openspec validate --all` 通过；验证：validate 全绿（skip_specs 不建 spec）
- [x] 4.3 抽查合并后规范体系可用性：`and-norm-audit` 对合并后 `norms/` 运行（或人工核对 §二 路由表 → code 小节可定位）；验证：审计/定位通过，无「引用缺失」
- [x] 4.4 归档本 change：`openspec archive --skip-specs` 后再次 `openspec validate --all` 通过；验证：validate 全绿
