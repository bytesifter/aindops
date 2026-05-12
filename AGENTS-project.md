# AGENTS-project.md 项目形态规范

## 一、项目形态判定

### 1.1 判定流程

LLM 进入目录后，按照以下流程判定项目形态：

```
进入目录
    │
    ▼
检查根目录是否有构建配置文件
(build.gradle / build.gradle.kts / package.json
 / pyproject.toml / go.mod / pom.xml)
    │
    ├── 有 1 个 ──→ Multirepo（单一项目）
    ├── 有 0 个 ──→ 扫描子目录查找构建配置
    │               ├── ≥1 个子项目 ──→ Monorepo（多项目）
    │               └── 0 个 ──→ 无法识别，报错
    └── ≥2 个不同技术栈 ──→ 程序错误，报告给人
```

**构建配置文件对应关系：**

| 配置文件 | 语言/技术栈 | 备注 |
|---------|------------|------|
| `build.gradle` / `build.gradle.kts` | Java / Kotlin | Gradle 项目 |
| `pom.xml` | Java | Maven 项目（不推荐，提示迁移） |
| `package.json` | TypeScript / JavaScript | Bun / npm 项目 |
| `pyproject.toml` | Python | uv 项目 |
| `go.mod` | Go | Go 模块 |
| `Cargo.toml` | Rust | （扩展预留） |

### 1.2 多配置冲突处理

如果根目录同时存在两个或以上不同技术栈的构建配置文件（例如 `package.json` + `build.gradle.kts`），判定为**程序错误**，LLM 必须输出以下信息并停止：

```
错误：当前目录检测到多个构建配置文件：
  - package.json（TypeScript）
  - build.gradle.kts（Java）
项目形态无法确定，请确认当前工作目录是否正确。
```

### 1.3 规范选择

根据判定结果选择对应规范：

| 项目形态 | 行为 |
|---------|------|
| Multirepo | 应用对应语言规范 |
| Monorepo | 应用 AGENTS-project.md 并报告子项目给人确认 |
| 无法识别 | 报错退出 |
| 程序错误 | 报告给人 |

## 二、Monorepo 规范

### 2.1 目录结构约定

Monorepo 推荐使用以下目录结构，按技术栈和应用类型组织：

```
monorepo-root/
├── services/          # Java 微服务
│   ├── user-svc/
│   ├── order-svc/
│   └── payment-svc/
├── apps/              # 前端/CLI 应用
│   ├── web/           # TypeScript + Vue
│   └── cli/           # Go CLI 工具
├── workers/           # Python 数据处理
│   └── analytics/
├── packages/          # 共享库
│   ├── shared-types/  # TS 共享类型
│   └── common-utils/  # Java 公共工具
└── docs/              # 项目文档
```

- `services/`：Java 后端微服务
- `apps/`：可部署的前端或 CLI 应用
- `workers/`：数据处理/后台任务
- `packages/`：跨项目共享的库

### 2.2 构建命令执行

所有构建命令**在子目录内执行**，即先 `cd` 到子项目目录，再运行业务命令：

```bash
# ✅ 正确：先进入子目录
cd services/user-svc
./gradlew build

# ✅ 正确
cd apps/web
bun run build

# ❌ 禁止：在根目录运行子项目的构建命令
./gradlew build          # 失败：根目录没有 build.gradle
```

### 2.3 LLM 检测流程

LLM 进入 Monorepo 根目录后：

1. 扫描所有子目录，统计找到的子项目和对应的技术栈
2. 报告给人确认：

```
检测到 Monorepo，共发现 3 个子项目：
  - services/user-svc/       (Java + Spring Cloud)
  - services/order-svc/      (Java + Spring Cloud)
  - apps/web/                (TypeScript + Vue)
建议进入对应子目录后操作，或指定要处理的模块。
```

3. 等待用户确认后，进入对应子目录执行开发

### 2.4 跨技术栈注意事项

- 技术栈规范的优先级：子目录检测到的语言规范 > 根级通用规范
- 示例项目判定：仅匹配仓库根目录名，子目录名不参与 -example 判断
- 共享库（packages/）遵循其对应语言的技术栈规范

## 三、Multirepo 规范

### 3.1 单一项目直接进入

根目录存在一个构建配置文件时，判定为 Multirepo（单一项目），直接应用对应语言规范：

```
根目录发现 build.gradle.kts
→ "检测到 Java 项目，应用 AGENTS-java.md 规范"
→ 正常执行后续开发流程
```

### 3.2 规范映射

| 检测到 | 应用的规范 |
|--------|-----------|
| `build.gradle.kts` + Nacos 依赖 | AGENTS-java.md + AGENTS-java-spring-cloud.md |
| `build.gradle.kts`（无 Nacos） | AGENTS-java.md |
| `package.json` + `bun.lock` + `.vue` 文件 | AGENTS-ts.md + AGENTS-ts-vue.md |
| `package.json` + `bun.lock` | AGENTS-ts.md |
| `pyproject.toml` + `uv.lock` | AGENTS-python.md |
| `go.mod` | AGENTS-go.md |

## 四、-example 匹配规则

### 4.1 根目录名匹配

示例项目的判定依据为**仓库根目录的名称**：

- 匹配条件：仓库根目录名以 `-example` 结尾
- 匹配范围：整个仓库执行简化规范，所有子项目均按示例项目处理
- 不匹配场景：Monorepo 中某个子目录名为 `my-app-example` 不触发简化

```
/path/to/my-project-example/     ← 匹配，整个仓库简化
        ↑ 根目录名以 -example 结尾

/path/to/my-project/example-app/ ← 不匹配，这是普通子目录
```

### 4.2 示例项目规范

判定为示例项目后，LLM 按以下规则执行：
- 优先查找对应语言规范中的示例简化章节（如 AGENTS-python.md 的「七、示例项目简化规范」）
- 如无专项简化章节，默认执行简化原则：不重架构、只实现核心功能、保持代码简洁
- 类型注解等质量要求可酌情降低（参考对应语言的具体说明）

## 五、LLM 工作流与检查清单

### 5.1 项目形态声明

LLM 进入项目后，必须按以下格式声明：

```
检测到 {项目形态}，{报告内容}
```

**示例：**
- "检测到 Java Multirepo 项目，应用 AGENTS-java.md 规范"
- "检测到 Monorepo，共发现 3 个子项目（Java/TS/Python），建议 cd 到对应子目录操作"
- "检测到 Python 示例项目（仓库名以 -example 结尾），应用简化规范"

### 5.2 检查清单

#### 进入项目时检查
- [ ] **构建配置检测**：扫描当前目录的构建配置文件
- [ ] **项目形态判定**：根据配置数量判定 Multirepo/Monorepo/冲突
- [ ] **-example 判定**：检查仓库根目录名是否以 -example 结尾
- [ ] **规范选择声明**：明确声明应用的规范组合

#### Monorepo 专项检查
- [ ] **子项目扫描**：扫描所有子目录并统计项目计数
- [ ] **技术栈识别**：识别每个子项目的技术栈
- [ ] **报告给人**：输出子项目列表并等待确认

#### 任务执行时检查
- [ ] **构建目录确认**：确认在子目录内执行构建命令
- [ ] **规范符合性**：检查工作是否符合对应语言规范

---

**最后更新**：2026-05-10  
**版本**：1.0  
**相关文件**：AGENTS.md（主索引）  
**参考规范**：AGENTS-java.md、AGENTS-python.md、AGENTS-ts.md、AGENTS-go.md
