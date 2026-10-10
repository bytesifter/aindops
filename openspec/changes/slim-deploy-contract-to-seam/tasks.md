# Tasks

## 1. §二 拆机制

- [x] 1.1 `norms/AGENTS-deploy.md` §二 line24 重写：留「入口=被部署分支自带版本 + 自身工作目录取源码 + `[禁止]` 用不同副本」；撤「经 ssh 驱动」「`[禁止]` ssh 回目标机」
- [x] 1.2 新增「缝 / 机制」原则句（§二 或开头）：只约束跨仓缝；到达方式 / 入口内部构建部署不在约束内

## 2. §二 边界归一 + 消歧

- [x] 2.1 删「应用制品归应用侧」独立段；并入「runtime 归入口」行（镜像生产 / 基础镜像预热 / 应用制品清理）
- [x] 2.2 「机器供给」行末补 `[禁止]` 生产或选择性删除**应用制品**
- [x] 2.3 消「制品」：机器域 → 「机器制品缓存」；应用域 → 「应用制品」

## 3. §一 / §六 基线拆前置与 how

- [x] 3.1 §一 尾注删「测试机以 `~/.ssh` 放密钥」（机制）
- [x] 3.2 §六 保留"目标机可被驱动"前置句；「放 `~/.ssh` / 装 git」指向 `and-machine`

## 4. §八 应用制品清理

- [x] 4.1 §八「应用制品清理归应用侧」→「归**入口**（看管 skill 经人工确认驱动）」

## 5. 连带面同步

- [x] 5.1 `skills/_shared/references/safety-redlines.md` §二：应用制品表述、去"应用侧"
- [x] 5.2 `skills/and-qualify/references/verify-standards.md`、`and-admit/references/integration-standards.md`、`and-tidy/references/governance-standards.md`：去"应用侧"话术
- [x] 5.3 同步 `.opencode/skills/**` 副本 + 跑 `check_skill_copy_sync.py`

## 6. 验收

- [x] 6.1 `norms/AGENTS-deploy.md` 全文复核：§二 无 ssh / 无"应用侧" / 无"经执行机驱动"
- [x] 6.2 grep「应用侧」「制品」确认口径统一
