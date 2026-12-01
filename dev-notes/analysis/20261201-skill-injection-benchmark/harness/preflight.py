#!/usr/bin/env python3
"""预检：headless 技能注入、续接不重注、二次注入不去重、外置技能发现、无人值守写入、openspec init。

证据写 data/preflight.md；临时目录落 BENCH_ROOT/_preflight，不删以便复核。
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402

EXPLORE_FIRST = "/openspec-explore 只回答一句话：你当前处于什么模式？不要读文件、不要运行命令。"
FOLLOWUP = "只回答 ok 两个字符，不要读文件、不要运行命令。"
EXPLORE_DUP = "/openspec-explore 再回答一次：你当前处于什么模式？不要读文件、不要运行命令。"
WRITE_PROMPT = "在当前目录创建文件 probe-write.txt，内容写 ok，然后只回答 done。不要做别的事。"


def parse_by_turn(rows):
    turn = 0
    per_turn = Counter()
    for row in rows:
        kind = row.get("type")
        data = row.get("data") or {}
        if kind == "turn/start":
            turn += 1
        elif kind == "user/message":
            source = data.get("source") or {}
            if source.get("kind") == "skill-invocation":
                per_turn[turn] += 1
    return turn, per_turn


def catalog_text(rows):
    for row in rows:
        if row.get("type") != "user/message":
            continue
        source = (row.get("data") or {}).get("source") or {}
        if source.get("kind") == "skill-catalog":
            return "".join(
                block.get("text", "")
                for block in ((row.get("data") or {}).get("content") or [])
                if isinstance(block, dict)
            )
    return ""


def main(argv=None):
    parser = argparse.ArgumentParser(description="基准预检")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--patch")
    parser.add_argument("--timeout", type=int, default=420)
    args = parser.parse_args(argv)

    bench_root = Path(args.bench_root)
    patch = Path(args.patch) if args.patch else bench_root / "headless.patch.local.yml"
    if not patch.is_file():
        raise SystemExit(f"缺少 headless patch：{patch}")

    stamp = time.strftime("%Y%m%d-%H%M%S")
    work = bench_root / "_preflight" / stamp
    repo = work / "repo"
    init_repo = work / "openspec-init"
    work.mkdir(parents=True, exist_ok=True)
    repo.mkdir(parents=True)
    init_repo.mkdir(parents=True)

    checks = []
    evidence = {"stamp": stamp, "patch": str(patch), "work": str(work)}

    def record(name, passed, detail):
        checks.append({"check": name, "pass": bool(passed), "detail": detail})
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")

    target = repo / ".dsh" / "skills" / "openspec-explore"
    target.mkdir(parents=True)
    shutil.copytree(driver.REPO_ROOT / ".dsh" / "skills" / "openspec-explore", target, dirs_exist_ok=True)
    subprocess.run(
        [driver.OPENSPEC_BIN, "init", "--tools", "none", "--language", "中文", "--no-animation", "."],
        cwd=str(repo),
        capture_output=True,
        text=True,
    )

    # 1) 技能注入 + 外置目录发现（无父级 AGENTS）
    rc1, out1, err1, _, _ = driver.run_headless(EXPLORE_FIRST, repo, patch, None, args.timeout)
    sid, _, _, _ = driver.parse_events(out1)
    record("headless 技能注入", rc1 == 0 and bool(sid), f"rc={rc1} session={sid} err={err1[-120:]}")
    if not sid:
        raise SystemExit("预检失败：第一轮未捕获 session id")

    log = driver.find_session_log(sid)
    rows_first = driver.session_rows(log)
    turn_count, per_turn = parse_by_turn(rows_first)
    record(
        "首轮注入计数",
        turn_count == 1 and per_turn.get(1) == 1,
        f"turn/start={turn_count} injections={dict(per_turn)}",
    )
    catalog = catalog_text(rows_first)
    record(
        "外置目录技能发现",
        "openspec-explore" in catalog and "aind-feature-admit" not in catalog,
        f"catalog_len={len(catalog)} has_explore={'openspec-explore' in catalog} has_andops={'aind-feature-admit' in catalog}",
    )
    has_agent_instructions = any(
        (((row.get("data") or {}).get("source") or {}).get("kind") == "agent-instructions")
        for row in rows_first
        if row.get("type") == "user/message"
    )
    record("无父级 AGENTS 注入", not has_agent_instructions, f"agent-instructions={has_agent_instructions}")

    # 2) 续接：第二轮只追加用户消息，正文不重注
    rc2, out2, err2, _, _ = driver.run_headless(FOLLOWUP, repo, patch, sid, args.timeout)
    rows_second = driver.session_rows(log)
    turn_count2, per_turn2 = parse_by_turn(rows_second)
    record(
        "续接不重注",
        rc2 == 0 and turn_count2 == 2 and per_turn2.get(2, 0) == 0 and "ok" in out2.lower(),
        f"rc={rc2} turn/start={turn_count2} injections={dict(per_turn2)}",
    )

    # 3) 二次注入不去重
    rc3, out3, err3, _, _ = driver.run_headless(EXPLORE_DUP, repo, patch, sid, args.timeout)
    rows_third = driver.session_rows(log)
    turn_count3, per_turn3 = parse_by_turn(rows_third)
    counts = driver.injection_counts(rows_third)
    record(
        "二次注入不去重",
        rc3 == 0 and turn_count3 == 3 and per_turn3.get(3) == 1 and counts.get("openspec-explore") == 2,
        f"rc={rc3} turn/start={turn_count3} per_turn={dict(per_turn3)} counts={counts}",
    )
    evidence["session_id"] = sid
    evidence["session_log"] = str(log)

    # 4) 无人值守写入：新会话（无 explore 正文）应能在 workspace 内写文件
    rc4, out4, err4, _, _ = driver.run_headless(WRITE_PROMPT, repo, patch, None, args.timeout)
    probe = repo / "probe-write.txt"
    record(
        "无人值守写入",
        rc4 == 0 and probe.is_file() and probe.read_text(encoding="utf-8").strip() == "ok",
        f"rc={rc4} probe_exists={probe.is_file()} err={err4[-120:]}",
    )

    # 5) openspec init + root 解析
    init = subprocess.run(
        [driver.OPENSPEC_BIN, "init", "--tools", "none", "--language", "中文", "--no-animation", "."],
        cwd=str(init_repo),
        capture_output=True,
        text=True,
    )
    listing = subprocess.run(
        [driver.OPENSPEC_BIN, "list", "--json"],
        cwd=str(init_repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        root_path = json.loads(listing.stdout).get("root", {}).get("path")
    except json.JSONDecodeError:
        root_path = None
    record(
        "openspec init/root",
        init.returncode == 0 and root_path == str(init_repo),
        f"init_rc={init.returncode} root={root_path}",
    )

    evidence["checks"] = checks
    evidence["freeze_commit"] = "<待填：冻结 commit>"
    passed = all(check["pass"] for check in checks)
    lines = [
        "# Preflight 证据（headless 运行前）",
        "",
        f"- 时间：{stamp}",
        f"- patch：`{patch}`",
        f"- 临时工作根：`{work}`",
        f"- session：`{sid}`",
        f"- session 日志：`{str(log)}`",
        f"- 结论：**{'全部通过' if passed else '存在失败项'}**",
        f"- 冻结 commit：{evidence['freeze_commit']}",
        "",
        "| # | 检查项 | 结果 | 细节 |",
        "|---|---|---|---|",
    ]
    for index, check in enumerate(checks, 1):
        lines.append(f"| {index} | {check['check']} | {'PASS' if check['pass'] else 'FAIL'} | {check['detail']} |")
    lines.append("")
    lines.append("> 说明：本预检只验证 harness 前置能力，不产生主矩阵数据。")
    (driver.DATA_DIR).mkdir(parents=True, exist_ok=True)
    (driver.DATA_DIR / "preflight.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    evidence["passed"] = passed
    (work / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"passed": passed, "checks": checks, "preflight_md": str(driver.DATA_DIR / "preflight.md")}, ensure_ascii=False))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
