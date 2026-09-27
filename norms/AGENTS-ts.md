# AGENTS-ts.md TypeScript 代码专项规范

## 一、TypeScript 项目规范概述

本规范适用于所有 TypeScript 项目开发，所有 TypeScript 项目必须严格遵守，适用于人工开发及 AI 辅助开发全流程。

## 二、项目结构与命名

### 2.1 项目结构规范

**布局默认：** 默认结构见 `./norms/agents-defaults.yaml` 的 `layout.typescript`（`structure`）。默认扁平放置 `.ts` 文件，也可按功能组织子目录；框架专项规范可按框架特征组织（见 `./norms/AGENTS-ts-vue.md`）。

- **src/**：TypeScript 源码目录，所有 `.ts` 文件直接放在此目录或按功能子目录组织
- **tests/**：测试目录，文件命名 `*.test.ts` 或 `*.spec.ts`
- 配置文件（`package.json`、`tsconfig.json` 等）放在项目根目录

### 2.2 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|---------|---------|------|
| `.ts` 文件 | **kebab-case** | `use-auth.ts`、`api-client.ts` |
| `.ts` 类型定义文件 | **kebab-case** | `user-types.ts`、`api-types.ts` |
| 测试文件 | **kebab-case** + `.test`/`.spec` | `api-client.test.ts` |
| 目录 | **kebab-case** | `auth/`、`api/`、`shared/` |

### 2.3 标识符命名规范

| 标识符 | 命名规则 | 示例 |
|--------|---------|------|
| 变量名 | **camelCase** | `userName`、`apiClient` |
| 函数名 | **camelCase** | `getUser()`、`formatDate()` |
| 类名 | **PascalCase** | `UserService`、`ApiClient` |
| 接口名 | **PascalCase** | `UserProps`、`ApiResponse` |
| 类型别名 | **PascalCase** | `UserId`、`Nullable<T>` |
| 枚举名 | **PascalCase** | `HttpStatus`、`UserRole` |
| 枚举成员 | **PascalCase** | `HttpStatus.OK`、`UserRole.Admin` |
| 常量 | **UPPER_SNAKE_CASE** | `MAX_RETRY_COUNT`、`API_BASE_URL` |
| 泛型参数 | **大写单字母或 PascalCase** | `T`、`K`、`V`、`TData` |

## 三、代码风格与类型系统

### 3.1 语言版本
- 语言版本默认见 `./norms/agents-defaults.yaml`，以项目 `package.json` 中 `typescript` 声明为准

### 3.2 类型安全（strict 模式强制）

`tsconfig.json` [必须]开启严格模式：

```json
{
  "compilerOptions": {
    "strict": true,
    "target": "ESNext",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "noEmit": true,
    "skipLibCheck": true
  }
}
```

- **strict: true**：启用所有严格类型检查选项
- [禁止]使用 `any` 类型，必要时使用 `unknown` 替代
- [禁止]使用 `@ts-ignore` 或 `@ts-expect-error`（除非有明确理由并注释说明）
- [推荐]使用 `as const` 确保字面量类型推断
- [推荐]使用 `satisfies` 操作符进行类型推导验证

### 3.3 模块系统（ESM 强制）

所有 TypeScript 项目[必须]使用 ES Module 系统：

```json
// package.json
{
  "type": "module"
}
```

- [必须]使用 `import` / `export` 语法
- [禁止]使用 CommonJS：`require()`、`module.exports`
- [禁止]在 `.ts` 文件中使用 `.js` 扩展名导入（Bun 原生支持无扩展名导入）

### 3.4 代码规范
- 使用 ESLint + `@typescript-eslint` 严格规则集进行代码检查
- 使用 Prettier 进行代码格式化（行宽=100，单引号，尾逗号）
- 导入顺序：标准库 → 第三方库 → 本地模块，每类之间空行分隔

```json
// .prettierrc
{
  "semi": true,
  "singleQuote": true,
  "trailingComma": "all",
  "printWidth": 100,
  "tabWidth": 2
}
```

### 3.5 导入路径规范
- 推荐使用 `@/` 路径别名映射到 `src/` 目录，避免深层相对路径
- `tsconfig.json` 中配置路径别名：

```json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

- [推荐]：`import { getUser } from '@/api/user'`
- 不推荐：`import { getUser } from '../../api/user'`
- [禁止]：使用三层以上相对路径（`../../../`）

### 3.6 函数与组件设计
- 函数参数超过 3 个时使用 options 对象模式
- 通用代码规范（命名、复杂度、死代码等）见 `./norms/AGENTS-code.md`

### 3.7 类型与接口定义
- [推荐] 优先使用 `interface` 定义对象类型（更好的类型检查和错误提示）
- **使用 `type`** 定义联合类型、交叉类型、工具类型
- 导出类型时使用 `export type` 确保编译时被擦除

```typescript
// 接口（推荐用于对象类型）
export interface User {
  id: string;
  name: string;
}

// 类型别名（用于联合、交叉等）
export type Status = 'active' | 'inactive';
export type UserWithRole = User & { role: string };
```

### 3.8 常量与魔术数字
- 命名风格使用 `UPPER_SNAKE_CASE`；通用规则见 `./norms/AGENTS-code.md`

### 3.9 测试覆盖率
- 默认使用 `bun test` 运行测试（覆盖 `.ts` / `.tsx` 逻辑）
- 框架组件测试（如 `.vue` SFC）由框架专项规范规定方案（`bun test` 不直接编译 SFC）
- 通用测试要求见 `./norms/AGENTS-code.md`

### 3.10 文档注释（JSDoc）

注释通用原则详见 `./norms/AGENTS-comments.md`，本节定义 TypeScript 特有的 JSDoc 格式规范。

**格式要求：**

- 使用 `/** ... */` 格式
- 第一行为函数/类型用途的简要描述
- 必须使用 `@param` 标注每个参数（无参函数除外）
- 必须使用 `@returns` 标注返回值（void 函数除外）

**适用范围：**

- 所有 `export` 函数
- 所有 `export` 接口（`interface`）
- 所有 `export` 类型别名（`type`）

**示例：**

```typescript
/**
 * 根据用户ID查询用户信息。
 *
 * @param userId - 用户唯一标识，不能为空字符串
 * @returns 用户信息，不存在时返回 null
 */
export function findById(userId: string): User | null {
  if (!userId) {
    throw new Error('userId 不能为空');
  }
  return userRepository.findById(userId);
}
```

**反例：**

```typescript
// ❌ 错误：无意义的 JSDoc
/**
 * 获取用户名。
 *
 * @param user - 用户
 * @returns 用户名
 */
export function getUserName(user: User): string {
  return user.name;
}
```

对于简单的 getter、属性访问等自解释函数，如果逻辑简单且命名清晰，可不添加 JSDoc 注释。

## 四、工具链（强制使用 Bun）

### 4.1 统一使用 Bun

所有 TypeScript 项目[必须]使用 Bun 作为运行时和包管理器，[禁止] 使用 npm、pnpm、yarn。

### 4.2 命令规范

| 操作 | 正确命令（使用 Bun） | 错误命令（禁止使用） |
|------|---------------------|-------------------|
| 初始化项目 | `bun init` | `npm init` |
| 安装依赖 | `bun install` | `npm install`、`pnpm install`、`yarn` |
| 添加包 | `bun add express` | `npm install express` |
| 添加开发依赖 | `bun add -d typescript` | `npm install -D typescript` |
| 移除依赖 | `bun remove <pkg>` | `npm uninstall <pkg>` |
| 运行 TypeScript | `bun run index.ts` | `tsc && node index.js` |
| 运行测试 | `bun test` | `jest`、`mocha`（框架组件测试见框架专项） |
| 构建/打包 | `bun build ./src/main.ts` | `webpack`、`rollup` |
| 运行脚本 | `bun run <script>` | `npm run <script>` |
| 类型检查 | `bunx tsc --noEmit` | 不检查类型直接运行 |

### 4.3 配置文件
- `package.json`：项目配置和脚本入口
- `tsconfig.json`：TypeScript 编译器配置（仅用于类型检查，不用于编译输出）
- `bun.lock`：依赖锁文件（自动生成，加入版本控制）

### 4.4 无需安装的工具

以下功能由 Bun 内置提供，**无需额外安装**：
- TypeScript 运行（`bun run`）
- 测试框架（`bun test`）
- 打包工具（`bun build`）
- 包管理（`bun install`、`bun add`）

### 4.5 需要额外安装的工具

以下工具**需要额外安装**：
- `eslint` + `@typescript-eslint`（代码检查）
- `prettier`（代码格式化）

## 五、开发实践与示例

### 5.1 新项目初始化

```bash
# 创建新 TypeScript 项目
mkdir my-ts-project
cd my-ts-project

# 初始化 Bun 项目
bun init

# 添加依赖
bun add express
bun add -d @types/express
```

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

### 5.2 目录结构初始化命令

```bash
# 创建标准目录结构
mkdir -p src tests

# 创建入口文件
cat > src/main.ts << 'EOF'
const greeting: string = 'Hello, TypeScript!';
console.log(greeting);
EOF
```

> 以上命令为 Unix shell（bash）示例；Windows PowerShell 环境需使用等价命令。

### 5.3 常用脚本配置

```json
// package.json scripts
{
  "scripts": {
    "dev": "bun run --watch src/main.ts",
    "start": "bun run src/main.ts",
    "test": "bun test",
    "typecheck": "bunx tsc --noEmit",
    "lint": "eslint src/",
    "format": "prettier --write src/"
  }
}
```

### 5.4 最佳实践

1. **依赖管理**：使用 `bun add` 添加依赖，保持 `package.json` 整洁
2. **版本控制**：将 `bun.lock` 文件加入版本控制
3. **类型优先**：先定义类型/接口，再实现逻辑
4. **代码质量**：配置 ESLint + Prettier，提交前检查
5. **持续类型检查**：在 CI 中运行 `bunx tsc --noEmit` 确保无类型错误

**最后更新**：2026-09-12
**版本**：1.1
**相关文件**：../AGENTS.md（主索引）、./norms/AGENTS-ts-vue.md（Vue 框架规范）
**参考规范**：TypeScript 官方规范、Bun 官方文档、ESLint + @typescript-eslint 规则集
