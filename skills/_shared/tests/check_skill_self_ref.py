#!/usr/bin/env python3
"""skill 自引用探测：报出「skill 内测试写死 skill 目录路径」。

不变式（**不依赖 skill 名清单**，对任何改名都有效）：

- **I3 自引用写死**：`skills/aind-*/tests/*.test.sh` 内 [禁止] 出现 `skills/aind-*`
  形式的 **skill 目录路径字面量**（无论指向自身还是他者）；[必须] 由自身位置推导：

      HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
      SKILL="$(cd "${HERE}/.." && pwd)"
      RFILE="${SKILL}/scripts/provision/configure-k8s.sh"

  （写死 skill 名后，任何一次 skill 改名都会让测试指向不存在的目录。本仓实测：改名后
   2 个新增测试即因此双红（`grep: .../skills/aind-machine/...: No such file or directory`），
   另有 7 处只是被 git 的目录改名顺带映射过去——下次改名同样会断。）

射程：仅 `skills/aind-*/tests/*.test.sh`（源树）。`.opencode/` 副本由 `aind update` 派生，
其一致性由 `check_skill_copy_sync.py` 守护，不在本探测范围。`.py` 用例里以**假名**做的
断言夹具（如 `skills/aind-foo/`）不在此射程——故不误伤。

0 处命中 -> 退出 0；否则打印命中项并退出 1。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TAG = "[skill-self-ref]"

# skill 目录路径字面量：`skills/and-<名>`（覆盖 `${ROOT}/skills/aind-x` 与 `.opencode/skills/aind-x`）
PATTERN = re.compile(r"skills/aind-[a-z0-9-]+")


def hardcoded_skill_refs(root: Path) -> list[str]:
    """I3：返回「`aind-*` 的测试里写死 skill 目录路径」的命中项（`相对路径:行号: 内容`）。"""
    out: list[str] = []
    base = root / "skills"
    if not base.is_dir():
        return out
    for skill in sorted(base.iterdir()):
        if not skill.is_dir() or not skill.name.startswith("aind-"):
            continue
        tests = skill / "tests"
        if not tests.is_dir():
            continue
        for f in sorted(tests.glob("*.test.sh")):
            for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if PATTERN.search(line):
                    rel = str(f.relative_to(root)).replace("\\", "/")
                    out.append(f"{rel}:{i}: {line.strip()}")
    return out


def main() -> int:
    hits = hardcoded_skill_refs(ROOT)
    for h in hits:
        print(f"{TAG} 写死 skill 路径：{h}")
    print(f"{TAG} 自引用探测：{len(hits)} 处命中")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
