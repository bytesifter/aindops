# 迭代需求：2026.11.20-skill-input-hardening

- 分支：feature/skill-input-hardening
- 批次：2026.11.20

## 需求清单

- R-1 盘点/枚举引擎支持范围过滤（`--only` / `--item` / `--since`）与分片输出（索引落盘 + 摘要 stdout + 按对象读），且无参调用形态逐字节不变。
- R-2 skill「入参」章升级为可复核的结构化表（六列 + 取值闭集 + 引擎绑定可解析），契约守卫由「章存在」升级为「入参被引擎消费」断言。
- R-3 入口 `check --json` 位序无关：标准形态 `check --env <env> --json` 在就绪/未就绪均产出单对象 JSON 读面。
- R-4 同名 Job 句柄存在时入口拒复用（非终态 / 终态未收证 / 探测失败三分支），[禁止] 静默返回旧句柄；同步与异步路径同款生效。
- R-5 执行入口锚点有全 skill 单一权威表（28 行 + 三分法 governance/object/host），悬空指针为零，执行强度达最低线（可指认 + 报告 `entry_fingerprint`）。
- R-6 声明面候选宿主清单收敛为单一权威（`norms/agents-defaults.yaml` 的 `hosts` 段），声明面写点白名单化，分裂处置带三要素（保留哪份/依据/删除命令，[禁止] 自动删除）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 D-24（60 分）；是 R-2 的机械前置（入参无可消费参数则断言空转） |
| R-2 | P1 | 台账 F-117（60 分）；skill 入参不可执行的根因 |
| R-3 | P1 | 台账 F-91（59 分）；标准形态零输出属静默缺陷 |
| R-4 | P1 | 台账 F-60（57 分）；静默复用死 Job 会吞掉整轮验证 |
| R-5 | P1 | 台账 F-107（60 分）；入口合规不可复核，含 host 域破坏性动作风险 |
| R-6 | P1 | 台账 F-39（64 分）；声明面分裂复发会直接 fail-closed 阻断准入 |

## 判据摘要

- R-1：`--only/--item/--since` 闭集校验 + `filter` 记因面；`--output-dir` 落 `inventory.json` + `objects/<type>/<anchor>.json`；无参 + 无过滤时 stdout 与改造前逐字节一致（回归锁用例）。
- R-2：契约守卫 I6a/I6b/I6c 全绿；五类故意改坏夹具（删表/缺列/必填非法/缺席行为非法/绑定悬空）在「改坏 → 红 → 复原 → 绿」实证通过。
- R-3：`deploy/tests/entry-contract.test.sh` 组 (16) 三断言通过（标准形态 JSON / fail 档 reason / 首位形态等价）+ (16-c) 源码形态守卫。
- R-4：组 (17) 断言通过（active 拒复用 且未调用 apply / terminal 指 `test --collect` / absent 正常提交 / 探测失败 fail-closed / 同步路径同款）。
- R-5：契约守卫「入口锚点」0 命中；28 行权威表成员集与 `skills/and-*/` 目录逐一相等；两处悬空指针改指 §一 后悬空项为零。
- R-6：`check_declaration_uniqueness.py` 0 命中；分裂处置输出含「建议保留 / 依据 / rm -rf」三要素且 CLI 不改动任何文件。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|---------|---------|---------------|-----------------|
| 下游项目（经 `and init/update` 分发） | 无行为变更：`skills/`、`norms/agents-defaults.yaml`（新增 `hosts` 段，仅补默认值）、`cli/` 随包更新即生效 | 否 | 无（随分发生效） |
