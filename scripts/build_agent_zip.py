"""판별로 필요한 파일만 골라 dist/ 에 zip 을 만든다.

zip 안에서는 판의 에이전트 파일이 AGENTS.md 라는 이름으로 들어간다.

사용 예:
    python scripts/build_agent_zip.py --all
    python scripts/build_agent_zip.py --integrated --structured
"""
import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

COMMON = ["okf", "domain_knowledge"]

EDITIONS = {
    "scenario": {
        "agents": "AGENTS-scenario.md",
        "label": "scenario",
        "paths": COMMON + [
            "skills/sql-query",
            "sub-agents/term-grounding",
            "sub-agents/schema-linker",
            "sub-agents/topdown-hypothesizer",
            "sub-agents/bottomup-anomaly-explorer",
            "sub-agents/explanation-checker",
            "skills/topdown-scenario-generation",
            "skills/bottomup-scenario-generation",
            "skills/variant-scenario-generation",
            "skills/scenario-validation",
            "skills/audit-report",
        ],
    },
    "integrated": {
        "agents": "AGENTS.md",
        "label": "freestyle + t2s (통합)",
        "paths": COMMON + [
            "skills/sql-query",
            "sub-agents/term-grounding",
            "sub-agents/schema-linker",
            "sub-agents/explanation-checker",
            "skills/freestyle-scenario-generation",
            "skills/scenario-validation",
            "skills/audit-report",
        ],
    },
    "structured": {
        "agents": "AGENTS-structured.md",
        "label": "structured",
        "paths": COMMON + [
            "skills/sql-query",
            "sub-agents/term-grounding",
            "sub-agents/index-matcher",
            "sub-agents/compare-worker",
            "skills/structured-unstructured-comparison",
        ],
    },
    "question": {
        "agents": "AGENTS-question.md",
        "label": "question",
        "paths": ["okf"] + [
            "skills/topdown-question-generation",
            "skills/bottomup-question-generation",
            "skills/variant-question-generation",
            "skills/freestyle-question-generation",
            "skills/drilldown-question-generation",
        ],
    },
    "email": {
        "agents": "AGENTS-email.md",
        "label": "email",
        "paths": ["okf", "skills/explanation-request-email"],
    },
    "clarification": {
        "agents": "AGENTS-clarification.md",
        "label": "clarification",
        "paths": COMMON + [
            "sub-agents/check-lister",
            "sub-agents/check-verifier",
            "skills/clarification-evaluation",
        ],
    },
}

SKIP_DIRS = {"__pycache__", ".git", ".ipynb_checkpoints"}
SKIP_FILES = {".DS_Store"}


def iter_files(base: Path):
    if base.is_file():
        yield base
        return
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        if p.name in SKIP_FILES or any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def build(name: str) -> Path:
    spec = EDITIONS[name]
    agents = ROOT / spec["agents"]
    if not agents.is_file():
        raise FileNotFoundError(f"에이전트 파일이 없다: {spec['agents']}")

    DIST.mkdir(exist_ok=True)
    out = DIST / f"agent_{name}.zip"
    missing, count = [], 0

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(agents, "AGENTS.md")
        count += 1
        for rel in spec["paths"]:
            base = ROOT / rel
            if not base.exists():
                missing.append(rel)
                continue
            for f in iter_files(base):
                zf.write(f, f.relative_to(ROOT).as_posix())
                count += 1

    print(f"[{spec['label']}] {out.relative_to(ROOT)}  파일 {count}개")
    for rel in missing:
        print(f"  - 없음(건너뜀): {rel}")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="판별 에이전트 zip 만들기 (dist/ 에 저장)")
    parser.add_argument("--all", action="store_true", help="모두 만들기")
    for name, spec in EDITIONS.items():
        parser.add_argument(f"--{name}", action="store_true", help=f"{spec['label']} 만")
    args = parser.parse_args(argv)

    targets = list(EDITIONS) if args.all else [n for n in EDITIONS if getattr(args, n)]
    if not targets:
        parser.print_help()
        return 1

    failed = 0
    for name in targets:
        try:
            build(name)
        except FileNotFoundError as e:
            print(f"[{name}] 실패: {e}")
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
