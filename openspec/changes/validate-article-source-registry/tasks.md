# Tasks

## 1. 前置：spec 同步顺序协调

- [x] 1.1 确认 `refactor-validate-article-norm-driven` 的 spec delta 同步/归档顺序，先落地其 delta（sync 到主 spec 或先归档）再处理本 change 的 delta；验证：主 spec 已含「规范定位与抽取」需求、已移除「自包含语言策略」需求

## 2. 源注册表 sources.yaml

- [x] 2.1 在 `skills/validate-article/` 新增 `sources.yaml`，seed `norm`（type: local）与 `csdn`、`csdn-rules`、`juejin`（type: url，附已验证 URL）；验证：YAML 语法可解析，且 `sync.sh` 部署后随 skill 拷贝到目标目录
- [x] 2.2 实测三组 URL 的 webfetch 可抓性（CSDN 标注标准、CSDN 创作规范、掘金小册规范节）；掘金若被反爬拦截则暂不注册并在 `sources.yaml` 留注释说明原因；验证：每个已注册的 url 源至少抓取一次返回可解析文本

## 3. SKILL.md 多源工作流重写

- [x] 3.1 重写 frontmatter description 与 Step 0：源选择（读 `sources.yaml`，默认 norm，`--sources <names>` / `--sources all`）；验证：description 与 Step 0 不再出现硬编码的 CSDN 权重（35/30/20/15）或分级（S/A/B/C）
- [x] 3.2 重写 Step 1：URL 源 webfetch 文本落缓存目录临时文件后走现有 `cache.py get/put` 同一管线；规则集 schema_version 升至 2，新增 `source` 与可选 `scoring`（dimensions/grades/deductions）字段；验证：schema 示例文档更新，且 `engine.py` 可消费新规则集
- [x] 3.3 重写 Step 5：独立报告模板（每源一份，标注源名/来源版本/抓取时间；仅在规则集含 `scoring` 元数据时打分，分级含义按源定义）；验证：报告模板不再有强制「总分/分级」项，且默认模式无外部评分
- [x] 3.4 按新工作流冒烟测试：默认 norm 单源运行一次；验证：输出为 findings 报告且不含分数与等级

## 4. references 收敛

- [x] 4.1 删除 `skills/validate-article/references/scoring-rubric.md`；验证：对 skill 目录 grep 无残留 CSDN 权重/分级常量（35%、S/A/B/C、扣分建议）
- [x] 4.2 瘦身 `skills/validate-article/references/red-lines.md` 为「红线映射机制」：红线清单来自适用源（本地规范默认取 `AGENTS-article.md §3.7`，外部源取源文本），命中 → hard-fail（按源语义为不可发布/一票否决），删除「降级 C」表述与内嵌红线清单；验证：文件不再列举具体红线类别、不包含分级字眼

## 5. 规范联动

- [x] 5.1 更新 `AGENTS-article.md` §一：删除「评分权重与分级属校验器自身的评分透镜」表述，改为「校验器默认依本地规范校验，可选按配置的外部平台标准独立评审」；验证：该文件不再出现「评分权重与分级属校验器」表述

## 6. spec 落地

- [x] 6.1 直接编辑主 spec `openspec/specs/validate-article/spec.md` 的 Purpose：改为「默认依本地规范校验，可选按配置注册的外部平台标准独立评审打分」；验证：Purpose 不再以 CSDN 官方体系为唯一对照
- [x] 6.2 应用本 change 的 spec delta（ADDED 源注册与选择/外部源评审打分；MODIFIED 三层校验完整执行/L1 格式合规检查；REMOVED 四维加权评分与分级）；验证：`openspec validate` 通过

## 7. 集成验证

- [x] 7.1 端到端验证四种行为：默认模式报告无外部评分；`--sources csdn` 报告含按源权重得分并标注源名/来源版本；`--sources all` 输出 N 份独立报告且不混合分数；人为使某 URL 源抓取失败时该源报告降级标注、其余源正常输出；验证：一次全平台审计运行覆盖以上全部行为
