#!/usr/bin/env bash
# ================================================================
# @component: env-ready/tests/read-face-contract
# @desc:      就绪读面 JSON 契约（check --json 的 overall / reason / host）
#              在消费侧（env-ready M0）的行为：pass / fail / 缺 overall / 非法 JSON，
#              以及**机器寻址清单核对**（一致 / 不一致 / 缺位 fail-closed）。
#              离线夹具入口按 check.json + check.rc 输出，不需目标机。
#              失败=0 方为通过。
# @type:      test
# ================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="${HERE}/../scripts/env-ready/check.sh"

pass=0; fail=0
t() { # $1=desc  $2=期望  $3=实际
    if [ "$2" = "$3" ]; then
        printf '  PASS  %s\n' "$1"; pass=$((pass+1))
    else
        printf '  FAIL  %s\n        expect: %s\n        actual: %s\n' "$1" "$2" "$3"; fail=$((fail+1))
    fi
}

FIX="$(mktemp -d)"
trap 'rm -rf "${FIX}"' EXIT

mkdir -p "${FIX}/.opencode/machines" "${FIX}/deploy/envs"
printf 'env: auto\n' > "${FIX}/.opencode/andops.yaml"
printf 'test\n' > "${FIX}/.opencode/machines/active"
printf 'HOST=10.0.0.5\n' > "${FIX}/.opencode/machines/test.env"
printf 'APP_ENV=dev\n' > "${FIX}/deploy/envs/example.env"
printf 'namespace: test\n' > "${FIX}/deploy/project.yaml"
cat > "${FIX}/deploy/deploy.sh" <<'ENTRY'
#!/usr/bin/env bash
D="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
    --help) printf 'build up check smoke recycle\n'; exit 0 ;;
    check)  cat "${D}/check.json" 2>/dev/null; exit "$(cat "${D}/check.rc" 2>/dev/null || printf 0)" ;;
    *)      exit 0 ;;
esac
ENTRY
chmod +x "${FIX}/deploy/deploy.sh"

export ADDR_MANIFEST_FILE="${FIX}/addressing.json"
write_manifest() { # $1=host $2=base_domain
    printf '{\n  "schema_version": 1,\n  "host": "%s",\n  "base_domain": "%s"\n}\n' "$1" "$2" > "${ADDR_MANIFEST_FILE}"
}
write_manifest 10.0.0.5 10.0.0.5.nip.io

run_case() { # $1=json  $2=rc -> 输出 M0 记录
    printf '%s' "$1" > "${FIX}/deploy/check.json"
    printf '%s' "$2" > "${FIX}/deploy/check.rc"
    bash "${CHECK}" --repo "${FIX}" --json 2>/dev/null \
        | sed -n 's/.*\("id":"M0"[^}]*}\).*/\1/p'
}

echo "(1) overall=pass + host（清单一致）"
m0="$(run_case '{"overall":"pass","reason":"","host":"app.10.0.0.5.nip.io"}' 0)"
t "M0 记 PASS" "1" "$(printf '%s' "${m0}" | grep -c '"status":"PASS"')"
t "PASS 暴露 overall" "1" "$(printf '%s' "${m0}" | grep -c 'overall=pass')"
t "PASS 暴露 host" "1" "$(printf '%s' "${m0}" | grep -c 'host=app.10.0.0.5.nip.io')"
t "PASS 暴露 base_domain" "1" "$(printf '%s' "${m0}" | grep -c 'base_domain=10.0.0.5.nip.io')"

echo "(2) overall=fail + reason + host"
m0="$(run_case '{"overall":"fail","reason":"凭据缺失","host":"app.10.0.0.5.nip.io"}' 1)"
t "M0 记 FAIL" "1" "$(printf '%s' "${m0}" | grep -c '"status":"FAIL"')"
t "FAIL 的 reason 取自 JSON" "1" "$(printf '%s' "${m0}" | grep -c '凭据缺失')"
t "FAIL 暴露 host" "1" "$(printf '%s' "${m0}" | grep -c 'host=app.10.0.0.5.nip.io')"

echo "(3) 缺 overall -> SKIP（不猜、不判红）"
m0="$(run_case '{"status":"ok"}' 0)"
t "M0 记 SKIP" "1" "$(printf '%s' "${m0}" | grep -c '"status":"SKIP"')"
t "原因含缺 overall" "1" "$(printf '%s' "${m0}" | grep -c '缺 overall')"

echo "(4) 非法 JSON -> SKIP"
m0="$(run_case 'not-json' 1)"
t "M0 记 SKIP" "1" "$(printf '%s' "${m0}" | grep -c '"status":"SKIP"')"

echo "(5) 机器寻址清单缺位 -> M0 FAIL（fail-closed）"
rm -f "${ADDR_MANIFEST_FILE}"
m0="$(run_case '{"overall":"pass","reason":"","host":"app.10.0.0.5.nip.io"}' 0)"
t "M0 记 FAIL" "1" "$(printf '%s' "${m0}" | grep -c '"status":"FAIL"')"
t "原因含「清单缺位」" "1" "$(printf '%s' "${m0}" | grep -c '清单缺位')"

echo "(6) 清单 base_domain 与派生值不一致 -> M0 FAIL + 两值"
write_manifest 10.0.0.5 m101.lo
m0="$(run_case '{"overall":"pass","reason":"","host":"app.10.0.0.5.nip.io"}' 0)"
t "M0 记 FAIL" "1" "$(printf '%s' "${m0}" | grep -c '"status":"FAIL"')"
t "原因含清单值" "1" "$(printf '%s' "${m0}" | grep -c 'm101\.lo')"
t "原因含派生值" "1" "$(printf '%s' "${m0}" | grep -c '10\.0\.0\.5\.nip\.io')"

echo "(7) 入口 host 不在清单 base_domain 之下 -> M0 FAIL + 两值"
write_manifest 10.0.0.5 10.0.0.5.nip.io
m0="$(run_case '{"overall":"pass","reason":"","host":"app.other.example"}' 0)"
t "M0 记 FAIL" "1" "$(printf '%s' "${m0}" | grep -c '"status":"FAIL"')"
t "原因含入口 host" "1" "$(printf '%s' "${m0}" | grep -c 'app\.other\.example')"
t "原因含清单 base_domain" "1" "$(printf '%s' "${m0}" | grep -c '10\.0\.0\.5\.nip\.io')"

echo "(8) 机器面残留 BASE_DOMAIN -> C2 FAIL（键已退役）"
printf 'HOST=10.0.0.5\nBASE_DOMAIN=m101.lo\n' > "${FIX}/.opencode/machines/test.env"
c2="$(bash "${CHECK}" --repo "${FIX}" --json 2>/dev/null | sed -n 's/.*\("id":"C2"[^}]*}\).*/\1/p')"
t "C2 记 FAIL" "1" "$(printf '%s' "${c2}" | grep -c '"status":"FAIL"')"
t "C2 原因含「已退役」" "1" "$(printf '%s' "${c2}" | grep -c '已退役')"
printf 'HOST=10.0.0.5\n' > "${FIX}/.opencode/machines/test.env"

echo "(9) 同一载体的不同地址（HOST 与 REGISTRY/BUILD_HOST）-> C2 PASS（自洽 ≠ 同值）"
printf 'HOST=10.0.0.5\nREGISTRY=192.168.56.101:5000\nBUILD_HOST=192.168.56.101\n' > "${FIX}/.opencode/machines/test.env"
c2="$(bash "${CHECK}" --repo "${FIX}" --json 2>/dev/null | sed -n 's/.*\("id":"C2"[^}]*}\).*/\1/p')"
t "C2 记 PASS" "1" "$(printf '%s' "${c2}" | grep -c '"status":"PASS"')"

echo
printf 'read-face-contract.test: pass=%d fail=%d\n' "${pass}" "${fail}"
[ "${fail}" -eq 0 ]
