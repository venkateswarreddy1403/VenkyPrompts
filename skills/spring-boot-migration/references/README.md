# Spring Boot Migration Handbook

This folder is designed to be useful **without an internet connection**. The migration notes below explain the engineering work in practical terms: what to inspect, why a change matters, how to update a typical service, and how to prove that behavior has been preserved.

The notes are original technical explanations and checklists, not a reproduction of Spring's documentation. Release-specific details can change between patch releases. Before a real migration, confirm the exact target version's requirements and release notes when access is available. If external links are blocked, use the procedures, code patterns, commands, and validation checklists in these files; defer any release-specific uncertainty rather than guessing.

## Read in this order

1. [Common migration playbook](common-migration-playbook.md) — Java/build tools, dependency management, Spring ecosystem, REST/BFF integrations, databases, messaging, tests, CI/CD, containers, observability, security, rollback.
2. [Spring Boot 3.5.x to 4.0.x](3.5-to-4.0.md) — major-version migration, Framework 7 / Jakarta EE 11 transition, modularization and compatibility checks.
3. [Spring Boot 4.0.x to 4.1.x](4.0-to-4.1.md) — minor-version upgrade workflow and integration checks.
4. [Spring Boot 4.1.x to 4.2.x](4.1-to-4.2.md) — minor-version upgrade workflow, client migration considerations and regression checks.

## How to use this handbook

- Start from the latest patch of your current major/minor line.
- Make the existing application build and test successfully before changing versions.
- Change one migration hop at a time. Do not jump several major versions in one unreviewed edit.
- Use the Spring Boot dependency management/BOM. Do not independently upgrade every Spring library to its newest version.
- Search the whole repository, not only src/main/java: build files, tests, YAML/properties, Dockerfiles, Helm charts, CI pipelines, scripts and deployment manifests all matter.
- Keep a written record of every incompatible API, property, dependency, behavior change and decision.
- Run tests and package the application after each logical group of changes.
- Never remove a security control, validation rule, test or production safeguard just to make the build green.

## Release snapshot recorded by the author

A documentation snapshot checked on **2026-12-21** identified Spring Boot 4.2.1 as the latest stable GA release (released 2026-12-18). This is historical context only. It is not a permanent target recommendation and must not be used as a substitute for checking the version required by a real project.

Spring Boot does not formally label a release "LTS" in the conventional product sense. When someone asks for the latest LTS, clarify that you are selecting the latest supported stable release and explain the applicable support policy.

## Offline-first rule

The files intentionally contain the working explanation rather than depending on a link. Optional URLs may be kept in a separate source list for later verification, but a blocked URL must never make the migration procedure unusable.

## Suggested migration record

For each service, record:
- Current and target Spring Boot versions.
- Java runtime and build tool versions.
- Spring Cloud release train, if used.
- Database, driver, ORM, cache and messaging versions.
- All third-party starters and their compatibility status.
- Changed classes, imports, properties and dependencies.
- Build/test/package results and unresolved risks.
- Deployment, monitoring and rollback plan.


## Release history

See [all GA patch releases from 3.5.0 to 4.2.1](releases/README.md) and the [AI migration execution protocol](releases/MIGRATION-EXECUTION-PROTOCOL.md).


## Repository analyzer

The optional read-only static analyzer is documented in
[tools/spring-boot-migration/README.md](../../../../tools/spring-boot-migration/README.md).
It applies `detection-rules.json` to source/build/config files and emits
candidate findings with file/line evidence. It is a triage aid only: it does
not resolve effective dependency graphs or replace the compatibility audit.
