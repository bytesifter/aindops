# 迭代技术方案：wire-session-ops

```markdown
# 迭代技术方案：wire-session-ops

- 分支：feature/wire-session-ops
- 批次：2026.11.16

## 背景与约束

- 上一迭代（2026.11.15-unify-lifecycle-object-list）把 DSH 会话归档定义为「host UI（人执行）」，并明确「不做 DSH 自动归档 adapter（宿主无 agent 通道）」；本迭代的前提变了——`@bytesifter/dsh-session-ops@0.1.0` 已提供模型可调用的 `list_sessions` / `archive_session` / `delete_session`。
- 插件只装在 desktop profile：headless 与未装插件的目标项目没有该能力，技能文本必须保留回退分支，不能把插件变成硬依赖或项目声明面要求。
- `openspec/` 不设 specs（根 AGENTS.md §六.9）：行为权威在 `skills/_shared/references/`，本迭代只改契约、skill 标准、报告模板与文档投影。
- `check_lifecycle_object_list.py` 解析 A/B 表要求 B 行 10 列、动作 id 闭包；`check_skill_copy_sync.py` 校验 `skills/` → `.dsh/skills` 镜像。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 能力以「当前会话实际可用工具」为准，缺失回退宿主 UI | 插件是 profile 装配事实，不是项目属性；headless 无插件 | 写进 `andops.yaml` 声明（否决：项目声明面管部署域，不管宿主插件） |
| D2 | 归档 owner 扩到 admit + tidy，动作仍是 `archive-session` | tidy 每轮盘点闲置会话，归档可恢复、能消掉无人消费清单 | 保持 admit only（否决：D-07 的清单空转不解决） |
| D3 | 删除只在 discard，新增 `delete-session`（requires `archive-session`） | 删除不可逆；把「先归档」写进契约闭包，后人不改丢 | 复用通用 `delete` 动作（否决：前置只留在散文里，重演 D-07 根因） |
| D4 | tidy 只归档、不删除 | 会话日志是工作过程唯一考古证据；删除收益小于损失 | tidy 归档后自动删（否决：无归档时间戳，无法定义安全保留期） |
| D5 | cleanup 四态如实入报告，不当作工作树已删证据 | 归档触发的检出清理是异步、可保留的 | 用 cleanup 结果替代工作树删除（否决：误报回收完成） |
| D6 | §六.4 改为「host 对象只能经宿主工具通道 archive / delete」 | 工具是宿主受控入口（校验 id / 前置 / 路径 / 登记），直删文件才是绕过 | 保留「只能 archive / handoff」（否决：discard 删除在契约里非法） |

## 关键取舍

- 选择「tidy 只归档」放弃「自动回收磁盘」：已归档会话仍占磁盘，但换来不可逆删除只发生在逐对象授权之后。
- 选择「能力探测 + 回退」放弃「单一强契约」：无插件环境行为退化到 host-ui，需要运行时判断；换来技能可在任意 profile 安全执行。
- 选择「显式 `delete-session` 动作」放弃「复用通用 delete」：多一行 B 表，换来 `requires=archive-session` 可被 checker 看见。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无（插件缺失回退宿主 UI；目标项目声明面与部署面不变） | 否 | 无 |
```
