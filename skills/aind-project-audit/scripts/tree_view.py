#!/usr/bin/env python3
"""tree_view.py——审计树视图构建 + 四类结构缺陷扫描（确定性）

断言（norms/core/AGENTS-audit.md §2.1 词族 / §3.3 C4·C5·C11·BC1）：
- 孤立（C4）：活跃面节点入度为零且无占位声明（占位闭集：charter 占位桩 / 正文显式
  「未实现·占位·未建」/ retired-names 归属；根件与 docs/architecture/ 为根豁免）
- 多源互检（C5）：路由表 / norm-map / norms 目录 / mode-matrix / skill 计数两两同值
  （互检无基准索引）；任一源缺失降级记因
- 映射恰一（C11）：映射行目标缺 = 断层候选（恰一 = 边表父唯一）
- 叶在位（BC1）：归档 change 声称的产物在 HEAD 仍在
- 候选对池（重叠）：同父目录 shingle 相似 ≥ 阈值——只出候选，[禁止] 判定（语义格）

只读；退出码恒 0（非门禁），`--fail-on-findings` 供沉淀为 checker 后的门禁用法。
纯标准库实现。取值读 `norms/agents-defaults.yaml` `audit.tree_view` 段，缺失降级为内置默认。
"""

import argparse
import collections
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

RE_LINK = re.compile(r"\[[^\]]*\]\(\s*([^)\s#]+?\.md)(?:#[^)\s]*)?\s*\)")
RE_TICK = re.compile(r"`([^`\n]+?\.(?:md|py|yaml|yml|json|ps1|sh|mjs))`")
RE_NORM_REF = re.compile(r"`(?:\./)?(norms/[^`\s]+\.md)`")
INDEX_SOURCES = ("docs/reference/norm-map.md",)
RE_SKILL_COUNT = re.compile(r"([0-9]+)\s*个\s*`aind-\*`\s*skill")
RE_PLACEHOLDER = re.compile(r"未实现|占位|未建")
RE_CHAR = re.compile(r"[^\w\u4e00-\u9fff]+")

ROOT_EXEMPT = ("AGENTS.md", "README.md", "docs/charter.md", "docs/README.md")
ROOT_EXEMPT_PREFIX = ("docs/architecture/",)

DEFAULT_CONFIG = {
    "shingle_similarity": 0.35,
    "shingle_ngram": 3,
    "candidate_pool_cap": 60,
    "scan_scope": ["norms/", "docs/", "skills/", "cli/", "deploy/",
                   "AGENTS.md", "README.md"],
    "exclude": ["dev-notes/", "openspec/", "articles/", ".dsh/"],
}


def _read(p: Path):
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def load_config(root: Path):
    """读取 `audit.tree_view` 段；缺失/损坏降级为内置默认（记 fallback）。"""
    defaults = dict(DEFAULT_CONFIG)
    text = _read(root / "norms" / "agents-defaults.yaml")
    if not text or "tree_view:" not in text:
        return defaults, "fallback"
    cfg = dict(defaults)
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "tree_view:")
    indent = len(lines[start]) - len(lines[start].lstrip())
    scalars = {"shingle_similarity", "shingle_ngram", "candidate_pool_cap"}
    cur_list = None
    for l in lines[start + 1:]:
        if not l.strip():
            continue
        li = len(l) - len(l.lstrip())
        if li <= indent:
            break
        m = re.match(r"\s*([\w_]+):\s*(\S+)", l)
        if m and m.group(1) in scalars:
            key = m.group(1)
            val = m.group(2)
            cfg[key] = float(val) if key == "shingle_similarity" else int(val)
            cur_list = None
            continue
        m = re.match(r"\s*([\w_]+):\s*$", l)
        if m:
            cur_list = m.group(1)
            cfg.setdefault(cur_list, [])
            continue
        m = re.match(r"\s*-\s*\"?([^\"#]+?)\"?\s*(?:#.*)?$", l)
        if m and cur_list:
            cfg[cur_list].append(m.group(1).strip())
    return cfg, "defaults"


def enumerate_nodes(root: Path, cfg: dict) -> list:
    excludes = [x.rstrip("/") for x in cfg["exclude"] if x.strip()]

    def excluded(rel: Path) -> bool:
        parts = rel.parts
        return any(tuple(ex.split("/")) == parts[:len(ex.split("/"))] for ex in excludes)

    nodes = []
    for entry in cfg["scan_scope"]:
        p = root / entry
        if entry.endswith("/"):
            if p.is_dir():
                for f in sorted(p.rglob("*.md")):
                    rel = f.relative_to(root)
                    if not excluded(rel):
                        nodes.append(rel.as_posix())
        elif p.is_file():
            nodes.append(Path(entry).as_posix())
    return sorted(set(nodes))


def _resolve(root: Path, base: Path, target: str):
    t = target.strip().strip("`").split("#")[0].strip()
    if not t or t.startswith(("http://", "https://")):
        return None
    for cand in (root / t, base / t):
        if cand.exists():
            try:
                return cand.relative_to(root).as_posix()
            except ValueError:
                return None
    return None


def build_edges(root: Path, nodes: list) -> tuple:
    node_set = set(nodes)
    pairs = set()
    skill_dirs = []
    sm = root / "skills"
    if sm.is_dir():
        skill_dirs = [d.name for d in sm.iterdir()
                      if d.is_dir() and d.name.startswith("aind-")]
    for src in nodes:
        text = _read(root / src) or ""
        base = (root / src).parent
        index_src = src in INDEX_SOURCES
        for m in RE_LINK.finditer(text):
            t = _resolve(root, base, m.group(1))
            if t in node_set and t != src:
                pairs.add((src, t, "index-mention" if index_src else "md-link"))
        for m in RE_TICK.finditer(text):
            t = _resolve(root, base, m.group(1))
            if t in node_set and t != src:
                pairs.add((src, t, "index-mention" if index_src else "mention"))
        for name in skill_dirs:
            sk = f"skills/{name}/SKILL.md"
            if sk in node_set and src != sk and re.search(
                    rf"(?<![\w-]){re.escape(name)}(?![\w-])", text):
                pairs.add((src, sk, "skill-mention"))
    in_degree = collections.Counter(
        t for s, t, f in pairs if f != "index-mention")
    for n in nodes:
        in_degree.setdefault(n, 0)
    return pairs, dict(in_degree)


def mapping_edges(root: Path, node_set: set):
    gaps, edges, degraded = [], [], None
    p = root / "norms" / "flow" / "AGENTS-docs-flow.md"
    text = _read(p)
    if text is None:
        return gaps, edges, "映射文件缺失（norms/flow/AGENTS-docs-flow.md）"
    lines = text.splitlines()
    hdr = next((i for i, l in enumerate(lines)
                if "必须修改的文档" in l and l.strip().startswith("|")), None)
    if hdr is None:
        return gaps, edges, "映射表头未找到"
    for line in lines[hdr + 1:]:
        if not line.strip().startswith("|"):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        row = cells[0]
        cell = cells[-1]
        if "<" in cell:
            continue  # 占位模式行（如 <YYYY.MM.DD>-<迭代>），非具体路径，不作断层判定
        toks = re.findall(r"[\w.\-/]+\.(?:md|py|yaml|yml|json|ps1|sh|mjs)", cell)
        rem = cell
        for tok in toks:
            rem = rem.replace(tok, " ")
        toks.extend(re.findall(r"(?:[\w.\-]+/)+", rem))
        for t in toks:
            if t.endswith("/"):
                if not (root / t).is_dir():
                    gaps.append({"row": row, "target": t})
                continue
            if t in node_set:
                edges.append((row, t, "mapping"))
            elif not (root / t).exists():
                gaps.append({"row": row, "target": t})
    return gaps, edges, degraded


def config_decl_diff(root: Path, cfg: dict):
    text = _read(root / "openspec" / "config.yaml")
    if text is None:
        return {"declared_missing": [], "existing_undeclared": [],
                "degraded": "openspec/config.yaml 缺失"}
    declared = set(re.findall(r"(?m)^\s{2,6}([A-Za-z][\w-]+/)(?:\s|$)", text))
    skip_top = {x.rstrip("/") for x in cfg["exclude"]}
    existing = {d.name + "/" for d in root.iterdir()
                if d.is_dir() and d.name not in skip_top and not d.name.startswith(".")}
    return {"declared_missing": sorted(declared - existing),
            "existing_undeclared": sorted(existing - declared)}


def orphan_scan(nodes: list, in_degree: dict, root: Path) -> list:
    retired = _read(root / "norms" / "core" / "retired-names.yaml") or ""
    out = []
    for n in nodes:
        if n in ROOT_EXEMPT or n.startswith(ROOT_EXEMPT_PREFIX):
            continue
        deg = in_degree.get(n, 0)
        if deg:
            continue
        text = _read(root / n) or ""
        placeholder = bool(RE_PLACEHOLDER.search(text)) or (n in retired)
        out.append({"node": n, "in_degree": 0, "placeholder": placeholder,
                    "finding": not placeholder})
    return out


def multi_source(root: Path):
    degraded = []
    agents = _read(root / "AGENTS.md")
    if agents is None:
        degraded.append("根 AGENTS.md 缺失，路由源降级")
        s1 = set()
    else:
        s1 = set(RE_NORM_REF.findall(agents))
    norms_dir = root / "norms"
    if norms_dir.is_dir():
        s2 = {p.relative_to(root).as_posix() for p in norms_dir.rglob("*.md")}
    else:
        degraded.append("norms/ 目录缺失")
        s2 = set()
    nm = _read(root / "docs" / "reference" / "norm-map.md")
    if nm is None:
        degraded.append("docs/reference/norm-map.md 缺失")
        s3 = set()
    else:
        s3 = set(RE_NORM_REF.findall(nm))
    diffs = []
    for an, a, bn, b in (("AGENTS.md 路由", s1, "norms/ 目录", s2),
                         ("AGENTS.md 路由", s1, "norm-map", s3),
                         ("norms/ 目录", s2, "norm-map", s3)):
        only_a, only_b = sorted(a - b), sorted(b - a)
        if only_a or only_b:
            diffs.append({"pair": [an, bn], "only_in_a": only_a,
                          "only_in_b": only_b,
                          "detail": f"{an} 独有 {only_a}；{bn} 独有 {only_b}"})
    mm = _read(root / "docs" / "reference" / "mode-matrix.md")
    sm = root / "skills"
    actual = (len([d for d in sm.iterdir()
                   if d.is_dir() and d.name.startswith("aind-")])
              if sm.is_dir() else 0)
    m = RE_SKILL_COUNT.search(mm) if mm else None
    if mm is None or not m:
        degraded.append("mode-matrix 计数声明缺失")
        skill_count = {"declared": None, "actual": actual, "match": None}
    else:
        declared = int(m.group(1))
        skill_count = {"declared": declared, "actual": actual,
                       "match": declared == actual}
    return {"sources_ok": not degraded, "degraded": degraded,
            "diffs": diffs, "skill_count": skill_count}


def _shingles(text: str, n: int) -> set:
    s = RE_CHAR.sub("", text.lower())
    if len(s) < n:
        return {s} if s else set()
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def candidate_pool(nodes: list, root: Path, cfg: dict):
    thr = float(cfg["shingle_similarity"])
    n = int(cfg["shingle_ngram"])
    cap = int(cfg["candidate_pool_cap"])
    by_dir = collections.defaultdict(list)
    for nd in nodes:
        by_dir[str(Path(nd).parent)].append(nd)
    pairs = []
    for d, group in by_dir.items():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                sa = _shingles(_read(root / a) or "", n)
                sb = _shingles(_read(root / b) or "", n)
                if not sa or not sb:
                    continue
                sim = len(sa & sb) / len(sa | sb)
                if sim >= thr:
                    pairs.append({"a": a, "b": b, "similarity": round(sim, 4),
                                  "shared_parent": d})
    pairs.sort(key=lambda p: p["similarity"], reverse=True)
    cap_hit = len(pairs) > cap
    kept = pairs[:cap]
    return {"pairs": kept, "pool_size": len(kept), "pre_cap": len(pairs),
            "cap_hit": cap_hit}


def leaf_presence(root: Path):
    res = {"checked_dirs": 0, "missing": [], "present": []}
    arch = root / "openspec" / "changes" / "archive"
    if not arch.is_dir():
        res["degraded"] = "归档目录缺失（openspec/changes/archive/）"
        return res
    for d in sorted(arch.iterdir()):
        if not d.is_dir():
            continue
        src = d / "tasks.md"
        if not src.exists():
            src = d / "proposal.md"
        text = _read(src)
        if not text:
            continue
        res["checked_dirs"] += 1
        for m in RE_TICK.finditer(text):
            t = m.group(1).strip()
            if "/" not in t or t.startswith(("http", "openspec/changes", ".agents/")):
                continue
            if (root / t).exists():
                res["present"].append(t)
            else:
                res["missing"].append(t)
    res["missing"] = list(dict.fromkeys(res["missing"]))
    res["present"] = list(dict.fromkeys(res["present"]))
    return res


def collect(root: Path, cfg: dict = None) -> dict:
    root = Path(root).resolve()
    if cfg is None:
        cfg, source = load_config(root)
    else:
        source = "override"
    nodes = enumerate_nodes(root, cfg)
    pairs, in_deg = build_edges(root, nodes)
    node_set = set(nodes)
    gaps, m_edges, m_degraded = mapping_edges(root, node_set)
    for _, t, _ in m_edges:
        in_deg[t] = in_deg.get(t, 0) + 1
    view = {
        "root": str(root),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config_source": source,
        "nodes_count": len(nodes),
        "in_degree": [{"target": n, "in_degree": in_deg.get(n, 0)} for n in nodes],
        "edges_count": len(pairs) + len(m_edges),
        "mapping_gaps": gaps,
        "mapping_degraded": m_degraded,
        "config_decl": config_decl_diff(root, cfg),
        "multi_source": multi_source(root),
        "orphans": orphan_scan(nodes, in_deg, root),
        "leaves": leaf_presence(root),
        "candidates": candidate_pool(nodes, root, cfg),
        "snapshot": {"nodes_count": len(nodes),
                     "edges_count": len(pairs) + len(m_edges),
                     "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "nodes": nodes},
    }
    return view


def main():
    ap = argparse.ArgumentParser(description="审计树视图 + 四类结构缺陷扫描（审计，非门禁）")
    ap.add_argument("--root", default=".", help="仓库根（默认当前目录）")
    ap.add_argument("--format", choices=["json", "text"], default="text")
    ap.add_argument("--fail-on-findings", action="store_true",
                    help="存在结构性 finding 时退出码 1（沉淀为 checker 后的门禁用法）")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    view = collect(root)
    orphans = [o for o in view["orphans"] if o["finding"]]
    n_find = len(orphans) + len(view["mapping_gaps"]) + len(view["leaves"]["missing"])

    if args.format == "json":
        print(json.dumps(view, ensure_ascii=False, indent=2))
    else:
        ms = view["multi_source"]
        print(f"节点 {view['nodes_count']}，边 {view['edges_count']}，"
              f"配置源 {view['config_source']}")
        print(f"孤立候选（C4）：{len(orphans)} 条（占位豁免另 {len(view['orphans']) - len(orphans)} 条）")
        for o in orphans:
            print(f"  [孤立] {o['node']}")
        ms_pairs = len(ms["diffs"])
        print(f"多源互检（C5）：{ms_pairs} 组 diff，skill 计数 "
              f"{ms['skill_count']['declared']}/{ms['skill_count']['actual']}"
              f"（match={ms['skill_count']['match']}）")
        for d in ms["diffs"]:
            print(f"  [diff] {d['detail']}")
        print(f"映射断层（C11）：{len(view['mapping_gaps'])} 条")
        for g in view["mapping_gaps"]:
            print(f"  [断层] {g['target']}（行「{g['row']}」）")
        lv = view["leaves"]
        print(f"叶在位（BC1）：核对 {lv['checked_dirs']} 个归档 change，"
              f"缺失 {len(lv['missing'])} 件")
        for m in lv["missing"]:
            print(f"  [叶缺] {m}")
        cd = view["candidates"]
        print(f"候选对池（重叠）：池 {cd['pool_size']}/{cd['pre_cap']}"
              f"（cap_hit={cd['cap_hit']}）——只出候选，语义格判定")
        for p in cd["pairs"][:10]:
            print(f"  [候选] {p['a']} ↔ {p['b']} sim={p['similarity']}")

    findings = bool(orphans or view["mapping_gaps"] or view["leaves"]["missing"])
    sys.exit(1 if (args.fail_on_findings and findings) else 0)


if __name__ == "__main__":
    main()
