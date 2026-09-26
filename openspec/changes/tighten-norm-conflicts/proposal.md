## Why

`audit-norms` 八维度审计暴露规范体系内**同主题多处权威/强度不一**与**边界混入**。这类冲突会让 LLM 读到互相打架的规则,违反 `./AGENTS.md` §六.7「主题单一权威」与 §六.8「规范准入」。其中需人拍板的三处已定案(C1=A、C2=M、C3=要),其余为机械修正。

## What Changes

- **C1 魔法数字单一权威**:以 `./AGENTS-code.md` §二 为唯一规则(非 0/1/-1 字面量 [必须] 命名常量;业务魔法数字另附注释);`./AGENTS-comments.md` §3.4 删除自带规则,改指针引用。
- **C2 模态口径锁定「标记载体」**:`./AGENTS.md` §六.3 明确该规则只约束**标记**(方括号 vs 加粗),不约束未使用标记的普通陈述;据此把用加粗承担模态的写法(如 `**不得超过 300 行**`、`**优先**`)改为方括号标记或去粗。
- **C3 公共 API 注释强度统一**:`./AGENTS-comments.md` §3.1~§3.4 的「应」对齐其章标题「必须写注释的场景」与各语言规范,改为 `[必须]`。
- **#1 加载表去括注**:`./AGENTS-project.md` §1.3「单一项目」行删除复制的层成员括注,只留「程序项目层」;成员清单由 §二 承担。
- **#3 Python 文档字符串范围**:`./AGENTS-python.md` §3.2 概览条与 docstring 小节(公共 + 例外)对齐,消除自相矛盾。
- **#4 §6.2 去项目私货**:删除 `./AGENTS-project.md` §6.2「提交粒度约束」中的项目特定表(mcp/core/logging 域与 `pageindex_local.py`);「硬编码路径」行的未定义工具名 `Config Manager` 改通用表述。
- **#6 格式**:补 `./AGENTS-java.md` §3.2 缺失反引号;去 `./AGENTS-ts.md` §3.2 反引号内多余空格。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更,行为契约不变;按 `./AGENTS.md` §六.9,本变更 `.openspec.yaml` 设 `skip_specs: true`）

## Impact

- 规范文件:`AGENTS.md`、`AGENTS-project.md`、`AGENTS-comments.md`、`AGENTS-code.md`、`AGENTS-python.md`、`AGENTS-java.md`、`AGENTS-ts.md`、`AGENTS-ts-vue.md`、`AGENTS-go.md`、`AGENTS-java-spring-cloud.md`、`AGENTS-feishu.md`
- 不修改 `skills/`、不修改 `.githooks/check-spec-consistency.sh`(C2 取 M 口径,脚本 #11 保持高精度,语义项由 `audit-norms` ⑦ 兜底)
- 不修改主 spec(`skip_specs`);与在飞 change `align-audit-skills-norm-driven`、`refactor-validate-article-norm-driven` 无文件重叠
