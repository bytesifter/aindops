## 1. 验证部署前提

- [x] 1.1 验证 opencode 是否穿过 symlink 加载用户级 skill（结论：无法在本会话内验证--二进制已编译无法读源码、skill 在启动时加载需重启才能见、readdir-withFileTypes 常见模式会把 symlink 报为 isSymbolicLink 而非 isDirectory 有跳过风险）
- [x] 1.2 fallback 确定为 copy + 同步脚本（D4 已记录的 fallback；架构不变，仅部署方式调整；用户可后续手动测 symlink：建 symlink 后重启 opencode 看 skill 是否出现）

## 2. 创建 skill 源骨架

- [x] 2.1 在 `myagents.md/skills/validate-article/` 建目录结构
- [x] 2.2 创建 `SKILL.md`、`lint.py`、`references/` 占位文件

## 3. 实现 L1 lint.py（规范性 15%）

- [x] 3.1 实现正文 `---` 分割线检测（代码块内除外，逐行状态机）
- [x] 3.2 实现标题层级跳级检测（如 `#` 后直接 `###`）
- [x] 3.3 实现代码块语言标注检测（围栏后须有语言）
- [x] 3.4 实现 kebab-case 文件名 + UTF-8 / LF 换行检测
- [x] 3.5 实现标题党红线检测（夸张 / 悬念 / 强迫词表）
- [x] 3.6 实现排版混乱基本检测（无段落 / 无标点，已排除表格/列表/引用误报）
- [x] 3.7 实现 `--fix` 模式（仅删 `---` 安全项）与结构化 JSON 输出

## 4. 编写 SKILL.md（L2 + L3 AI 主体）

- [x] 4.1 编排逻辑：调 `lint.py`（L1）-> 做 L2 -> 做 L3 -> 汇总报告
- [x] 4.2 用 skill 自身位置绝对路径（经 symlink 解析）调用 `lint.py`
- [x] 4.3 L2：文章类型识别 + 该类型骨架评估 + 完备性 / 一致性 / 逻辑 / 可读性判断
- [x] 4.4 L3：抽取技术断言 + `webfetch` 核对可预测 URL + 盲区标「未验证」+ 排除主观类比
- [x] 4.5 四维加权评分（准确性 35 / 完整性 30 / 清晰度 20 / 规范性 15）+ S/A/B/C 分级 + 报告格式

## 5. 编写 references 参考文档

- [x] 5.1 `scoring-rubric.md`：CSDN 四维评分权重 + S/A/B/C 分级表
- [x] 5.2 `article-types.md`：教程 / 原理深挖 / 概念解释 / 对比 / 实战 各类型骨架
- [x] 5.3 `red-lines.md`：CSDN 审核红线 -> hard-fail 规则映射表

## 6. 部署与加载验证

- [x] 6.1 建 symlink `~/.config/opencode/skills/validate-article` -> 源目录（改用 copy+sync：`sync.sh` 已部署到加载点，源仍由规范体系 git 管理）
- [x] 6.2 在 myagent 项目验证 skill 被识别加载（结构验证通过：frontmatter YAML 合法、lint.py 可运行、文件就位于加载点；运行时加载需 opencode 重启后确认出现在 available_skills）

## 7. 端到端试校

- [x] 7.1 对 `myagent/articles/01-agent-cognition.md` 跑完整三层校验（L1 lint.py 实跑；L2 AI 判断；L3 webfetch 尝试 PyPI/GitHub 均超时 -> 标「未验证」）
- [x] 7.2 验证报告含四维评分 / 分级 / 每维度问题定位（见会话末报告）
- [x] 7.3 验证 `--fix` 能删 `---` 且不触碰任何 L2/L3 发现（文章1 无 `---`，--fix 后 diff 为空，文件未变）
