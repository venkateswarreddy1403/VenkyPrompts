#!/usr/bin/env python3
"""Read-only static evidence scanner for Spring Boot migration planning."""
from __future__ import annotations
import argparse, fnmatch, json, re, sys
from collections import Counter
from pathlib import Path
from typing import Any

IGNORED_DIRS = {".git", ".gradle", ".idea", ".venv", "venv", "node_modules", "target", "build", "dist", "out", "coverage", "__pycache__"}
TEXT_SUFFIXES = {".xml", ".gradle", ".kts", ".toml", ".properties", ".yml", ".yaml", ".java", ".kt", ".groovy", ".scala", ".py", ".sh", ".bash", ".bat", ".cmd", ".json", ".conf", ".cfg", ".txt", ".md", ".sql"}
SPECIAL_NAMES = {"Dockerfile", "Jenkinsfile", "Makefile", "pom.xml"}
MAX_FILE_BYTES = 1_000_000
MAX_FINDINGS = 10_000
SECRET_RE = re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key|access[_-]?key)(\s*[:=]\s*)([^\s,;]+)")

def is_ignored(path: Path, root: Path, extra: set[str]) -> bool:
    rel = path.relative_to(root).as_posix()
    if set(path.relative_to(root).parts) & IGNORED_DIRS:
        return True
    return any(fnmatch.fnmatch(rel, pat) or rel == pat for pat in extra)

def matches_inspect(rel: str, patterns: list[str]) -> bool:
    for pat in patterns:
        if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(rel, "*/" + pat):
            return True
        if pat.startswith("**/") and fnmatch.fnmatch(rel, pat[3:]):
            return True
        if pat.endswith("/**") and rel.startswith(pat[:-3].rstrip("/") + "/"):
            return True
        if pat.endswith("*") and rel.startswith(pat[:-1]):
            return True
    return False

def safe_snippet(line: str, limit: int = 220) -> str:
    value = SECRET_RE.sub(lambda m: m.group(1) + m.group(2) + "[REDACTED]", line.strip())
    return value[:limit] + ("…" if len(value) > limit else "")

def load_rules(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1 or not isinstance(data.get("rules"), list):
        raise ValueError("Expected detector rules schemaVersion 1 with rules[].")
    for rule in data["rules"]:
        for key in ("id", "category", "severity", "patterns", "inspect", "action"):
            if key not in rule:
                raise ValueError("Detector rule missing required field: " + key)
    return data

def analyze(root: Path, rules_data: dict[str, Any], extra_ignores: set[str] | None = None) -> dict[str, Any]:
    root = root.resolve()
    extra_ignores = extra_ignores or set()
    findings, scanned, skipped_large = [], 0, 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or is_ignored(path, root, extra_ignores):
            continue
        rel = path.relative_to(root).as_posix()
        if path.name not in SPECIAL_NAMES and path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                skipped_large += 1
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        scanned += 1
        for rule in rules_data["rules"]:
            if not matches_inspect(rel, rule["inspect"]):
                continue
            patterns = [p for p in rule["patterns"] if isinstance(p, str) and p]
            for line_no, line in enumerate(lines, 1):
                matched = [p for p in patterns if p.casefold() in line.casefold()]
                if matched:
                    findings.append({"rule_id": rule["id"], "category": rule["category"], "severity": rule["severity"], "file": rel, "line": line_no, "matched_patterns": matched, "evidence": safe_snippet(line), "action": rule["action"], "confidence": "candidate"})
                    if len(findings) >= MAX_FINDINGS:
                        break
            if len(findings) >= MAX_FINDINGS:
                break
        if len(findings) >= MAX_FINDINGS:
            break
    severity, by_rule = Counter(f["severity"] for f in findings), Counter(f["rule_id"] for f in findings)
    return {"schemaVersion": 1, "scan": {"repository": str(root), "files_scanned": scanned, "large_files_skipped": skipped_large, "finding_limit": MAX_FINDINGS, "truncated": len(findings) >= MAX_FINDINGS, "mode": "read-only static text scan"}, "summary": {"total_findings": len(findings), "by_severity": dict(severity), "by_rule": dict(by_rule)}, "findings": findings, "limitations": ["Matches are candidate evidence, not confirmed defects or proof of usage.", "Maven/Gradle effective dependency graphs and property interpolation are not resolved.", "Custom build logic, generated sources, binary files, and oversized files may be missed.", "No build, tests, startup, network calls, or application-file modifications are performed.", "Review evidence in context; do not blanket-replace javax packages with jakarta."]}

def markdown_report(report: dict[str, Any]) -> str:
    scan, summary = report["scan"], report["summary"]
    out = ["# Spring Boot migration repository scan", "", "- Repository: " + scan["repository"], "- Files scanned: **" + str(scan["files_scanned"]) + "**", "- Candidate findings: **" + str(summary["total_findings"]) + "**", "- Large files skipped: " + str(scan["large_files_skipped"]), "- Mode: " + scan["mode"], "", "## Severity summary", "", "| Severity | Candidate matches |", "|---|---:|"]
    for level in ("critical", "high", "medium", "low"):
        out.append("| " + level.title() + " | " + str(summary["by_severity"].get(level, 0)) + " |")
    out += ["", "## Findings", ""]
    if not report["findings"]:
        out.append("No detector patterns matched. This does not prove migration readiness.")
    for f in report["findings"]:
        out += ["### " + f["rule_id"] + " — " + f["severity"].upper(), "", "- Evidence: " + f["file"] + ":" + str(f["line"]), "- Matched patterns: " + ", ".join(f["matched_patterns"]), "- Candidate line: " + f["evidence"], "- Review action: " + f["action"], ""]
    out += ["## Limitations", ""]
    out.extend("- " + item for item in report["limitations"])
    out += ["", "## Next steps", "", "1. Resolve effective Boot, Java, Spring Cloud, and dependency versions with the project's build tools.", "2. Review each evidence line and remove false positives from the migration inventory.", "3. Compare confirmed touchpoints with release notes and the compatibility matrix.", "4. Run the project's normal build and tests separately; this scanner does not run them.", ""]
    if scan["truncated"]:
        out.insert(6, "> Warning: finding limit reached; report is incomplete.")
    return "\n".join(out)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--rules", type=Path)
    parser.add_argument("--format", choices=("markdown", "json", "both"), default="markdown")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--ignore", action="append", default=[])
    args = parser.parse_args()
    here = Path(__file__).resolve()
    candidates = [here.parents[2] / "skills/spring-boot-migration/references/detection-rules.json", here.parents[1] / "references/detection-rules.json"]
    rules_path = args.rules or next((p for p in candidates if p.is_file()), candidates[0])
    try:
        report = analyze(args.repo, load_rules(rules_path), set(args.ignore))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    md, js = markdown_report(report), json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "spring-boot-migration-report.md").write_text(md, encoding="utf-8")
        (args.output_dir / "spring-boot-migration-report.json").write_text(js, encoding="utf-8")
        print("Wrote reports to " + str(args.output_dir.resolve()))
    elif args.format == "markdown":
        print(md)
    elif args.format == "json":
        print(js, end="")
    else:
        print(md + "\n--- JSON REPORT ---\n" + js, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
