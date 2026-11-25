# Go 代码默认

**受众面**：人读面 = 程序项目开发者；交接面 = 无；机器读面 = 无（语言 / 栈默认值，项目可覆盖）。

> 归属：**默认值层**（AndOps 出默认、项目可覆盖；覆盖公式见根 `AGENTS.md` §二）；父规则（跨语言通用 / 注释原则）见 `norms/core/AGENTS-code.md`（项目经根 `AGENTS.md` 指针回读）。

- 版本接线：`go.mod` 的 `go` 指令；未声明取 `toolchain.go`
- 代码风格遵循 Go 官方（https://go.dev/doc/effective_go）与 Effective Go
- [必须] 使用 Go 原生工具链 + `golangci-lint` 静态检查；测试约定见 `./norms/core/AGENTS-test.md` §五（Go 原生 `testing` 包）
- 静态检查工具：`golangci-lint`（含 `go vet`）；推荐命令 `golangci-lint run ./...`
- [必须] 布局：`cmd/`（每可执行程序一目录，main 仅放此处）+ `internal/`（私有）+ `pkg/`（公开）；错误用 `%w` 包装保留错误链（[禁止] panic 作常规错误处理）
- [必须] 模块下载经 `GOPROXY` 加速镜像源（如 `https://goproxy.cn,direct`），[禁止] 默认直连官方 `proxy.golang.org`
- 注释格式：godoc（`//` 行注释，注释以标识符名开头），原则见 §二
- 项目结构默认见 `./norms/defaults/agents-defaults.yaml` 的 `layout.go`

**最后更新**：2026-11-25
**版本**：1.4
**相关文件**：`./AGENTS-code.md`（父规则）、`./agents-defaults.yaml`（版本 / 布局默认）
