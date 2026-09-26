## 1. C1 魔法数字单一权威

- [x] 1.1 改 `AGENTS-comments.md` §3.4:删除「应定义为命名常量,或添加注释说明数字含义」规则,改为指针「魔法数字处置见 `./AGENTS-code.md` §二」;读回确认 §3.4 不再含独立规则
- [x] 1.2 核对 `AGENTS-code.md` §二 未被改动、仍为唯一权威;grep 确认「非 0/1/-1」表述仅存于 `AGENTS-code.md`

## 2. C2 模态口径(§六.3 界定 + 改 12 处加粗)

- [x] 2.1 改 `AGENTS.md` §六.3:补界定句「本条约束**标记载体**……未使用标记的普通陈述不属本条范围」;读回确认
- [x] 2.2 改 `AGENTS-feishu.md:12,13` 加粗模态 → `[必须]`;读回确认两行不再以加粗承担模态
- [x] 2.3 改 `AGENTS-go.md:90,120` `**优先**` → `[推荐]`;读回确认
- [x] 2.4 改 `AGENTS-java.md:145` `**优先**` → `[推荐]`;读回确认
- [x] 2.5 改 `AGENTS-java-spring-cloud.md:42` `**至少**` → `[必须]`、`:93` `**优先**` → `[推荐]`、`:240` `**只做**` 去粗(该行已有 `[禁止]`);读回确认
- [x] 2.6 改 `AGENTS-ts-vue.md:114` → `[禁止]`(超 300 行)、`:185` → `[禁止]`(超 200 行)、`:223` `**默认使用 scoped**` → `[必须]`;读回确认
- [x] 2.7 改 `AGENTS-ts.md:122` `**优先使用 interface**` → `[推荐]`;读回确认
- [x] 2.8 复核 6 处描述性加粗标签保留未动:`AGENTS-ts.md:225,233,291`、`AGENTS-language.md:5,187`、`AGENTS.md:66-68`

## 3. C3 公共 API 注释强度

- [x] 3.1 改 `AGENTS-comments.md` §3.1 / §3.2 / §3.3 的「应」→ `[必须]`(对齐 §三 章标题与语言规范);读回确认三节不再用「应」;§二 的「应」保持不动

## 4. #1 加载表去括注

- [x] 4.1 删 `AGENTS-project.md` §1.3「单一项目」行的括注「(对应语言规范 + 注释规范 + 文档规范)」,只留「程序项目层」;读回确认

## 5. #3 Python 文档字符串范围

- [x] 5.1 改 `AGENTS-python.md:48` 概览条为「公共 API [必须] 包含文档字符串(范围与例外见下方 docstring 小节)」;对照 `:66`/`:97` 确认不再自相矛盾

## 6. #4 §6.2 去项目私货

- [x] 6.1 删 `AGENTS-project.md` §6.2「提交粒度约束」的关注域表(mcp/core/logging/config/docs)与 `pageindex_local.py` 示例,保留通用原则句;读回确认
- [x] 6.2 改 `AGENTS-project.md:234`「Config Manager」为通用表述「项目配置模块」;读回确认

## 7. #6 格式

- [x] 7.1 补 `AGENTS-java.md:84` 缺失反引号、去 `AGENTS-ts.md:66` 反引号内空格;读回确认

## 8. 验证

- [x] 8.1 运行 `bash .githooks/check-spec-consistency.sh`,确认输出 `OK: 规范自一致性校验通过`
- [x] 8.2 运行 `bash .githooks/test-check-spec-consistency.sh`,确认全部用例通过(0 失败)
- [x] 8.3 grep 复核:C2 目标 12 处加粗模态已消失、6 处标签保留;`AGENTS.md` §六.3 界定句存在;`AGENTS-comments.md` §3.4 为指针且 §3.1~3.3 为 `[必须]`
