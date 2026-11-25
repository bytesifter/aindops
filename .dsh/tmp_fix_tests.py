from pathlib import Path

def patch(rel, pairs, count_check=True):
    p = Path(rel)
    text = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if old not in text:
            if count_check:
                print('MISS', rel, '|', old[:60])
            continue
        text = text.replace(old, new)
    p.write_text(text, encoding='utf-8')
    print('patched', rel)

# 1) templates dev-notes：旧规范路径 -> 分层路径
patch('skills/_shared/templates/dev-notes/design.md', [
    ('`./norms/AGENTS-docs.md` §1.8', '`./norms/core/AGENTS-docs.md` §1.8'),
])
patch('skills/_shared/templates/dev-notes/requirements.md', [
    ('`./norms/AGENTS-docs.md` §1.8', '`./norms/core/AGENTS-docs.md` §1.8'),
    ('`./norms/AGENTS-test.md` §3.1', '`./norms/flow/AGENTS-test-flow.md` §1.1'),
])
patch('skills/_shared/templates/dev-notes/test-plan.md', [
    ('`./norms/AGENTS-test.md` §3.1', '`./norms/flow/AGENTS-test-flow.md` §1.1'),
])

# 2) check_contracts：跳过核心层快照头行
patch('skills/_shared/tests/check_contracts.py', [
    ('    text = path.read_text(encoding="utf-8")\n    if not text.startswith("# "):',
     '    text = path.read_text(encoding="utf-8")\n'
     '    if text.startswith("<!-- andops:snapshot"):\n'
     '        text = text.split("\\n", 1)[1] if "\\n" in text else ""\n'
     '    if not text.startswith("# "):'),
])

# 3) check_base_definition：权威移到 norms/core，报告标准移到 norms/flow
patch('skills/_shared/tests/check_base_definition.py', [
    ('BASE = ROOT / "skills" / "_shared" / "references" / "base-definition.md"',
     'BASE = ROOT / "norms" / "core" / "base-definition.md"'),
    ('REPORT_STANDARDS = [\n'
     '    "and-env-tidy/references/governance-standards.md",\n'
     '    "and-feature-discard/references/discard-standards.md",\n'
     '    "and-feature-admit/references/integration-standards.md",\n'
     '    "and-feature-qualify/references/verify-standards.md",\n'
     ']',
     'REPORT_STANDARDS = [\n'
     '    "norms/flow/governance-standards.md",\n'
     '    "norms/flow/discard-standards.md",\n'
     '    "skills/and-feature-admit/references/integration-standards.md",\n'
     '    "skills/and-feature-qualify/references/verify-standards.md",\n'
     ']'),
    ('    for rel in REPORT_STANDARDS:\n        p = ROOT / "skills" / rel',
     '    for rel in REPORT_STANDARDS:\n        p = ROOT / rel'),
])

# 4) check_verification_pipeline：部署规范新路径 + 层目录引用正则
patch('skills/_shared/tests/check_verification_pipeline.py', [
    ('DEPLOY = ROOT / "norms" / "AGENTS-deploy.md"',
     'DEPLOY = ROOT / "norms" / "flow" / "AGENTS-deploy.md"'),
    ('RE_NORM_REF = re.compile(r"\\./norms/AGENTS-[a-z-]+\\.md")',
     'RE_NORM_REF = re.compile(r"\\./norms/(?:[a-z0-9-]+/)?AGENTS-[a-z-]+\\.md")'),
])

# 5) test_declaration_uniqueness：fixture 落点改为 norms/defaults
patch('skills/_shared/tests/test_declaration_uniqueness.py', [
    ('    (tmp_path / "norms").mkdir(parents=True)\n'
     '    (tmp_path / "norms" / "agents-defaults.yaml").write_text(',
     '    (tmp_path / "norms" / "defaults").mkdir(parents=True)\n'
     '    (tmp_path / "norms" / "defaults" / "agents-defaults.yaml").write_text('),
    ('(root / "norms" / "agents-defaults.yaml").write_text("\ntoolchain:\\n  go: \'1\'\\n", encoding="utf-8")',
     '(root / "norms" / "defaults" / "agents-defaults.yaml").write_text("toolchain:\\n  go: \'1\'\\n", encoding="utf-8")'),
])

# 6) test_check_norms_ref_direction：fixture 规范树按层落点
patch('skills/_shared/tests/test_check_norms_ref_direction.py', [
    ('    nd = tmp_path / "norms"\n    nd.mkdir()\n'
     '    (nd / "AGENTS-article.md").write_text(ARTICLE_MD, encoding="utf-8")\n'
     '    (nd / "AGENTS-docs.md").write_text(',
     '    nd = tmp_path / "norms" / "core"\n    nd.mkdir(parents=True)\n'
     '    (nd / "AGENTS-article.md").write_text(ARTICLE_MD, encoding="utf-8")\n'
     '    (nd / "AGENTS-docs.md").write_text('),
])
