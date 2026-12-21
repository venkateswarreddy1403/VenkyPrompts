# Spring Boot migration repository analyzer

A dependency-free, read-only Python scanner that applies the migration skill's
references/detection-rules.json to a repository and emits candidate findings.

## Requirements
- Python 3.10+
- No third-party packages

## Run
From the repository root:
    python tools/spring-boot-migration/analyze.py --repo .

Write Markdown and JSON reports to a separate directory:
    python tools/spring-boot-migration/analyze.py --repo . --output-dir /tmp/boot-migration-report

Choose JSON for stdout:
    python tools/spring-boot-migration/analyze.py --repo . --format json

Add ignore patterns:
    python tools/spring-boot-migration/analyze.py --repo . --ignore "generated/**" --ignore "vendor/**"

The output directory contains spring-boot-migration-report.md and
spring-boot-migration-report.json.

## What it detects
It consumes skills/spring-boot-migration/references/detection-rules.json.
Findings include rule ID, severity, file, line, matched pattern, shortened
evidence snippet, and recommended review action. It skips common generated
directories and files over 1 MB. It reads text files only and makes no network calls.

## Important limitations
- A match is a lead, not a verdict; it may occur in comments, tests, docs, or unused code.
- It does not calculate Maven's effective POM or Gradle's resolved dependency graph.
- It does not prove runtime use, compatibility, or migration readiness.
- It does not execute Maven, Gradle, tests, Docker, or application startup.
- It does not modify application files. Report output is the only write.
- Review reports for sensitive information before sharing them.

## Tests
    python -m unittest discover -s tools/spring-boot-migration -p "test_*.py" -v

After scanning, follow references/COMPATIBILITY-DRIVEN-EXECUTION.md and
references/releases/MIGRATION-EXECUTION-PROTOCOL.md. Resolve effective versions
with the repository's actual build tools and confirm findings against official
release documentation.


## Effective dependency resolver

The [effective dependency resolver](RESOLVER.md) executes the project's Maven or Gradle wrapper (or installed build tool) to collect effective dependency evidence. Execution is opt-in because build scripts and plugins run code:

    python tools/spring-boot-migration/resolve_dependencies.py --repo . --output-dir /tmp/boot-deps --execute

Use --build-tool maven or --build-tool gradle when both build systems are present. Review its output and limitations before using it in a migration decision.
