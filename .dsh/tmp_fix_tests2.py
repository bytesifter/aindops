from pathlib import Path

def patch(rel, pairs):
    p = Path(rel)
    t = p.read_text(encoding='utf-8')
    for old, new in pairs:
        if old not in t:
            print('MISS', rel, '|', old[:70])
            continue
        t = t.replace(old, new)
    p.write_text(t, encoding='utf-8')
    print('patched', rel)

# check_norms：跨层引用正则支持层目录
patch('skills/_shared/tests/check_norms.py', [
    ('RE_NORM_REF = re.compile(r"(?:\\.\\.\\/AGENTS\\.md|\\.\\/AGENTS\\.md|\\.\\/norms\\/AGENTS-[a-z-]+\\.md)")',
     'RE_NORM_REF = re.compile(r"(?:\\.\\.\\/AGENTS\\.md|\\.\\/AGENTS\\.md|\\.\\/norms\\/(?:[a-z0-9-]+\\/)?AGENTS-[a-z-]+\\.md)")'),
])

# 核心契约：§3.2 锚改指 flow 文件
patch('norms/core/evidence-contract.md', [
    ('`../../norms/core/AGENTS-test.md` §1.1 / §3.2',
     '`../../norms/core/AGENTS-test.md` §1.1；证据形状见 `../../norms/flow/AGENTS-test-flow.md` §1.2'),
    ('`../../norms/core/AGENTS-test.md`（§1.1 / §3.2）',
     '`../../norms/core/AGENTS-test.md`（§1.1）、`../../norms/flow/AGENTS-test-flow.md`（§1.2）'),
])
patch('norms/core/gate-rubric.md', [
    ('`../../../norms/core/AGENTS-test.md` §1.3 / §3.2',
     '`../../../norms/core/AGENTS-test.md` §1.3；证据形状见 `../../../norms/flow/AGENTS-test-flow.md` §1.2'),
])

# qualify-report 模板：补引用基准 + 明确跨文件引用
patch('skills/_shared/templates/qualify-report.md', [
    ('本模板是**验证报告（qualify-report）结构的唯一权威**',
     '> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。\n\n本模板是**验证报告（qualify-report）结构的唯一权威**'),
    ('change 完整性三态判定与理由按 verify-standards §二',
     'change 完整性三态判定与理由按 `skills/and-feature-qualify/references/verify-standards.md` §二'),
    ('按 verify-standards §二 执行并留痕',
     '按 `skills/and-feature-qualify/references/verify-standards.md` §二 执行并留痕'),
    ('（判据 `AGENTS-deploy.md` §九 机器指针格式）',
     '（判据 `./norms/flow/AGENTS-deploy.md` §九 机器指针格式）'),
    ('advisory 非阻断，verify-standards §二 末段',
     'advisory 非阻断，`skills/and-feature-qualify/references/verify-standards.md` §二 末段'),
])

# 测试期望与 fixture 路径
patch('skills/_shared/tests/test_check_verification_pipeline.py', [
    ('    assert c.pair_anchor_refs(line) == [\n        ("./norms/core/AGENTS-test.md", "3.2"),\n        ("./norms/flow/AGENTS-deploy.md", "九"),\n    ]',
     '    assert c.pair_anchor_refs(line) == [\n        ("./norms/flow/AGENTS-test-flow.md", "1.2"),\n        ("./norms/flow/AGENTS-deploy.md", "九"),\n    ]'),
])
patch('skills/_shared/tests/test_declaration_uniqueness.py', [
    ('(root / "norms" / "agents-defaults.yaml").write_text("toolchain:\\n  go: \'1\'\\n", encoding="utf-8")',
     '(root / "norms" / "defaults" / "agents-defaults.yaml").write_text("toolchain:\\n  go: \'1\'\\n", encoding="utf-8")'),
])
