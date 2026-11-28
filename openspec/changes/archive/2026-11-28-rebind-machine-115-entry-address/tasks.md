# Tasks

## 1. 前置探底（只读，不通即停）

- [x] 1.1 控制通道可达：`ssh -o BatchMode=yes -o ConnectTimeout=10 root@10.126.126.1 true` 与 `root@192.168.31.115 true` 都 rc=0。验证：两条命令输出（`HOST` 同时是机器域 ssh 目标，`ssh.sh:17`；新地址不通则翻 `HOST` 即失去控制通道，必须停在此步）
- [x] 1.2 目标机双地址在位：`ssh root@10.126.126.1 'ip -4 addr show'` 输出同时含 `10.126.126.1` 与 `192.168.31.115`。验证：输出两行 inet
- [x] 1.3 入口面已在监听：`curl -I http://10.126.126.1/` 有 HTTP 响应（404 或 200 均可，证明 ingress-nginx 在 0.0.0.0:80 已覆盖新地址）。验证：响应头首行含 `HTTP/`
- [x] 1.4 公网解析：`nslookup myagent-master.10.126.126.1.nip.io` → `10.126.126.1`。验证：输出含该地址（解析属 advisory，失败则记因但不阻断本 change 的声明面工作）
- [x] 1.5 基线取证：`bash skills/and-machine-provision/scripts/checks/check.sh --machine 115 --json` 记录现状基线（清单与旧 `HOST` 一致：「外部入口泛解析」PASS）；既有红项 3 条 = DNS 瞬时不可解析（复测已恢复）/ registry-ui :5001 不可达 / buildkit GC 10.29GB>10GB，均非本 change 引入，切换后不得新增。验证：JSON 中「外部入口泛解析」「k8s节点」「registry」均 PASS，红项逐条留档

## 2. 声明面

- [x] 2.1 `.dsh/machines/115.env`：`HOST` `192.168.31.115` → `10.126.126.1`；同处加注释说明"`HOST`=外部入口地址；`REGISTRY`/`BUILD_HOST`=服务地址，暂留旧址（本 change 的最小切）"。验证：`bash -c '. .dsh/machines/115.env; printf "%s|%s|%s\n" "$HOST" "$REGISTRY" "$BUILD_HOST"'` 输出 `10.126.126.1|192.168.31.115:5000|192.168.31.115`，且 `git diff -- .dsh/machines/115.env` 只含该值与注释两处
- [x] 2.2 `.dsh/machines/active` 保持 `101` 不动。验证：`git diff -- .dsh/machines/active` 为空，且机器域命令一律显式 `--machine 115`

## 3. 规范读法（判据权威）

- [x] 3.1 `norms/flow/readiness-standards.md` §B「机器键 [必须] 自洽」后补读法：同一载体即可，`HOST` 是外部入口地址、`REGISTRY` / `BUILD_HOST` 是服务地址，地址可以不同。验证：该句在 §B 内存在，且 `python3 skills/_shared/tests/check_norms.py .` 退出码 0（无 error）
- [x] 3.2 确认无正文副本需同步：三个 skill 的 `references/readiness-standards.md` 是指针文件（只保留调用差异，[禁止] 复述正文）。验证：`git diff --stat` 不含任何 `skills/*/references/readiness-standards.md`

## 4. 机械守卫（测试）

- [x] 4.1 `skills/_shared/tests/env-ready-read-face.test.sh` 新增一例：机器面 `HOST=10.0.0.5` + `REGISTRY` / `BUILD_HOST` 指向另一地址 → C2 `"status":"PASS"`（锁"自洽 ≠ 同值"）。验证：`bash skills/_shared/tests/env-ready-read-face.test.sh` 退出码 0，输出含该新用例的 PASS 行
- [x] 4.2 `bash -n skills/_shared/tests/env-ready-read-face.test.sh` 语法通过。验证：rc=0

## 5. 机器侧供给（写动作；非破坏，无闸门）

- [x] 5.1 `bash skills/and-machine-provision/scripts/machine.sh provision --machine 115 --only ensure-addressing --plan`：计划应只含 `ensure-network` → `ensure-addressing` 两单元，无 `ensure-k8s`（risk=env）。验证：输出含「供给范围（--only，含 pre 闭包）」且单元清单与上述一致
- [x] 5.2 去掉 `--plan` 执行同一命令。验证：rc=0，输出含「外部入口泛解析就绪：*.10.126.126.1.nip.io -> 10.126.126.1」
- [x] 5.3 目标机侧取证：`ssh root@10.126.126.1 'cat /etc/andops/addressing.json; cat /etc/dnsmasq.d/99-andops-addressing.conf'`。验证：清单 `host=10.126.126.1` / `base_domain=10.126.126.1.nip.io`；conf 含 `listen-address=127.0.0.1,10.126.126.1` 与 `address=/10.126.126.1.nip.io/10.126.126.1`
- [x] 5.4 切换后就绪：`bash skills/and-machine-provision/scripts/checks/check.sh --machine 115 --json` 与 1.5 基线逐项对比**无新增 FAIL**。验证：JSON 中「外部入口泛解析」PASS（新域名）、`k8s节点` PASS（1 Ready）、`registry` PASS；既有红项（DNS / registry-ui / GC）与基线一致——证明没动 k8s 也没坏

## 6. 跨仓核对（只读，不写对仓）

- [x] 6.1 核 myagent 仓的机器声明：`REGISTRY` / `BUILD_HOST` 必须是显式值（非 `HOST` 兜底回落），否则翻 `HOST` 会把 registry 地址一起漂走。验证：对仓 `grep -E '^(REGISTRY|BUILD_HOST)=' machines/<active>.env` 两行均有值；缺则先补显式再翻（实测 `D:\code\myagent`：active=115，`REGISTRY=192.168.31.115:5000` / `BUILD_HOST=192.168.31.115` 均显式，最小切成立）

## 7. 集成核对（仅跨组整体面）

- [x] 7.1 改动面核对：`git diff --stat` 只含 `.dsh/machines/115.env`、`norms/flow/readiness-standards.md`、`skills/_shared/tests/env-ready-read-face.test.sh` 与本 change 工件。验证：逐项对照，无其他文件
- [x] 7.2 回滚路径演练（只读推演）：确认回滚 = `HOST` 改回 `192.168.31.115` + 再跑一次 `--only ensure-addressing`，且过程中**无 k8s 动作**；对仓侧的 Ingress host 回退归对仓迭代。验证：步骤清单与 design「Migration Plan」逐条一致

## Workflow follow-up

- 本 change 经 `and-feature-qualify` 准出（目标机 test 环境部署、分层测试与证据），再由 `and-feature-admit` 准入合并归档。
- 对仓（myagent）切换属其自身迭代，**不在本 change 范围**：其 `machines/115.env` 翻 `HOST=10.126.126.1`（`REGISTRY` / `BUILD_HOST` 保持显式旧值）→ 重跑其入口部署 → 验 `myagent-master.10.126.126.1.nip.io` 可达、旧域名落 default backend。机器侧已就绪（清单 / 泛解析已翻），对仓翻动后即通。
- 对仓 `and-env-diagnose` 在本 change 合并前会红（机器清单 `host=10.126.126.1` ≠ 其机器面 `HOST=192.168.31.115`），属 fail-closed 可见性；对仓翻完即转绿。
- 收口时若"撤旧地址（k8s 重绑 + registry 迁移）"确认要推进，经 `and-workitem-register`（master 侧）登记为需求类条目并另立 change。
