#!/usr/bin/env bash
# ================================================================
# @component: aind-machine-provision/tests/dashboard-idle-semantics
# @desc:      供给看板「空白语义显式化」守卫（确定性、离线）——防「表达层回退」回归：
#             (a) 四面板 absent 兜底 target 在位：andops-buildkit P1/P2（自启动尚无构建）、
#                 andops-observability P5/P6（执行器 cgroup 缺失哨兵）；
#             (b) P5 构建总数 sentinel：`sum(buildkit_builds_total) or vector(-1)` + `-1 → 尚无构建` mapping；
#             (c) §4.13「[禁止] 留空 panel」：每面板 ≥1 个非空 expr；
#             (d) 负向：抽掉 absent target / 清空 expr -> 守卫 [必须] FAIL。
#             判定对象 = configure-monitor.sh 内 heredoc 生成的看板 JSON（供给即代码的唯一权威）。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "${HERE}/.." && pwd)"
CFG="${AM_DIS_CFG:-${SKILL}/scripts/provision/configure-monitor.sh}"
PYTHON="${PYTHON:-$(command -v python3 || command -v python)}"
fail=0

[ -f "${CFG}" ] || { echo "FAIL  找不到 ${CFG}"; exit 1; }

# ---- (a/b/c) 结构守卫：提取 heredoc -> JSON 解析 -> 断言 ----
if "${PYTHON}" - "${CFG}" <<'PY'
import json, re, pathlib, sys

src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')

def extract(name: str) -> dict:
    # 写路径容忍两段式供给（暂存 DASH_OUT → 落位 GRAFANA_DASHBOARDS_DIR，align-machine-dashboard-catalog）：
    # heredoc 两种目标变量均可，语义判定对象不变（heredoc 仍是供给即代码的唯一权威）。
    m = re.search(r"cat > \"\$\{(GRAFANA_DASHBOARDS_DIR|DASH_OUT)\}/" + re.escape(name) + r"\.json\" <<'EOF'\n(.*?)\nEOF\n", src, re.S)
    assert m, f'heredoc 未找到: {name}'
    return json.loads(m.group(2))  # 非法 JSON 即失败

def has_absent(p) -> bool:
    return any((t.get('expr') or '').startswith('absent(') for t in p.get('targets', []))

def check(bk: dict, ob: dict) -> list:
    probs = []
    # (a) 四面板 absent 兜底
    for did, d, ids in (('buildkit', bk, (1, 2)), ('observability', ob, (5, 6))):
        for pid in ids:
            p = next((x for x in d['panels'] if x.get('id') == pid), None)
            if p is None:
                probs.append(f'{did} panel {pid} 面板缺失'); continue
            if not has_absent(p):
                probs.append(f'{did} panel {pid} 缺 absent 兜底 target')
    # (b) P5 sentinel + mapping
    p5 = next((x for x in bk['panels'] if x.get('id') == 5), None)
    if p5 is None:
        probs.append('buildkit panel 5 面板缺失')
    else:
        e5 = (p5.get('targets') or [{}])[0].get('expr', '')
        if e5 != 'sum(buildkit_builds_total) or vector(-1)':
            probs.append(f'buildkit panel 5 sentinel expr 不符: {e5}')
        maps = (p5.get('fieldConfig', {}).get('defaults', {}).get('mappings') or [])
        if not any((m.get('options') or {}).get('match') == '-1' for m in maps):
            probs.append('buildkit panel 5 缺 -1 → 尚无构建 mapping')
    # (c) §4.13 [禁止] 留空 panel
    for did, d in (('buildkit', bk), ('observability', ob)):
        for p in d['panels']:
            exprs = [(t.get('expr') or '') for t in p.get('targets', [])]
            if not any(e.strip() for e in exprs):
                probs.append(f'{did} panel {p.get("id")} 留空 panel（§4.13）')
    return probs

bk = extract('andops-buildkit')
ob = extract('andops-observability')
probs = check(bk, ob)
for x in probs:
    print(f'FAIL  结构守卫: {x}')

# (d) 负向注入：同一 checker 对「抽掉 absent」与「清空 expr」的变体 [必须] 判 FAIL
def negative(mutate) -> bool:
    import copy
    b2, o2 = copy.deepcopy(bk), copy.deepcopy(ob)
    mutate(b2, o2)
    return bool(check(b2, o2))

if not negative(lambda b, o: b['panels'][0]['targets'].pop()):      # 抽掉 P1 的 absent target
    print('FAIL  负向: 抽掉 absent target 未被守卫拒绝'); probs.append('负向1')
if not negative(lambda b, o: b['panels'][5]['targets'].clear()):    # 清空一个面板的 expr（留空 panel）
    print('FAIL  负向: 留空 panel 未被守卫拒绝'); probs.append('负向2')
print('PASS  负向: absent 缺失 / 留空 panel 均被拒绝' if not any(x.startswith('负向') for x in probs)
      else 'FAIL  负向注入未全部被拒')
sys.exit(1 if probs else 0)
PY
then :; else fail=1; fi
[ "${fail}" -eq 0 ] && echo "PASS  (a/b/c) absent 兜底 ×4 / sentinel + mapping / 无留空 panel 全部在位"

exit "${fail}"
