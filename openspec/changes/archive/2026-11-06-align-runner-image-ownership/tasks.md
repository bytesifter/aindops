# Tasks

## 1. 规范层归属补丁（`norms/AGENTS-deploy.md`）

- [x] 1.1 §十 机器半枚举补入「测试执行载体（runner）镜像」：在 `[必须] **归属**` 一句的「机器半」括注里，与 runtime / k8s 组件 / CRI 沙箱 / 构建器并列；**应用半**括注（应用镜像 / base 镜像 / 部署清单）保持原样不动。验证：`Select-String -Path norms/AGENTS-deploy.md -Pattern '测试执行载体'` 命中该行；该段仍只有「机器半 / 应用半」两项划分，且「两侧从同一机器镜像源派生，[禁止] 各自硬编码镜像源」这半句未被切断。
- [x] 1.2 §八 清理归属补一句平台件口径并带指针：在「应用制品（基础镜像 / 应用镜像）的清理归入口」一条之下新增一条 `[必须]`，写明平台件（runner 镜像等）不属应用制品清理口径，**同一句内**写相对路径 `../skills/and-machine-manage/references/machine-standards.md` 与锚 `§4.14`。验证：`§4.14` 与该路径出现在同一句（句界为「。」，`check_norms.py` 的锚归属按「同句最近 .md 引用」解析）；`python skills/_shared/tests/check_norms.py . --format text` 无 `norm-anchor-resolves` 报错。
- [x] 1.3 §二.2 登记跨域**资产依赖**：新增一条 `[必须]`，主语写「入口的测试 Job 依赖机器域已供给的平台件（runner 镜像等）」，并写清三件事——该依赖为**只读消费**、缺失时处置归机器域（指 `ensure-runner-images`）、入口只报「不就绪」且[禁止]由入口驱动机器域写动作。验证：通读 §二.2 确认新条与既有「跨域[禁止] 传递写指令」「机器域可输出只读观测」两条不重复、不削弱；`Select-String -Path norms/AGENTS-deploy.md -Pattern 'ensure-runner-images'` 命中。
- [x] 1.4 §十 / §八 / §二.2 落地后同批升级该文件尾部元数据：`最后更新` 改为改动当日、`版本` 4.1 → 4.2。验证：`Get-Content norms/AGENTS-deploy.md -Tail 4` 显示新日期与 4.2；`check_norms.py` 的 `norm-metadata` 维度对该文件零 finding。

## 2. 术语层三词条（`norms/AGENTS-glossary.md`）

- [x] 2.1 新增词条「平台件」：类型列取既有「概念」，一句话辨识写「平台服务层中非服务类的资产（如测试执行载体镜像），随机器生命周期存续、不进任何项目镜像清单」，权威指针列给 `./norms/AGENTS-deploy.md` §十 + `../skills/and-machine-manage/references/machine-standards.md` §4.14。验证：该行内每个 `§锚` 在其**之前最近**的 `.md` 引用中可解析（`check_norms.py` 的 `norm-anchor-resolves` 对该行零 finding）；语句为指针式、不含规则正文复述。
- [x] 2.2 新增词条「应用 base 镜像」：一句话辨识写它是**应用半**、由入口预热、随分支 / 环境回收、进镜像清单，与「平台件」形成对照，权威指针指 `./norms/AGENTS-deploy.md` §十。验证：同行无第二个 `.md` 引用抢在锚之前（否则锚会绑定到错误的文件）；`check_norms.py` 零 finding。
- [x] 2.3 新增词条「测试执行载体（runner）」：一句话辨识写它是测试 Job 的执行环境原型所对应的镜像，`carrier` 取值 `shared-runner` 指向它，权威指针指 `./norms/AGENTS-deploy.md` §10.1 + §十。验证：两个锚各自可解析；词条不重述 `carrier` 取值闭集（正文权威在 §10.1）。
- [x] 2.4 三词条落地后同批升级该文件尾部元数据：`最后更新` 改为改动当日、`版本` 0.9 → 0.10。验证：`Get-Content norms/AGENTS-glossary.md -Tail 4` 显示新日期与 0.10；`check_norms.py` 的 `norm-metadata` 零 finding。

## 3. 集成校验

- [x] 3.1 全量跑规范一致性检查器（含 skill 侧三检查）：`python skills/_shared/tests/check_norms.py . --format text` 退出码 0、`errors=0 warnings=0`；并 `python skills/_shared/tests/check_skill_contracts.py` 仍零命中（确认本次只改 `norms/`、未波及 skill 契约）。
- [x] 3.2 按 `and-norm-audit` 八维度复核本次改动，重点三项——**内部一致性**（§八 / §十 / §二.2 / glossary 四处对 runner 的定性与回收口径是否仍存在强度不一的说法）、**交叉引用**（新增指针的文件与锚可达）、**边界与重复**（§八 是否越界复述了 §4.14 的规则正文）。验证：产出逐维度结论，三项均无问题方可勾选。**2026-11-05 复审结论**：首跑因「基础镜像 / base 镜像」同概念异写判 ④ 内部一致性 `待确认`（语义·存疑），经 `unify-base-image-naming` 统一词面并将旧写法入 `norms/retired-names.yaml` 台账后复跑，八维度全部 `通过`（④：norms 内「基础镜像」为唯一写法；③：glossary 词条仅换词面、仍指针式；②⑦：`check_norms.py` errors=0 warnings=0）。
- [x] 3.3 文档影响核对：核对 `README.md` §「测试执行载体（共享 runner 镜像 Job）」（已用「测试基础设施平台件」措辞）、`deploy/project.yaml` 的 `carrier` 注释、`deploy/deploy.sh` 的 runner 缺失报错文案，确认与新增术语不冲突。验证：三处措辞与新术语一致；若有不一致，记录为入口侧后续案，**不在本次改代码**（本次只交付规范与术语）。
- [x] 3.4 变更-文档映射核对：按 `norms/AGENTS-docs.md` 的映射规则确认除上述两篇规范外无其他文档承载本次结论（如 `dev-notes/` 中的历史记录属存档、不回填）。验证：给出核查清单与结论，勾选即表示「无需再改文档」。

## Workflow follow-up

- 本 change 的合并与归档归 `and-feature-admit`；`add-runner-go-image` 是另一条 feature 分支，按各自分支生命周期独立收口。
- 归档后核对 `openspec/changes/archive/` 下留有本 change 的 proposal / design / tasks。
