#!/usr/bin/env python3
"""注入策略基准 driver：用 headless 跑 A/B 两臂 15 轮剧本。

设计权威：openspec/changes/add-injection-policy-benchmark/design.md
运行根在仓外（BENCH_ROOT），仓内只写 data/manifest.jsonl。
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent
ANALYSIS_DIR = HARNESS_DIR.parent
REPO_ROOT = HARNESS_DIR.parents[3]
FIXTURE_DIR = ANALYSIS_DIR / "fixture" / "taskq"
PROMPTS_PATH = HARNESS_DIR / "prompts.json"
DATA_DIR = ANALYSIS_DIR / "data"
SKILL_NAMES = ("openspec-explore", "openspec-propose", "openspec-apply-change")
DEFAULT_BENCH_ROOT = Path(os.environ.get("BENCH_ROOT", r"D:\code\andops-bench"))
DSH_HOME = Path(os.environ.get("DSH_HOME", Path.home() / ".dsh"))
DEFAULT_TURN_TIMEOUT = 900
BYTES_PER_TOKEN = 3.25
BREAK_THRESHOLD = 10_000
ENTRY_PATTERNS = ("openspec list", "openspec show")
MAX_TEXT = 600


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def resolve_bin(name):
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"找不到可执行文件 {name}，请确认 PATH")
    return path


DSH_BIN = resolve_bin("dsh")
OPENSPEC_BIN = resolve_bin("openspec")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_path(path):
    return sha256_bytes(Path(path).read_bytes())


def load_prompts(path=PROMPTS_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def strip_prefix(text, prefixes):
    for prefix in prefixes.values():
        if text.startswith(prefix):
            return text[len(prefix):]
    return text


def compose_prompt(arm, turn, prompts):
    """按臂与前缀规则拼装一轮的用户消息。"""
    stage = turn["stage"]
    if stage == "explore":
        prefix = prompts["prefixes"]["explore"] if (arm == "A" or turn["turn"] == 1) else ""
    else:
        prefix = prompts["prefixes"][stage]
    return prefix + turn["text"]


def expected_injections(arm, prompts):
    counts = {name: 0 for name in SKILL_NAMES}
    for turn in prompts["turns"]:
        if turn["stage"] == "explore":
            if arm == "A" or turn["turn"] == 1:
                counts["openspec-explore"] += 1
        else:
            counts[turn["skill"]] += 1
    return counts


def resolve_patch(args):
    bench_root = Path(args.bench_root)
    if args.derive_patch:
        return derive_patch(bench_root, args.desktop_patch)
    patch = Path(args.patch) if args.patch else bench_root / "headless.patch.local.yml"
    if not patch.is_file():
        raise SystemExit(
            f"缺少 headless patch：{patch}\n"
            "先生成：python harness/driver.py --derive-patch --bench-root <BENCH_ROOT>\n"
            "或复制 harness/headless.patch.example.yml 并替换占位符。"
        )
    return patch


def derive_patch(bench_root, desktop_patch=None):
    """从本机 desktop profile 派生 headless 补丁（打开 credentials + 沿用模型路由）。"""
    try:
        import yaml
    except ImportError:
        raise SystemExit("需要 PyYAML 才能派生补丁；请 pip install pyyaml")
    src = Path(desktop_patch) if desktop_patch else DSH_HOME / "profiles" / "desktop" / "cordis.patch.yml"
    if not src.is_file():
        raise SystemExit(f"找不到 desktop profile 补丁：{src}")
    entries = {}
    for item in yaml.safe_load(src.read_text(encoding="utf-8")) or []:
        if isinstance(item, dict) and item.get("id"):
            entries[item["id"]] = item
    model = entries.get("agent-default-model", {}).get("config", {})
    providers = entries.get("llm-pi-ai", {}).get("config", {}).get("providers", {})
    if not model or not providers:
        raise SystemExit("desktop profile 缺少模型路由配置，无法派生")
    patch = [
        {"id": "credentials", "name": "@deepseek-ai/dsh-credentials-local", "disabled": False},
        {"id": "agent-default-model", "name": "@deepseek-ai/dsh-agent-default-model", "config": model},
        {"id": "llm-pi-ai", "name": "@deepseek-ai/dsh-llm-pi-ai", "config": {"providers": providers}},
        {"id": "llm-deepseek", "name": "@deepseek-ai/dsh-llm-deepseek-api-key", "disabled": True},
    ]
    out = Path(bench_root) / "headless.patch.local.yml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(yaml.safe_dump(patch, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print(f"已派生 {out}（provider={model.get('provider')} model={model.get('model')}）")
    return out


def build_plan(args):
    prompts = load_prompts(args.prompts)
    run_id = args.run_id or f"{args.arm}-{args.rep:02d}"
    bench_root = Path(args.bench_root).resolve()
    patch = resolve_patch(argparse.Namespace(**{**vars(args), "bench_root": str(bench_root)}))
    plan = {
        "arm": args.arm,
        "rep": args.rep,
        "run_id": run_id,
        "bench_root": str(bench_root),
        "run_dir": str(bench_root / "runs" / run_id),
        "repo": str(bench_root / "runs" / run_id / "repo"),
        "patch": str(patch),
        "fixture": str(Path(args.fixture).resolve()),
        "expected_injections": expected_injections(args.arm, prompts),
        "turns": [],
    }
    for turn in prompts["turns"]:
        prompt = compose_prompt(args.arm, turn, prompts)
        if turn["stage"] == "explore":
            expected = "openspec-explore" if (args.arm == "A" or turn["turn"] == 1) else None
        else:
            expected = turn["skill"]
        plan["turns"].append(
            {
                "turn": turn["turn"],
                "stage": turn["stage"],
                "flags": turn["flags"],
                "prompt": prompt,
                "prompt_chars": len(prompt),
                "expected_injection": expected,
            }
        )
    return plan


def dry_run(args):
    plan = build_plan(args)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    print(f"\n[dry-run] fixture={plan['fixture']} patch={plan['patch']}", file=sys.stderr)
    print(f"[dry-run] 计划 {len(plan['turns'])} 轮，预期注入 {plan['expected_injections']}", file=sys.stderr)
    return 0


def copy_fixture(src, dst):
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"),
    )


def copy_skills(skills_src, repo):
    target = Path(repo) / ".dsh" / "skills"
    target.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for name in SKILL_NAMES:
        src = Path(skills_src) / name
        dst = target / name
        shutil.copytree(src, dst)
        hashes[name] = sha256_path(dst / "SKILL.md")
    return hashes


def git(repo, *args, check=False):
    result = subprocess.run(
        ["git", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 失败: {result.stderr}")
    return result


def prepare_repo(run_dir, fixture_dir, skills_src):
    repo = Path(run_dir) / "repo"
    if repo.exists():
        raise SystemExit(f"repo 已存在：{repo}（如需覆盖用 --force）")
    repo.parent.mkdir(parents=True, exist_ok=True)
    copy_fixture(Path(fixture_dir), repo)
    skill_hashes = copy_skills(Path(skills_src), repo)

    git(repo, "init", "-q", check=True)
    git(repo, "add", "-A", check=True)
    git(
        repo,
        "-c", "user.name=bench",
        "-c", "user.email=bench@local",
        "commit", "-q", "-m", "baseline",
        check=True,
    )
    base = git(repo, "rev-parse", "HEAD", check=True).stdout.strip()
    return repo, base, skill_hashes


def run_headless(prompt, repo, patch, session_id, timeout, permission_mode=None):
    cmd = [
        DSH_BIN,
        "--profile", "headless",
        "--patch", str(patch),
        "--approval-policy", "never",
        "--json",
    ]
    if permission_mode:
        cmd.extend(["--permission-mode", permission_mode])
    if session_id:
        cmd.extend(["--session-id", session_id])
    cmd.append(prompt)
    started = time.time()
    try:
        result = subprocess.run(
            cmd,
            cwd=str(repo),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return result.returncode, result.stdout or "", result.stderr or "", False, time.time() - started
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout or ""
        err = exc.stderr or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        if isinstance(err, bytes):
            err = err.decode("utf-8", "replace")
        return -9, out, err, True, time.time() - started


def parse_events(stdout):
    events = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    session_id = None
    for event in events:
        if event.get("type") == "session" and event.get("sessionId"):
            session_id = event["sessionId"]
            break
    usage = {"inputTokens": 0, "cacheReadTokens": 0, "outputTokens": 0}
    for event in events:
        if event.get("type") == "status" and event.get("phase") == "step_end":
            for key in usage:
                usage[key] += int((event.get("usage") or {}).get(key) or 0)
    final_text = ""
    for event in events:
        if event.get("type") == "final":
            final_text = event.get("text") or ""
    if not final_text:
        for event in events:
            if event.get("type") == "text":
                final_text = event.get("text") or ""
    turns = [event.get("turn") for event in events if isinstance(event.get("turn"), int)]
    return session_id, usage, final_text, (max(turns) if turns else 0)


def find_session_log(session_id):
    name = session_id if session_id.startswith("session-") else f"session-{session_id}"
    matches = sorted((DSH_HOME / "sessions").glob(f"*/{name}/session.v4.jsonl.zstd"), key=os.path.getmtime)
    return matches[-1] if matches else None


def session_rows(path):
    import zstandard

    raw = (
        zstandard.ZstdDecompressor()
        .stream_reader(open(path, "rb"), read_across_frames=True)
        .read()
        .decode("utf-8")
    )
    return [json.loads(line) for line in raw.split("\n") if line.strip()]


def injection_counts(rows):
    counts = Counter()
    for row in rows:
        if row.get("type") != "user/message":
            continue
        source = (row.get("data") or {}).get("source") or {}
        if source.get("kind") == "skill-invocation":
            counts[source.get("name")] += 1
    return dict(counts)


def provider_model(rows):
    for row in rows:
        if row.get("type") == "request/context":
            data = row.get("data") or {}
            return data.get("provider"), data.get("model")
    return None, None


def dirty_snapshot(repo, base, artifacts_dir, turn_no, reset):
    status = git(repo, "status", "--porcelain").stdout.strip()
    if not status:
        return ""
    Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
    (Path(artifacts_dir) / f"turn-{turn_no:02d}-status.txt").write_text(status + "\n", encoding="utf-8")
    diff = git(repo, "diff", "--binary").stdout
    (Path(artifacts_dir) / f"turn-{turn_no:02d}-diff.patch").write_text(diff, encoding="utf-8")
    if reset:
        git(repo, "reset", "--hard", "-q", base)
        git(repo, "clean", "-fdq")
    return status


def changed_paths(status_raw):
    """解析 `git status --porcelain` 的路径；保留行首状态字符，不能用 strip 后的文本。"""
    paths = []
    for line in status_raw.splitlines():
        if len(line) < 4:
            continue
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ")[-1]
        path = path.strip()
        if path:
            paths.append(path)
    return paths


def endpoint_checks(repo):
    result = {"validate": None, "tasks": None, "pytest": None, "git": None}
    changes_root = Path(repo) / "openspec" / "changes"
    dirs = [d for d in changes_root.iterdir() if d.is_dir() and d.name != "archive"] if changes_root.is_dir() else []
    target = changes_root / "add-task-due-filter"
    if not target.is_dir():
        target = dirs[0] if dirs else None
    if target is not None and target.is_dir():
        validate = subprocess.run(
            [OPENSPEC_BIN, "validate", "--strict", target.name],
            cwd=str(repo),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        result["validate"] = {
            "change": target.name,
            "rc": validate.returncode,
            "output": (validate.stdout + validate.stderr).strip()[-MAX_TEXT:],
        }
        tasks_file = target / "tasks.md"
        if tasks_file.is_file():
            text = tasks_file.read_text(encoding="utf-8")
            checked = text.count("- [x]")
            unchecked = text.count("- [ ]")
            result["tasks"] = {"checked": checked, "unchecked": unchecked, "all_checked": checked > 0 and unchecked == 0}
    pytest = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    result["pytest"] = {"rc": pytest.returncode, "output": (pytest.stdout + pytest.stderr).strip()[-MAX_TEXT:]}
    status_raw = git(repo, "status", "--porcelain").stdout
    diff_stat = git(repo, "diff", "--stat").stdout.strip()
    changed = changed_paths(status_raw)
    allowed = ("src/", "tests/", "openspec/changes/", "README.md")
    out_of_scope = [p for p in changed if not p.startswith(allowed)]
    result["git"] = {
        "status": status_raw.strip()[-MAX_TEXT:],
        "diff_stat": diff_stat[-MAX_TEXT:],
        "changed_paths": changed,
        "out_of_scope": out_of_scope,
    }
    return result


def append_manifest(row, data_dir=None):
    data_dir = Path(data_dir) if data_dir else DATA_DIR
    data_dir.mkdir(parents=True, exist_ok=True)
    manifest = data_dir / "manifest.jsonl"
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            if json.loads(line).get("run_id") == row["run_id"]:
                raise SystemExit(f"manifest 已存在 run_id={row['run_id']}，拒绝重复追加")
    with manifest.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_one(args):
    plan = build_plan(args)
    run_dir = Path(plan["run_dir"])
    if run_dir.exists():
        if not args.force:
            raise SystemExit(f"run 目录已存在：{run_dir}（如需覆盖用 --force）")
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    turns_dir = run_dir / "turns"
    turns_dir.mkdir(exist_ok=True)
    artifacts_dir = run_dir / "artifacts"

    repo, base, skill_hashes = prepare_repo(run_dir, plan["fixture"], REPO_ROOT / ".dsh" / "skills")
    patch = Path(plan["patch"])
    started_at = now_iso()
    started = time.time()
    session_id = None
    turns_meta = []
    aborted = None

    for turn in plan["turns"]:
        prompt = turn["prompt"]
        prompt_file = turns_dir / f"turn-{turn['turn']:02d}.prompt.txt"
        prompt_file.write_text(prompt, encoding="utf-8")
        rc, stdout, stderr, timed_out, duration = run_headless(
            prompt, repo, patch, session_id, args.turn_timeout, args.permission_mode
        )
        (turns_dir / f"turn-{turn['turn']:02d}.jsonl").write_text(stdout, encoding="utf-8")
        (turns_dir / f"turn-{turn['turn']:02d}.err").write_text(stderr, encoding="utf-8")
        parsed_sid, usage, final_text, turn_number = parse_events(stdout)
        if parsed_sid and not session_id:
            session_id = parsed_sid
        dirty = ""
        if turn["stage"] == "explore":
            dirty = dirty_snapshot(repo, base, artifacts_dir, turn["turn"], reset=True)
        turns_meta.append(
            {
                "turn": turn["turn"],
                "stage": turn["stage"],
                "expected_injection": turn["expected_injection"],
                "rc": rc,
                "timed_out": timed_out,
                "duration_s": round(duration, 1),
                "stdout_bytes": len(stdout.encode("utf-8")),
                "stderr_bytes": len(stderr.encode("utf-8")),
                "usage": usage,
                "reported_turn": turn_number,
                "dirty_status": dirty,
                "final_text": final_text[:MAX_TEXT],
            }
        )
        if turn["turn"] == 1 and not session_id:
            aborted = "第一轮未捕获 session id（headless 启动失败或凭据错误）"
            break
        if timed_out:
            aborted = f"turn {turn['turn']} 超时（{args.turn_timeout}s）"
            break
        if rc != 0:
            aborted = f"turn {turn['turn']} 硬失败 rc={rc}：{(final_text or stderr or '').strip()[:120]}"
            break

    session_copy = None
    session_sha = None
    session_bytes = None
    rows = []
    injections = {}
    provider = model = None
    if session_id:
        log = find_session_log(session_id)
        if log:
            (run_dir / "session").mkdir(exist_ok=True)
            session_copy = run_dir / "session" / log.name
            shutil.copy2(log, session_copy)
            session_sha = sha256_path(log)
            session_bytes = log.stat().st_size
            try:
                rows = session_rows(log)
                injections = injection_counts(rows)
                provider, model = provider_model(rows)
            except Exception as exc:  # noqa: BLE001 - 记录而非中断
                aborted = aborted or f"解析 session 日志失败: {exc}"

    endpoint = {} if args.skip_endpoint else endpoint_checks(repo)
    meta = {
        "run_id": plan["run_id"],
        "arm": plan["arm"],
        "rep": plan["rep"],
        "started_at": started_at,
        "ended_at": now_iso(),
        "duration_s": round(time.time() - started, 1),
        "bench_root": plan["bench_root"],
        "repo": str(repo),
        "base_commit": base,
        "patch": str(patch),
        "provider": provider,
        "model": model,
        "expected_injections": plan["expected_injections"],
        "actual_injections": injections,
        "session_id": session_id,
        "session_log": str(session_copy) if session_copy else None,
        "session_sha256": session_sha,
        "session_bytes": session_bytes,
        "aborted": aborted,
        "turns": turns_meta,
        "endpoint": endpoint,
        "skill_sha256": skill_hashes,
    }
    (run_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    append_manifest(
        data_dir=Path(args.data_dir) if getattr(args, "data_dir", None) else DATA_DIR,
        row={
            "run_id": plan["run_id"],
            "arm": plan["arm"],
            "rep": plan["rep"],
            "started_at": meta["started_at"],
            "ended_at": meta["ended_at"],
            "session_id": session_id,
            "session_sha256": session_sha,
            "session_bytes": session_bytes,
            "provider": provider,
            "model": model,
            "skill_sha256": skill_hashes,
            "turns": len(turns_meta),
            "aborted": aborted,
        }
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0 if not aborted else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="注入策略基准 driver")
    parser.add_argument("--bench-root", default=str(DEFAULT_BENCH_ROOT))
    parser.add_argument("--fixture", default=str(FIXTURE_DIR))
    parser.add_argument("--prompts", default=str(PROMPTS_PATH))
    parser.add_argument("--data-dir", default=None, help="manifest 输出目录；pilot 用仓外独立目录避免污染主矩阵")
    parser.add_argument("--patch")
    parser.add_argument("--desktop-patch")
    parser.add_argument("--arm", choices=["A", "B"])
    parser.add_argument("--rep", type=int, default=1)
    parser.add_argument("--run-id")
    parser.add_argument("--turn-timeout", type=int, default=DEFAULT_TURN_TIMEOUT)
    parser.add_argument("--permission-mode", default="danger-full-access")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--derive-patch", action="store_true")
    parser.add_argument("--skip-endpoint", action="store_true")
    args = parser.parse_args(argv)

    if args.derive_patch:
        derive_patch(Path(args.bench_root), args.desktop_patch)
        return 0
    if not args.arm:
        parser.error("--arm 必填（A 或 B）")
    if args.dry_run:
        return dry_run(args)
    return run_one(args)


if __name__ == "__main__":
    raise SystemExit(main())
