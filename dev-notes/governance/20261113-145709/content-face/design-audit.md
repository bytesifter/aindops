# 内容面审计 —— 设计文档体系（and-design-audit）

- 审计时刻：2026-11-13（准入收口 20261113-145709）
- 对象：`D:\code\andops`（master，含已合并的 define-andops-2x）
- 执行：子代理按 `and-design-audit` skill 只读执行（项目类型判定 → 模型抽取 → 三关）；本文件为结论存档
- 确定性替代证据：`check_docs.py` exit 0（6 类文档行 / 31 篇元数据 / 相对链接 / 旧 taxonomy）；只读格式扫描 0 违规

## 结论

不通过（适用，非 N/A）：4 项不合规 + 1 项需人工确认归属 + 1 项准入材料口径问题。

判定要点：项目类型为程序项目·多项目仓库（根无 `.pd-*`，`cli/package.json` 在子目录）；`docs/` 实测落在细化链三个落点（charter / architecture / technical），`architecture/system-model.md` 被 change design 引为决策源；`openspec/config.yaml` 的「参照系」讲的是 docs 与 norms 权威分工，不排除 AGENTS-docs 的落点/格式义务。

## 发现清单

| # | 关 | 文档 | 判断 | 依据 | 现状 |
|---|---|---|---|---|---|
| F-1 | 内容 | `docs/user-guide/windows-nginx-frontdoor.md` | 不合规 | AGENTS-docs §1.4 环境无关 | 含内网地址 / 主机名 / 个人绝对路径 / 真实日志行 |
| F-2 | 结构 | `docs/technical/*` 5 篇 | 不合规 | AGENTS-docs §1.7 + AGENTS-project §6.3 | 平铺单文件，无 `<topic>/` + README 总览 |
| F-3 | 结构/位置 | `docs/architecture/` | 不合规 | AGENTS-docs §1.2 + §2.3 | 缺「数据」类文档；lines/、contracts/ 未声明枚举归属 |
| F-4 | 内容 | `docs/architecture/README.md`、`docs/README.md` | 不合规（未对齐） | docs/README §5 + AGENTS-docs §1.8 | README 树列缺失页（contracts/safety.md、verification.md）；lines 状态标「待建」而实建；deployment/technology 标「1.x」而自标 2.0 |
| F-5 | — | `docs/reference/` | 需人工确认归属 | AGENTS-docs §1.2 未定义 reference 类型 | mode-matrix / report-schemas 的落点需人裁定 |
| F-6 | 材料 | 迭代侧 `test-reports/design-audit.md` | 口径不合规 | skill 判定链 | 以「docs 是参照系」判 N/A，且把 F-14（内容面路由缺两审计）误作先例；准入侧已复核为「适用·不通过」 |

## 已通过项（可直接引用）

根 4 项必备文件齐；`docs/`、`docs/getting-started/` 必建已满足；`user-guide/` 有文档；`docs/charter.md` 在位；5 篇技术方案均引上游架构；docs 元数据 31 篇全齐；格式零违规。
