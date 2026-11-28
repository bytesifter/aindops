# 迭代需求：rebind-machine-115-entry-address

- 批次：2026.11.28

## 需求清单

- R-1 机器声明面把 `HOST` 切到 `10.126.126.1`，而 `REGISTRY` / `BUILD_HOST` 保持在旧址 `192.168.31.115`（入口地址与服务地址分离的「最小切」）
- R-2 机器侧寻址随 `HOST` 翻转：`/etc/andops/addressing.json` 的 `host` / `base_domain` 与 dnsmasq 泛解析（`*.10.126.126.1.nip.io -> 10.126.126.1`）一致更新，且切换后机器就绪判定无新增红项
- R-3 规范读法：`norms/flow/readiness-standards.md` §B 明确「同一载体、地址可不同」（`HOST` = 外部入口地址，`REGISTRY` / `BUILD_HOST` = 服务地址），使 `and-env-fix` 的语义判定不把最小切判成不自洽
- R-4 机械守卫：`env-ready` C2 的读面测试新增「同载体不同地址 → C2 PASS」用例，锁住「自洽 ≠ 同值」

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 唯一的值变更；不翻则新域名无任何声明源，整个迭代无产出 |
| R-2 | P0 | 清单 fail-closed：声明翻了供给不翻，机器 `check` 与消费方诊断全红，切换不可用 |
| R-3 | P1 | 防回归：不改规范，下一次 `and-env-fix` 可能把 `REGISTRY` 改回新地址并踩 `NO_PROXY` 代理坑；代价是语义层而非当轮可用性 |
| R-4 | P2 | 防回归的机械锁；C2 判据当前只看键存在，用例本身不改变当轮行为 |

## 判据摘要

- R-1：`bash -c '. .dsh/machines/115.env; printf "%s|%s|%s\n" "$HOST" "$REGISTRY" "$BUILD_HOST"'` 输出 `10.126.126.1|192.168.31.115:5000|192.168.31.115`；`git diff` 仅该值 + 注释
- R-2：目标机 `/etc/andops/addressing.json` = `host 10.126.126.1` / `base_domain 10.126.126.1.nip.io`；dnsmasq 含 `listen-address=127.0.0.1,10.126.126.1` 与 `address=/10.126.126.1.nip.io/10.126.126.1`；`checks/check.sh --machine 115 --json` 与切换前基线对比无新增 FAIL
- R-3：该句在 §B 内存在；`python3 skills/_shared/tests/check_norms.py .` errors=0
- R-4：`bash skills/_shared/tests/env-ready-read-face.test.sh` 退出 0，含新用例 PASS 行（`pass=21 fail=0`）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent | `machines/115.env` 的 `HOST` 翻到 `10.126.126.1`（`REGISTRY` / `BUILD_HOST` 保持显式旧址）并重部署，使 Ingress host 变为 `myagent-master.10.126.126.1.nip.io` | 否（服务地址不变，仅入口域名变） | 其自身迭代另行立项（本迭代只做只读交接核对） |
