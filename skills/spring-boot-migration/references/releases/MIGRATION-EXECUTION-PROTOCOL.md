# AI execution protocol: Spring Boot 3.5 → 4.2.1

This document tells an AI coding agent how to use this reference set to plan and execute a real repository migration. It is an execution procedure, not permission to make unreviewed production changes.

## 1. Establish the real source and target

Before editing:
- Inspect `pom.xml`, Gradle settings/build files, wrapper versions, Java toolchain, CI workflows, Dockerfiles, deployment manifests, and runtime configuration.
- Resolve the effective Spring Boot version, not just the parent/plugin declaration. Inspect dependency overrides, BOM imports, direct Spring Framework/Security/Data versions, and plugin versions.
- Record Java, Maven/Gradle, Spring Cloud, servlet container, database, messaging, cache, and test infrastructure versions.
- Ask for the target only if it cannot be inferred from the user's request. If asked for “latest LTS”, explain Spring Boot has no official LTS label; resolve the latest supported stable line using the official support page and release feed.

## 2. Read references in this order

1. [Release index](README.md) and the patch-history page(s) for the source and target lines.
2. [Compatibility matrix](../compatibility-matrix.md) and machine-readable [compatibility data](../compatibility-matrix.json).
3. [Compatibility-driven execution rules](../COMPATIBILITY-DRIVEN-EXECUTION.md) and [repository detection rules](../detection-rules.json).
4. [Common migration playbook](../common-migration-playbook.md).
5. The relevant version bridge(s): 3.5→4.0, 4.0→4.1, and/or 4.1→4.2.
6. Official release pages linked from patch histories for any relevant security, behavior, API, property, or dependency change.

Do not read only the latest patch entry. The migration window includes all intervening GA releases. Conversely, do not apply every historical bug fix mechanically; first establish whether the application uses the affected feature.

## 3. Build an application-specific impact matrix

For each relevant upstream change, record:
- Release and issue/CVE identifier.
- Change class: breaking/removal, deprecation, behavior/default change, security, API, configuration/property, dependency, test/build, operational.
- Affected application component/file and evidence found in the repository.
- Required action: code/config/dependency/test/operations/no action.
- Risk and rollback consideration.
- Validation evidence required.

Mark items as **Not applicable** only after checking the codebase/configuration/dependency tree. Do not silently skip uncertain items.

## 4. Execute incrementally

- Start from a clean branch and capture baseline build/test results.
- Resolve deprecations and unsupported dependency overrides before crossing a major version.
- Upgrade one documented bridge at a time. Do not jump directly from 3.5 to 4.2 unless the official migration guidance explicitly permits it.
- Align Java and build-tool versions with the target release's requirements.
- Let Spring Boot manage its supported dependency set wherever possible. Remove unnecessary explicit versions; keep justified overrides documented.
- Make the smallest coherent change set. Avoid unrelated refactors.
- After each bridge, compile, run focused tests, run the full suite, inspect startup logs/condition evaluation, and validate external contracts.

## 5. Required validation gates

At minimum:
- Clean compile/package and dependency convergence.
- Unit and integration tests, including Testcontainers where applicable.
- MVC/WebFlux route, serialization, validation, exception, and security behavior.
- Authentication/authorization, OAuth2/JWT, CORS/CSRF, and actuator exposure.
- Database schema/migrations, transactions, repositories, pagination, and query behavior.
- Feign/HTTP client timeouts, retries, error decoding, TLS, connection pools, and downstream contract compatibility.
- Kafka/RabbitMQ/Pulsar delivery, retry, ordering, dead-letter, and transaction behavior if used.
- Redis/cache serialization, TTL, eviction, and failure behavior if used.
- Metrics, tracing, logs, health/readiness/liveness, and dashboards.
- Container image build, startup, graceful shutdown, probes, resource limits, and deployment rollback.
- Security/dependency vulnerability scan.

Do not claim success from compilation alone. Record commands and actual outcomes; do not invent test results.

## 6. Completion report

Return:
1. Source and target versions and why the target is supported.
2. Files changed and categorized migration changes.
3. Relevant release-note items addressed, not applicable, or deferred.
4. Build/test/security/deployment checks with pass/fail and evidence.
5. Remaining risks, manual actions, and rollback plan.
6. Any upstream release notes that require human review.

## 7. Safety rules

- Never invent release facts, property names, API replacements, or compatibility guarantees.
- Do not silently alter business logic, endpoint contracts, database schema, auth policy, or message semantics.
- Do not suppress failing tests or downgrade assertions to make a migration green.
- Do not remove a dependency until its usage and transitive consumers are checked.
- Ask before destructive data changes, production deployment, credential changes, or irreversible operations.
- If an official release note is ambiguous, preserve the uncertainty and request a human decision rather than guessing.
