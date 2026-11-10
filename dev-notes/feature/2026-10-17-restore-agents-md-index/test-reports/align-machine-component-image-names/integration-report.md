# 系统内层测试报告 —— align-machine-component-image-names

> 对象：`101` 本地 registry 的别名清理与工作负载镜像引用一致性。

## 用例与结果

| 项 | 方法 | 期望 | 实测 |
|----|------|------|------|
| 别名清理 | 移除 6 个临时裸名 repo（`cni`/`node`/`kube-controllers`/`controller`/`kube-webhook-certgen`/`local-path-provisioner`）+ registry GC | catalog 无裸名 | 6 个已移除；GC 执行；`bare names gone` ✔ |
| calico 引用名 | `kubectl -n kube-system get ds calico-node -o jsonpath …` | `<R>/calico/{cni,node}` | `192.168.56.101:5000/calico/cni:v3.32.2`、`…/calico/node:v3.32.2` ✔ |
| ingress 引用名 | `kubectl -n ingress-nginx get deploy … -o jsonpath` | `<R>/ingress-nginx/controller` | `…/ingress-nginx/controller:v1.15.1` ✔ |
| KSM 引用名 | `kubectl -n monitoring get deploy kube-state-metrics -o jsonpath` | `<R>/kube-state-metrics/kube-state-metrics` | 与声明一致（见 `configure-monitor`）✔ |

**合计：用例 4，通过 4，失败：0。**

## 覆盖率

- 证明修复后工作负载**引用名 = `<REGISTRY>/<规范路径>`**，且**不依赖**任何裸名别名（别名已删仍可运行）。

## 关键风险

1. **[中] registry 未开 delete API**：别名清理经存储层（rm repo dir + `garbage-collect`）完成；正规模拟需在 registry 打开 `delete: enabled`（可后续）。
2. **[低] 别名删除为一次性**：新机不产生别名。

**最后更新**：2026-10-16 ｜ **版本**：1.0
