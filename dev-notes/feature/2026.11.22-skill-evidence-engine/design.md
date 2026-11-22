# 迭代技术方案：skill-evidence-engine

- 分支：feature/skill-evidence-engine
- 批次：2026.11.22

## 背景与约束

- 门禁判定器（`skills/_shared/worktree_merge_check.py`）与证据契约（`evidence-contract.md`）是跨 skill 的机械面唯一权威，不能各自实现一份判据。
- 台账写入口 `skills/_shared/scripts/ledger/ledger.py` 是单写者通道，两本 md 为只读投影。
- 本迭代自身是 gate-changing change：所有改动触碰门禁规则文件集，必须先落 bootstrap 通道才能准出。
- 目标机 101 正常（`kubectl get nodes` Ready 27d、registry 200、base clone 在位）；入口动词须在目标机工作树内执行，本机不具 kubectl。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | 指纹口径用规范化哈希 `sha256({algo, sorted(excludes)})[:12]` 落证据 | 改口径自动变 scheme，不依赖人记得升版本常量 | 手写 `scheme_version` 常量——历史上正是「忘改常量」造成漂移 |
| D2 | 证据比较四态 `comparable / incomparable / missing / stale` | 把「没跑」与「跑了但口径不同」分开，事后可复核 | 维持等值比较——不可比被压成「过期」 |
| D3 | bootstrap 四步（分支判一次 → 双指纹留痕 → master 复核 → 归档失效） | 自指无法在单次判定内解开，只能先试跑后复核 | 全局跳过门禁开关——不可审计 |
| D4 | 判定器自校验只校自身文件，且仅同仓库时校验 | 判决面风险只在判定器自身；跨仓 / 非 git fail-open 避免噪声 | 全仓校验——拖慢且制造误红 |
| D5 | C 表闭集、报告体例、runs 集合三处挂准出前置（第 9/10/11 门） | checker 能力已在，缺的只是「挂到闸门」 | 只在 skill 文本提醒——历史已证明被跳过 |
| D6 | 台账 `commit_event` 内先渲染再提交，失败同退 | 把「写事件」与「投影一致」绑成一次事务边界 | 每个写 mode 自己调 render——接口泄漏、必有人忘 |
| D7 | 携带集按 change 目录存在性过滤，phantom 单列不参与 verdict | change 身份的真实载体是目录，不是分支名 | 分支名一律不采用——会漏掉「分支名 = change 名」的常规场景 |
| D8 | 副本写入 `copyfile + utime(now)`，不继承源 mtime | git 按 mtime 判改动，继承即静默不可见 | 保留 mtime + `git update-index --again`——依赖人记得第二条命令 |

## 关键取舍

- **口径可观测 vs 历史证据成本**：新增口径字段后历史证据一律判 `missing`，接受一次重取证代价，换取「不可比」可区分。
- **断表断言 vs 存量台账**：断言上线前先实扫两本台账（当前无断表），否则历史断表会立刻红。
- **phantom 分离 vs 保守从严**：`phantom` 不参与 verdict，但零真实集仍判 `undecidable`，「空集恒真」的守卫没有放松。
- **执行位错位教训**：本机跑 `deploy.sh check` 得到的「kubectl 不可用」是执行侧判据，不是目标机故障；报告须记执行位。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
