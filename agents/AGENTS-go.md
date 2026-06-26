# AGENTS-go.md Go 代码专项规范

## 一、Go 项目规范概述

本规范适用于所有 Go 项目开发，**所有 Go 项目必须严格遵守**，适用于人工开发及 AI 辅助开发全流程。

## 二、工具链规范（强制使用 Go 原生工具链）

### 2.1 工具链选择

所有 Go 项目必须使用 Go 原生工具链进行构建和管理，**禁止使用第三方构建工具**。

### 2.2 命令规范

| 操作 | 正确命令 | 说明 |
|------|---------|------|
| 构建项目 | `go build ./...` | 构建所有包 |
| 运行测试 | `go test ./...` | 运行所有测试 |
| 安装依赖 | `go mod tidy` | 同步依赖 |
| 添加依赖 | `go get <pkg>` | 添加新依赖 |
| 运行应用 | `go run .` | 运行 main 包 |
| 编译安装 | `go install ./...` | 安装到 GOPATH/bin |
| 格式化代码 | `gofmt -l -w .` | 格式化所有文件 |
| 代码检查 | `golangci-lint run` | 静态分析 |

### 2.3 配置文件

| 文件 | 用途 | 必须 |
|------|------|------|
| `go.mod` | 模块定义与依赖管理 | **是** |
| `go.sum` | 依赖校验锁文件 | **是** |
| `.golangci.yml` | golangci-lint 配置 | 推荐 |

### 2.4 命令对比表

| 操作 | 正确命令（Go 原生） | 错误命令（禁止使用） |
|------|-------------------|-------------------|
| 构建项目 | `go build ./...` | `make build`（无 Makefile 时） |
| 运行测试 | `go test ./...` | 任何第三方测试框架代替 |
| 添加依赖 | `go get <pkg>` | 手动编辑 go.mod |
| 更新依赖 | `go mod tidy` | `go mod vendor` 代替 tidy |

## 三、项目结构与命名

### 3.1 标准项目结构

Go 项目遵循 Go 官方推荐的布局：

```text
go-project/
├── cmd/                   # 可执行程序入口
│   └── myapp/
│       └── main.go
├── internal/              # 私有包（外部不可导入）
│   ├── handler/
│   ├── service/
│   └── repository/
├── pkg/                   # 公开包（可供外部导入）
│   └── utils/
├── api/                   # API 定义（protobuf / OpenAPI）
├── configs/               # 配置文件
├── scripts/               # 构建/部署脚本
├── go.mod
├── go.sum
├── Makefile               # （可选）常用命令快捷方式
└── README.md
```

**规则：**
- `cmd/`：每个可执行程序一个子目录，`main` 函数仅放在这里
- `internal/`：外部不可导入的私有代码，Go 编译器强制检查
- `pkg/`：可以被外部项目导入的公开库代码
- **禁止**在项目根目录放 `main.go`

### 3.2 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|---------|---------|------|
| Go 源文件 | **snake_case** | `user_handler.go`、`http_client.go` |
| 测试文件 | **snake_case** + `_test` | `user_handler_test.go` |
| 包目录 | **小写字母** | `handler/`、`service/` |
| 配置文件 | **snake_case** | `app_config.yaml` |

### 3.3 标识符命名规范

| 标识符 | 命名规则 | 示例 |
|--------|---------|------|
| 导出变量/函数 | **PascalCase** | `GetUser`、`CreateOrder` |
| 未导出变量/函数 | **camelCase** | `getUser`、`parseConfig` |
| 包名 | **小写单数** | `user`、`handler`、`service` |
| 接口名 | **PascalCase** + `er` 后缀（推荐） | `UserRepository`、`EventHandler` |
| 常量 | **PascalCase**（导出）或 **camelCase**（未导出） | `MaxRetryCount`、`defaultTimeout` |
| 错误变量 | 以 `Err` 开头（导出）或 `err` 开头（未导出） | `ErrNotFound`、`errInvalidInput` |

## 四、代码风格与质量

### 4.1 语言版本

- 项目**必须**使用 Go 1.21 及以上版本
- `go.mod` 中的 `go` 指令**必须**设为 `>=1.21`

### 4.2 代码规范

- **必须**使用 `gofmt` 格式化代码（行宽无限制，Go 标准）
- **推荐**使用 `golangci-lint` 进行代码静态分析
- 导入顺序：标准库 → 第三方库 → 本地包，每类之间空行分隔
- 错误处理：**必须**检查所有返回 `error` 的调用

### 4.3 类型系统

- **优先**使用强类型，避免过度使用 `interface{}`
- 使用 `any`（Go 1.18+）替代 `interface{}`
- **推荐**使用 Go 1.18+ 泛型简化重复代码
- **推荐**定义类型别名提高可读性：`type UserID string`

### 4.4 错误处理

```go
// ✅ 正确：检查并处理错误
result, err := doSomething()
if err != nil {
    return fmt.Errorf("doSomething 失败: %w", err)
}

// ❌ 禁止：忽略错误
result, _ := doSomething()

// ❌ 禁止：panic 代替错误返回
if err != nil {
    panic(err)
}
```

- **必须**使用 `%w` 包装错误以保留错误链
- **禁止**使用 `panic` / `recover` 作为常规错误处理
- **推荐**定义哨兵错误：`var ErrNotFound = errors.New("not found")`

### 4.5 并发安全

- 共享内存访问**必须**使用 `sync.Mutex` 或 `sync.RWMutex`
- **优先**使用 Channel 进行 goroutine 间通信
- 使用 `sync.WaitGroup` 或 `errgroup` 管理 goroutine 生命周期
- **禁止**使用 `time.Sleep` 进行同步

### 4.6 代码质量

- 保持函数简短，单一职责原则
- 使用有意义的变量和函数名
- 避免过度复杂的嵌套和逻辑
- `context.Context` **必须**作为函数的第一个参数传递

### 4.7 测试规范

- 使用 Go 原生 `testing` 包，**禁止**引入第三方测试框架作为主要测试工具
- 测试覆盖率**不低于 80%**
- 测试文件放置在与被测代码相同的包中
- 表驱动测试（Table Driven Test）为推荐模式：

```go
func TestAdd(t *testing.T) {
    tests := []struct {
        name string
        a, b int
        want int
    }{
        {"正数相加", 1, 2, 3},
        {"零值相加", 0, 0, 0},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if got := Add(tt.a, tt.b); got != tt.want {
                t.Errorf("Add() = %v, want %v", got, tt.want)
            }
        })
    }
}
```

### 4.8 文档注释（godoc）

注释通用原则详见 `./AGENTS-comments.md`，本节定义 Go 特有的 godoc 格式规范。

**格式要求：**

- 使用 `//` 行注释格式
- 注释放在导出标识符上方，与标识符之间无空行
- 注释以标识符名称开头（如 `// FindByID 根据用户ID查询用户信息。`）
- 包注释以 `// Package <name> ...` 开头

**适用范围：**

- 所有包（在 `package` 声明上方或单独的 `doc.go` 文件中）
- 所有导出函数
- 所有导出类型（`type`）
- 所有导出常量

**示例：**

```go
// FindByID 根据用户ID查询用户信息。
//
// 如果用户不存在，返回 nil 和 ErrNotFound。
func FindByID(userID string) (*User, error) {
    if userID == "" {
        return nil, errors.New("userID 不能为空")
    }
    return userRepo.FindByID(userID)
}
```

**反例：**

```go
// ❌ 错误：无意义的注释
// GetName 获取用户名。
func GetName(u *User) string {
    return u.Name
}
```

对于简单的 getter、属性访问等自解释函数，如果逻辑简单且命名清晰，可不添加 godoc 注释。

## 五、LLM 工作流与检查

### 5.1 Go 项目识别

LLM 进入项目后，必须识别 Go 项目特征：
- 检查当前目录是否存在 `go.mod` 文件

```bash
# LLM 识别 Go 项目
if [ -f "go.mod" ]; then
  echo "检测到 Go 项目"
fi
```

### 5.2 规范应用声明

根据识别结果，LLM 必须明确声明应用的规范：
- **Go 项目**："检测到 Go 项目，应用 `./AGENTS-go.md` 规范"

### 5.3 Go 项目检查清单

#### 进入项目时检查
- [ ] **项目类型识别**：正确识别 Go 项目类型
- [ ] **构建工具检查**：确认使用 Go 原生工具链
- [ ] **规范选择**：选择 ./AGENTS-go.md 规范
- [ ] **规范声明**：明确声明应用 Go 规范

#### Go 特定约束检查
- [ ] **go.mod 检查**：确认 `go.mod` 文件存在且版本 ≥1.21
- [ ] **项目结构检查**：确认使用标准项目布局（cmd/internal/pkg）
- [ ] **代码风格检查**：确认使用 `gofmt` 格式化
- [ ] **错误处理检查**：确认无忽略错误和滥用 panic
- [ ] **并发安全**：确认共享资源使用锁保护

#### 任务完成时检查
- [ ] **构建验证**：运行 `go build ./...` 通过
- [ ] **测试验证**：运行 `go test ./...` 通过
- [ ] **代码检查**：运行 `gofmt -l .` 无未格式化文件

### 5.4 Go 项目执行示例

#### 场景：正式 Go 项目开发
```
用户：开发一个新的 HTTP API 服务

LLM 执行：
1. 检查 go.mod 存在，检测到 Go 项目
2. 选择规范：./AGENTS-go.md
3. 声明规范："检测到 Go 项目，应用 ./AGENTS-go.md 规范"
4. 检查关键约束：
   - 使用 go build/test 命令，禁止第三方工具
   - 使用 cmd/internal/pkg 标准布局
   - 使用 gofmt 格式化代码
5. 执行开发，持续验证规范符合性
```

## 六、开发实践

### 6.1 新项目初始化

```bash
# 创建 Go 项目
mkdir my-go-project
cd my-go-project

# 初始化模块
go mod init github.com/user/my-go-project

# 创建标准目录结构
mkdir -p cmd/myapp internal/handler internal/service internal/repository pkg/utils

# 创建入口文件
cat > cmd/myapp/main.go << 'EOF'
package main

import "fmt"

func main() {
    fmt.Println("Hello, Go!")
}
EOF

# 构建验证
go build ./...
```

### 6.2 常用脚本配置

```makefile
# Makefile（可选）
.PHONY: build test lint clean

build:
	go build ./...

test:
	go test ./... -v -race

lint:
	golangci-lint run

clean:
	go clean -cache
```

### 6.3 最佳实践

1. **依赖管理**：使用 `go mod tidy` 维护依赖，提交 `go.sum` 到版本控制
2. **代码质量**：配置 CI 中运行 `go test -race ./...` 检测竞态条件
3. **接口设计**：接受 `interface` 返回 `struct`（Accept interfaces, return structs）
4. **错误链**：使用 `fmt.Errorf("context: %w", err)` 传递错误上下文
5. **并发控制**：使用 `errgroup` 管理 goroutine 组的错误传播

**参考规范**：Go 官方规范、Effective Go、Go 标准布局  
**版本**：1.0  
**相关文件**：./AGENTS.md（主索引）、./AGENTS-project.md  
**参考规范**：Go 官方规范、Effective Go、Go 标准布局
