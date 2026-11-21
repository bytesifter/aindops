# 迭代测试计划：split-ring-planning-two-parts

- 批次：2026.11.21

## 覆盖取舍

- 改动全部为顶层规划层文档（根 README + docs/ 下 5 文件），无程序面、无部署面、无被测单位声明变化（`deploy/project.yaml` 的 `test_units` 未触碰）。
- 按「验证成本 x 风险」：文档型改动的正确性由确定性自检承载（任务 5.1 的六文件纪律自检：页脚 / 链接 / 术语 / 语言 / 改动面），不产生测试层义务。
- 覆盖映射：R-1 → system-model §2/§3 检索与一致性；R-2 → skill-map §6 / §4 / 计数；R-3 → charter 缺行与 backlog 已交付索引对账；R-4 → loops 现状句与契约正文 diff；R-5 → 地图与根 README 表述；R-6 → 全量纪律自检（五组任务的验证项汇总，见 tasks.md 各任务验证列）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "本轮改动纯规划文档（根 README / docs/），未触及被测单位（deploy/project.yaml test_units 未变）与任何脚本 / 引擎，无单元可断言对象"
  - layer: systest
    stance: not_needed
    reason: "无系统内服务行为变化，docs 为静态文档无交互面"
  - layer: e2e
    stance: not_needed
    reason: "无部署面与运行时产物变化（deploy/ 零改动、空镜像清单），环境承载场景无变化"
```

## 通过标准

- unit / systest / e2e：表态确认后按最终 stance 落定；`not_needed` 层以「显式豁免、无证据义务」为通过口径。
- 纪律自检（任务 5.1）：六文件页脚 = 2026-11-21 / 1.3.0；`git diff` 中 SHALL / MUST 0 命中；`git status` 改动面 = 6 授权文件 + tasks.md；docs/README 链接可达。

**最后更新**：2026-11-21
**版本**：0.1
