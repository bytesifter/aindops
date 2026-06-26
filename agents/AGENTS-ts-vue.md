# AGENTS-ts-vue.md Vue 3 + TypeScript 框架专项规范

## 一、Vue 项目规范概述

本规范适用于所有基于 Vue 3 + TypeScript 的前端项目，**所有 Vue 项目必须严格遵守**，适用于人工开发及 AI 辅助开发全流程。使用本规范前请确保已阅读并遵守 `./AGENTS-ts.md`（TypeScript 通用规范）。

## 二、项目结构与组织

### 2.1 目录规范（功能自治方案A）

Vue 项目采用**功能自治**的目录组织方式。每个功能模块包含该功能所需的所有文件（页面、组件、composable、store），实现高内聚。

```text
src/
├── auth/                       # 功能：认证
│   ├── Login.vue               # 页面（PascalCase）
│   ├── Register.vue
│   ├── useAuth.ts              # composable（kebab-case）
│   └── auth-store.ts           # Pinia store（kebab-case）
├── product/                    # 功能：商品
│   ├── ProductList.vue
│   ├── ProductDetail.vue
│   ├── ProductCard.vue         # 功能内组件
│   ├── useProduct.ts
│   └── product-store.ts
├── shared/                     # 纯公共：UI 组件、工具
│   ├── components/
│   │   ├── AppHeader.vue       # 纯 UI 组件，不含业务逻辑
│   │   ├── ConfirmDialog.vue
│   │   └── LoadingSpinner.vue
│   ├── composables/
│   │   └── useDebounce.ts      # 通用工具 composable
│   └── types/
│       └── common.ts           # 通用类型定义
├── App.vue                     # 根组件
└── main.ts                     # 入口文件
```

### 2.2 目录命名规则

| 目录 | 命名规则 | 示例 |
|------|---------|------|
| 功能目录 | **kebab-case** | `auth/`、`product/` |
| shared 目录 | **固定为 shared** | `shared/` |
| 子目录 | **kebab-case** | `components/`、`composables/` |

### 2.3 公共组件与业务组件的判断规则

```text
这个组件会被多个功能使用吗？
├── 是 → shared/components/
└── 否 → 所在功能目录内

这个组件包含业务逻辑吗？
├── 是 → 不能放 shared（shared 只放纯 UI）
└── 否 → shared/ 合适
```

- `AppHeader.vue` → 纯 UI，跨功能 → `shared/components/`
- `AuthForm.vue` → 有认证业务逻辑 → `auth/`
- `LoadingSpinner.vue` → 纯 UI，到处使用 → `shared/components/`
- `ProductCard.vue` → 有商品展示业务 → `product/`

## 三、组件规范

### 3.1 组件文件命名

Vue 组件文件**必须**使用 **PascalCase** 命名：

| 文件类型 | 命名规则 | 示例 |
|---------|---------|------|
| 页面组件 | **PascalCase.vue** | `Login.vue`、`ProductList.vue` |
| 可复用组件 | **PascalCase.vue** | `AppHeader.vue`、`ConfirmDialog.vue` |

### 3.2 组件结构（Composition API + `<script setup>` 强制）

所有 Vue 组件**必须**使用 Composition API 和 `<script setup lang="ts">` 语法，**禁止**使用 Options API。

```vue
<script setup lang="ts">
// 组件逻辑：Composition API
import { ref, computed } from 'vue'

const count = ref(0)
const double = computed(() => count.value * 2)
</script>

<template>
  <div class="counter">
    <p>{{ count }}</p>
    <button @click="count++">+1</button>
  </div>
</template>

<style scoped>
/* 默认使用 scoped 样式 */
.counter { text-align: center; }
</style>
```

### 3.3 Props 类型声明

Props**必须**使用纯类型声明方式：

```typescript
// ✅ 正确：纯类型声明
defineProps<{
  title: string
  count?: number
  items: string[]
}>()

// ❌ 禁止：runtime 声明方式
defineProps({
  title: { type: String, required: true },
  count: { type: Number, default: 0 }
})
```

### 3.4 Emits 类型声明

Emits**必须**使用纯类型声明方式：

```typescript
// ✅ 正确：类型声明
defineEmits<{
  (e: 'submit', id: number): void
  (e: 'cancel'): void
}>()

// 或使用更简洁的语法
defineEmits<{
  submit: [id: number]
  cancel: []
}>()
```

### 3.5 组件大小约束

- 单个 `.vue` 文件**不得超过 300 行**
- 超过 300 行时**必须**拆分为子组件或 composable
- 可复用逻辑**必须**抽取为 composable

### 3.6 模板规范

- 模板**必须**保持简洁，复杂渲染逻辑移至 computed 或函数
- 禁止在模板中编写复杂表达式（三元嵌套、复杂运算等）
- `v-for` 使用时**必须**绑定 `:key`
- 条件渲染优先使用 `v-if` / `v-else-if` / `v-else`

## 四、Composable 规范

### 4.1 命名规则
- composable 函数名**必须**以 `use` 开头：`useAuth`、`useDebounce`
- composable 文件名**必须**使用 **kebab-case**：`use-auth.ts`、`use-debounce.ts`

### 4.2 组织位置
- 功能相关的 composable 放在对应功能目录：`auth/useAuth.ts`
- 跨功能通用的 composable 放在 `shared/composables/`：`shared/composables/useDebounce.ts`

### 4.3 编写规范
- composable**必须**返回对象，便于解构
- composable 内部逻辑**必须**保持纯函数风格，避免副作用
- 副作用（如 API 调用、定时器）**必须**在 `onUnmounted` 中清理

```typescript
// shared/composables/use-debounce.ts
export function useDebounce<T extends (...args: unknown[]) => void>(
  fn: T,
  delay: number
) {
  let timer: ReturnType<typeof setTimeout>

  const debouncedFn = (...args: Parameters<T>) => {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }

  onUnmounted(() => clearTimeout(timer))

  return { debouncedFn }
}
```

## 五、状态管理（Pinia 强制）

### 5.1 统一使用 Pinia

所有 Vue 项目**必须**使用 Pinia 进行状态管理，**禁止**使用 Vuex。

```typescript
// stores/counter-store.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useCounterStore = defineStore('counter', () => {
  const count = ref(0)
  const double = computed(() => count.value * 2)

  function increment() {
    count.value++
  }

  return { count, double, increment }
})
```

### 5.2 Store 规范
- Store 名称**必须**使用 **kebab-case** 文件名：`user-store.ts`、`product-store.ts`
- Store 定义**必须**使用 Composition API 风格（setup store）
- 每个 store 文件**不超过 200 行**

### 5.3 组织位置
- 功能相关的 store 放在对应功能目录：`auth/auth-store.ts`
- 全局共享的 store 放在 `src/stores/` 目录

## 六、路由规范（Vue Router）

### 6.1 路由文件组织
- 路由配置文件统一放在 `src/router/index.ts`
- 路由路径**必须**使用 **kebab-case**
- 页面组件导入使用动态导入（懒加载）

```typescript
// src/router/index.ts
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/auth/Login.vue')
    },
    {
      path: '/product/:id',
      name: 'product-detail',
      component: () => import('@/product/ProductDetail.vue')
    }
  ]
})
```

## 七、样式规范

### 7.1 作用域样式

所有组件样式**默认使用 `scoped`**：

```vue
<style scoped>
/* 此样式仅作用于当前组件 */
.title { color: #333; }
</style>
```

- 全局样式**必须**统一在一个入口文件管理：`src/assets/global.css`
- 禁止在组件中使用非 scoped 样式（除非有明确理由并注释说明）

### 7.2 CSS 预处理器
- 推荐使用 **SCSS** 作为 CSS 预处理器
- 在 `vite.config.ts` 中配置全局变量文件

## 八、构建与工具链

### 8.1 构建工具
- 使用 **Vite** 作为构建工具（Vue 官方推荐，Bun 兼容）
- 使用 `@vitejs/plugin-vue` 插件

### 8.2 项目初始化命令

```bash
# 创建新 Vue + TypeScript 项目
bun create vue my-vue-project --typescript --pinia --router

# 进入项目
cd my-vue-project

# 安装依赖
bun install

# 启动开发服务器
bun run dev
```

### 8.3 常用脚本配置

```json
{
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc --noEmit && vite build",
    "preview": "vite preview",
    "test": "bun test",
    "lint": "eslint src/",
    "format": "prettier --write src/"
  }
}
```

## 九、LLM 工作流与检查

### 9.1 Vue 项目识别

LLM 进入项目后，在确认 TypeScript 项目的基础上，进一步识别 Vue 项目特征：
- 检查是否存在 `.vue` 文件
- 检查是否存在 `vite.config.ts`
- 检查 `package.json` 是否包含 `vue` 依赖

### 9.2 规范应用声明

- **Vue 项目**："检测到 Vue + TypeScript 项目，应用 ./AGENTS-ts-vue.md 规范"

### 9.3 Vue 项目检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别 Vue + TypeScript 项目
- [ ] **规范选择**：选择 ./AGENTS-ts.md + ./AGENTS-ts-vue.md
- [ ] **声明规范**：明确声明应用的规范

#### Vue 特定检查
- [ ] **Bun 使用检查**：确认使用 Bun，禁止 npm
- [ ] **目录结构检查**：确认使用功能自治方案A + shared/兜底
- [ ] **组件结构检查**：确认使用 `<script setup lang="ts">`，禁止 Options API
- [ ] **Props 类型检查**：确认使用纯类型声明
- [ ] **状态管理检查**：确认使用 Pinia，禁止 Vuex
- [ ] **样式检查**：确认默认使用 scoped

#### 任务完成时检查
- [ ] **规范符合性**：检查工作是否符合本规范
- [ ] **质量验证**：运行 `bun run build` 构建成功，`bun test` 测试通过

**相关文件**：./AGENTS.md（主索引）、./AGENTS-ts.md（TypeScript 通用规范）
**版本**：1.0
**前置规范**：./AGENTS-ts.md（必须同时应用）
**相关文件**：./AGENTS.md（主索引）、./AGENTS-ts.md（TypeScript 通用规范）
