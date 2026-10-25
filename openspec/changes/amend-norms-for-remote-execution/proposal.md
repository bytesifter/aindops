# Proposal

## Why

团队开发政策已拍板：执行机（编排侧开发机）只跑 agent，项目工具链与一切测试执行落目标机，未来开发模式全部远端；流程顺序为**先测试、后构建**，测试路径零镜像构建。现行规范仍携带开发机时代的假设，与新政策直接冲突：`AGENTS-test.md` §1.4 承诺"开发时即时、零环境前置"（开发机无工具链后不成立）；`AGENTS-deploy.md` §三 要求"`--layer unit` 不依赖环境"（而 ns 内 Job 是既定执行载体）；且"执行机要不要装项目工具链"在规范体系中处于无约束状态，工作流可能静默依赖本地工具链。

## What Changes

- `norms/AGENTS-test.md` §1.4 改写：保留单元层实体（协作者全部用替身、被测代码不得触达真实中间件）；退役"开发时即时、零环境前置"两个执行位置承诺；执行载体由项目 topology 声明，[禁止] 以执行载体回填层定义（与 §1.2 一致）。
- `norms/AGENTS-test.md` §4.3 条件化"测试镜像 ≠ 生产镜像"：测试路径零镜像构建后，"跑单元测试的镜像"这一前提蒸发，改为"若以镜像承载测试，[禁止] 与生产镜像混同"；"单元测试先于构建生产镜像、失败即停"不变量原样保留。
- `norms/AGENTS-deploy.md` §三 `test` 动词条款改写："`--layer unit` 不依赖环境"改为"[禁止] 依赖被测应用与外部中间件的运行态"（无需应用已部署、无需真实 DB/Redis 可达）；执行载体不限定，ns 内 Job 合规。
- `norms/AGENTS-deploy.md` 新增**执行机基线**：执行机保持薄基线（git + POSIX shell + 目标机凭据）；[禁止] 安装或依赖项目工具链（语言运行时、包管理器、kubectl 等）；[禁止] 任何工作流步骤依赖执行机项目工具链；项目工具链只存在于目标机。
- 根 `AGENTS.md`：按 §六.8 Q2（违反代价高、需硬保证），薄执行机禁止摘一句进路由表，细则指针到 `./norms/AGENTS-deploy.md`。

被放弃的旧属性（显式认账）：单元层不再承诺"不等待目标机即可执行"；目标机不可达时单元证据只能记 `not_executed`。该属性的就绪三态承接由后续 change（`add-deploy-domain`）实现。

## Capabilities

### New Capabilities

无。本 change 为规范文本改写，不引入系统行为。

### Modified Capabilities

无。规范内容（`AGENTS-*.md`）变更按体系元规则 §六.9 走 `skip_specs`，不建行为 spec；`.openspec.yaml` 已声明 `skip_specs: true`。

## Impact

- 受影响文件：`norms/AGENTS-test.md`（§1.4、§4.3，版本号递增）、`norms/AGENTS-deploy.md`（§三 + 新增执行机基线节，版本号递增）、根 `AGENTS.md`（摘要句）。
- 一致性校验：`check_norms.py`（`skills/_shared/tests/`）须 errors=0；模态标记只用 `[必须]` / `[禁止]` / `[推荐]`；全文简体中文。
- 下游依赖：本 change 先于 `add-deploy-domain`（andops 部署域落地依赖"执行机基线"生效）；myagent 仓的测试 topology 改造 change 依赖本 change 合并（其现状 ns Job 实现由 §三 改写合法化）。
- 不改任何 skill、代码、`agents-defaults.yaml`。
