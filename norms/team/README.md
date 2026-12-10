# 团队规范层（team）

- 定位：**团队约定**层——飞书使用、开发语言规范、写作与文档文风、测试栈约定；层归属与成员见根 `./AGENTS.md` §二（本文件不复制清单）。
- 归属：团队；团队可整份改，项目只能以 `norms/project/` 声明特例。
- 送达：住 AINDops 仓，经项目根 `AGENTS.md` 单源指针送达；[禁止] 复制进项目。
- 与核心层的分工：core 管不可偏离的原则与契约（语言政策、文档类型、测试对象与分层、安全）；团队层只补**约定与偏好**，[禁止] 重定义 core 主题。

## 成员

成员清单以根 `./AGENTS.md` §2.2 为唯一权威（§六.1），本文件不复述；按主题导航见 `./docs/reference/norm-map.md`。

## 维护

- 新增 / 删除团队规范时同改三处：根 `AGENTS.md` §二、本目录、`docs/reference/norm-map.md`（三方对拍由 `skills/_shared/tests/check_norm_map.py` 守护）。
- 模板种子在 `./cli/templates/norms/team/`（`aind init` 只用于目标项目脚手架，[禁止] 把项目侧改动回写种子）。

**最后更新**：2026-12-10
**版本**：3.1
