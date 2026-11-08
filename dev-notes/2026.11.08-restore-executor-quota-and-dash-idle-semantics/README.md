# 迭代：restore-executor-quota-and-dash-idle-semantics（执行器限额恢复与看板空白语义显式化）

一次迭代收口两事：机 101（ubuntu26-101）执行器算力限额恢复（`buildkit-exec-cpu-quota.service` FAILED、`cpu.max` 缺失，纯部署漂移修复）+ Grafana 看板空白语义显式化（确定性面板 `absent()*0` 兜底线与 sentinel，NaN 边界面板标题/描述承载），并以构建点亮与空闲窗口实测闭环验证。

三件套与证据：

- 需求：[requirements.md](requirements.md)（R-1 至 R-5）
- 技术方案：[design.md](design.md)（D1 至 D5）
- 测试计划：[test-plan.md](test-plan.md)（unit 激活；systest / e2e 显式豁免）
- 迭代证据：[test-reports/](test-reports/)（修前修后对照 + Prometheus 直查 + 空闲窗口实测）
- 落地层产物：[openspec/changes/restore-executor-quota-and-dash-idle-semantics/](../../openspec/changes/restore-executor-quota-and-dash-idle-semantics/)（proposal / design / tasks，12/12 完成）

**分支**：feature/restore-executor-quota-and-dash-idle-semantics
**批次**：2026.11.08
