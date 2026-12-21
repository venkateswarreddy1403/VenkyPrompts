# Effective dependency resolver

The resolver complements the read-only text scanner by asking the project's actual build tool for dependency information.

## Requirements

- Python 3.10+
- Maven or Gradle wrapper (preferred), or an installed executable
- A trusted checkout and permission to execute its build scripts/plugins

## Run

Maven:
    python tools/spring-boot-migration/resolve_dependencies.py --repo . --build-tool maven --output-dir /tmp/boot-deps --execute

Gradle:
    python tools/spring-boot-migration/resolve_dependencies.py --repo . --build-tool gradle --output-dir /tmp/boot-deps --execute

Auto-detect a single build system:
    python tools/spring-boot-migration/resolve_dependencies.py --repo . --output-dir /tmp/boot-deps --execute

Increase the per-command timeout:
    python tools/spring-boot-migration/resolve_dependencies.py --repo . --output-dir /tmp/boot-deps --timeout 600 --execute

## Outputs

- effective-dependencies.json: command, exit status, duration, output, scope, and limitations.
- effective-dependencies.md: readable command transcript.
- Maven additionally writes maven-effective-pom.xml and maven-dependency-tree.txt when those commands succeed.

Gradle dependency reports are collected for runtimeClasspath, compileClasspath, and testRuntimeClasspath for projects discovered from the Gradle project listing, plus buildEnvironment. Custom configurations may need additional inspection. Maven profiles and Gradle properties affect the graph; repeat resolution with the same options used by CI and production.

## Safety and limits

- The --execute flag is mandatory because Maven/Gradle build scripts and plugins execute code. Use a trusted isolated checkout.
- The tool uses argument arrays and does not invoke a shell. It does not sandbox build scripts.
- It does not edit project files, change versions, run tests, start the app, or perform the migration.
- A resolved graph is evidence, not a compatibility verdict or proof that migration is complete.
- Review generated reports before sharing; common key/value secrets and selected XML secret tags are redacted, but redaction cannot guarantee that every secret format is detected.
- Use the AI migration skill to interpret the resolved graph, plan each version hop, make targeted changes, and run validation. Never treat a zero exit code from dependency inspection as migration success.

## Tests

    python -m unittest discover -s tools/spring-boot-migration -p "test_*.py" -v
