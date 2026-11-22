# Tasks

## 1. 产品理念文档

- [x] 1.1 新建 `docs/concepts/product-philosophy/README.md`：含 `真值锚：精确端` 声明行、定位 / 读者 / 不覆盖、四段骨架（结构性矛盾 / 必要形态 / 代价 / 边界）、附录 A 版本线（1.0 → 1.3，带 as-of 与 tag 指针）、附录 B 证据指针；结尾 `最后更新` + `版本`。验证：文件存在；含「真值锚：精确端」与五条不变量；`check_docs.py .` rc=0。
- [x] 1.2 概念文档自检：正文无调查过程叙述、无 SHALL / MUST、无 `---` 分割线、代码块标 `text`；每条历史事实带版本 / tag 指针，观点句标注 ②。验证：`grep` 检查 0 命中；`and-design-audit` 三关通过（收口侧实跑）。

## 2. 文档地图与模型指针

- [x] 2.1 文档更新 `docs/README.md` §2：保留六类行，另加 `| **concepts** | 学习者 | 为什么这样设计 | 概念文档 | [concepts/product-philosophy/README.md](concepts/product-philosophy/README.md) |`；§4 树 `concepts/` 注释改「已建」；§5 状态行由「待建」改「已建」。验证：六类行仍在；concepts 行与文件链接可达；`check_docs.py .` rc=0。
- [x] 2.2 文档更新 `docs/architecture/system-model.md` §10：加一句「版本线如何形成产品理念，见 [`../concepts/product-philosophy/README.md`](../concepts/product-philosophy/README.md)」。验证：§10 含该指针；链接可达。
- [x] 2.3 文档更新 `docs/charter.md` §二：加一句「理念的版本线论证见 [`../concepts/product-philosophy/README.md`](../concepts/product-philosophy/README.md)；本节只给身份断言」。验证：§二 含该指针；断言正文零改动。

## 3. 根 README 身份

- [x] 3.1 文档更新根 `README.md`：H1 改 `# AndOps — 可判定的产研活动闭环`；首段加一句「坐标随认知迁移，判据（规则 / 门 / 证据 / 回收 / 自举）不变」；保留特性 / 仓库内容 / 快速开始 / 导航。验证：H1 与首段句可检索；无「原生 / 驱动」标签；`D:/` 零命中。

## 4. CLI 身份清理

- [x] 4.1 文档更新 `cli/package.json` `description`：去掉「AI 原生产研工具」，改为功能性描述（部署 AGENTS.md 规范入口、and-* skill 命令与 skills 配置到目标环境）。验证：JSON 可解析（`node -e "require('./cli/package.json')"`）；description 无旧标签。
- [x] 4.2 文档更新 `cli/README.md` 首行：去掉「AI 原生产研工具」，改为功能性描述。验证：首行无旧标签；`cli/README` 其余内容零改动。
- [x] 4.3 全仓检索 `AI 原生产研工具`：`cli/` 零命中；`docs/` 与根 README 零命中（文章 / 历史归档除外）。验证：`grep` 结果分类留痕。

## 5. 收口验证

- [x] 5.1 运行 `python skills/_shared/tests/check_docs.py .`、`python skills/_shared/tests/check_norms.py .`、`python -m pytest skills/_shared/tests/test_check_docs.py -q`。验证：三条 rc=0。
- [x] 5.2 版本线事实复核：逐条 `git show <tag>:README.md` / `docs/charter.md` 核对 1.0 / 1.1 / 1.2 的身份与坐标，结论写入验证报告（qualify 产出）。验证：附录 A 每条有 tag 依据。
- [x] 5.3 调 `and-design-audit` 对 `docs/concepts/product-philosophy/README.md` 跑三关。验证：结论落报告；0 条不合规或存量项给去向。

## Workflow follow-up

- 本迭代三件套与证据由 `and-feature-qualify` 收口产出；本 change 不写台账。
- A / B / C 全部落完后，按 A → B → C 顺序一并准出、准入；标题 / 身份若需再裁决，回本 change 更新。
