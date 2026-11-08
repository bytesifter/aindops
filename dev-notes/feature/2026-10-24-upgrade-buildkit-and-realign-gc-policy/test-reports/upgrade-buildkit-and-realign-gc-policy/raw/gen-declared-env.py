import base64
import yaml

d = yaml.safe_load(open('norms/agents-defaults.yaml', encoding='utf-8'))['machine']


def flat(prefix, obj, out):
    for k, v in obj.items():
        key = (prefix + '_' + k) if prefix else k
        if isinstance(v, dict):
            flat(key, v, out)
        else:
            out[key.upper()] = v


m = {}
flat('', d, m)
for line in open('.opencode/machines/101.env', encoding='utf-8'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1)
        m[k.strip()] = v.strip()

keys = ('SSH_USER ARCH REGISTRY_PORT REGISTRY_UI_PORT REGISTRY_UI CACHE_DIR REGISTRY_DATA_DIR '
        'LOCAL_PATH_DIR ANDOPS_HOME CONTAINERD_ENDPOINT BUILDKITD_ADDR DEPLOY_KEY_PATH MONITOR_NS '
        'GRAFANA_DATASOURCE_URL GRAFANA_DASHBOARDS_DIR PROXY_ENABLE PROXY MONITOR POD_SUBNET '
        'SERVICE_CIDR STORAGE_CLASS CLOCK_OFFSET_THRESHOLD JOURNAL_MAX_USE DNS_SERVERS DNS_FALLBACK '
        'DNS_PROBE_DOMAIN NETPREP_DNS_FALLBACK NETPREP_PROBE_DOMAIN NETPREP_NETPLAN_FILE GH_MIRROR '
        'DOCKER_MIRROR K8S_IMAGE_MIRROR K8S_VERSION CALICO_VERSION HELM_VERSION BUILDKIT_VERSION '
        'LPP_VERSION INGRESS_CONTROLLER_TAG INGRESS_WEBHOOK_TAG INGRESS_VERSION KSM_VERSION '
        'SANDBOX_VERSION BUILDKIT_MAX_USED_SPACE BUILDKIT_RESERVED_SPACE BUILDKIT_DEBUG_ADDR '
        'BUILDKIT_CPU_QUOTA CONTAINERD_METRICS_ADDR REGISTRY_METRICS_PORT REGISTRY_IMAGE '
        'REGISTRY_UI_IMAGE REGISTRY_TITLE MACHINE_SCOPE_UNITS MACHINE_SCOPE_PACKAGES '
        'MACHINE_BASELINE_NS').split()
lines = [f"{k}='{m[k]}'" for k in keys if k in m]
content = '\n'.join(lines) + '\n'
out = 'dev-notes/test-reports/upgrade-buildkit-and-realign-gc-policy/raw/declared.env.b64'
open(out, 'w').write(base64.b64encode(content.encode('utf-8')).decode())
print('ok,', len(lines), 'keys')
