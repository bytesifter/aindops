#!/usr/bin/env bash
# ================================================================
# @component: and-machine/provision/configure-k8s-verify
# @desc:      配置·集群验证：whoami Ingress（HTTP 200）+ PVC 持久化（local-path Bound）
#             验证，完成后自动清理样例（不留残留）。whoami/busybox 镜像由 prepare-k8s
#             已 seed 进本地库，本段零下载。目标侧 payload：由 provision/repair 注入。
# @type:      configure（纯验证，零下载）
# ================================================================
set -euo pipefail

NODE_IP="${NODE_IP:-${HOST:-}}"
REGISTRY="${REGISTRY:-${NODE_IP}:5000}"
REGISTRY_REPO="${REGISTRY_REPO:-library}"
IMAGE_REPOSITORY="${REGISTRY}/${REGISTRY_REPO}"
NS="${VERIFY_NS:-k8s-verify}"

[ "$(id -u)" -eq 0 ] || die "需要 root 权限"
command -v kubectl >/dev/null || die "缺少 kubectl（先跑 configure-k8s）"
kubectl get nodes >/dev/null 2>&1 || die "集群不可达（kubeconfig 检查）"
curl -fsS -m 3 "http://127.0.0.1:5000/v2/${REGISTRY_REPO}/whoami/tags/list" 2>/dev/null | grep -q "v1.10" \
    || die "本地库缺 whoami:v1.10（prepare 未完成）"

log "[configure-k8s-verify] 部署验证样例（ns ${NS}）..."
kubectl create ns "${NS}" 2>/dev/null || true

cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata: { name: whoami, namespace: ${NS} }
spec:
  replicas: 1
  selector: { matchLabels: { app: whoami } }
  template:
    metadata: { labels: { app: whoami } }
    spec:
      tolerations:
      - operator: Exists
        key: node-role.kubernetes.io/control-plane
        effect: NoSchedule
      containers:
      - name: whoami
        image: ${IMAGE_REPOSITORY}/whoami:v1.10
        ports: [{ containerPort: 80 }]
---
apiVersion: v1
kind: Service
metadata: { name: whoami, namespace: ${NS} }
spec:
  selector: { app: whoami }
  ports: [{ port: 80, targetPort: 80 }]
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata: { name: whoami, namespace: ${NS} }
spec:
  ingressClassName: nginx
  rules:
  - host: whoami.k8s-verify.local
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service: { name: whoami, port: { number: 80 } }
EOF

kubectl -n "${NS}" rollout status deploy/whoami --timeout=120s
kubectl rollout status deployment/ingress-nginx-controller -n ingress-nginx --timeout=180s >/dev/null 2>&1 \
    || log "[configure-k8s-verify] 提示：ingress-nginx 未就绪，Ingress 断言将重试"

nodeport="$(kubectl get svc -n ingress-nginx ingress-nginx-controller -o jsonpath='{.spec.ports[?(@.name=="http")].nodePort}' 2>/dev/null)"
if [ -n "${nodeport}" ]; then port="${nodeport}"; else port=80; fi
code="" i=0
while [ "${i}" -lt 24 ]; do
    code="$(curl -s -o /dev/null -w '%{http_code}' -H "Host: whoami.k8s-verify.local" "http://${NODE_IP}:${port}/" 2>/dev/null || true)"
    [ "${code}" = "200" ] && break
    i=$((i+1)); sleep 5
done
[ "${code}" = "200" ] || die "whoami Ingress 未返回 200（实际 HTTP ${code}，端口 ${port}）"

log "[configure-k8s-verify] 验证 PVC 持久化（local-path）..."
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: PersistentVolumeClaim
metadata: { name: pvc-verify, namespace: ${NS} }
spec:
  storageClassName: local-path
  accessModes: [ReadWriteOnce]
  resources: { requests: { storage: 1Mi } }
---
apiVersion: v1
kind: Pod
metadata: { name: pvc-verify-pod, namespace: ${NS} }
spec:
  restartPolicy: Never
  tolerations:
  - operator: Exists
    key: node-role.kubernetes.io/control-plane
    effect: NoSchedule
  containers:
  - name: writer
    image: ${IMAGE_REPOSITORY}/busybox:latest
    command: ["sh", "-c", "echo persist-test > /data/hello.txt && sleep 3 && cat /data/hello.txt"]
    volumeMounts: [{ name: vol, mountPath: /data }]
  volumes:
  - name: vol
    persistentVolumeClaim: { claimName: pvc-verify }
EOF
kubectl -n "${NS}" wait --for=jsonpath='{.status.phase}'=Bound pvc/pvc-verify --timeout=90s 2>/dev/null \
    || die "PVC pvc-verify 未在 90s 内 Bound"
kubectl -n "${NS}" wait --for=jsonpath='{.status.phase}'=Succeeded pod/pvc-verify-pod --timeout=120s 2>/dev/null \
    || die "pvc-verify-pod 未成功运行"

log "[configure-k8s-verify] 清理验证样例 ..."
kubectl delete ns "${NS}" --ignore-not-found --wait=false >/dev/null 2>&1 || true
log "[configure-k8s-verify] 完成（Ingress 200 / PVC Bound，样例已清理）"
