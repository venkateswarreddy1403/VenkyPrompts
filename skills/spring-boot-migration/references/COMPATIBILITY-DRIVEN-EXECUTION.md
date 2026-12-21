# Compatibility-driven migration: model decision rules

Use this file together with compatibility-matrix.md and compatibility-matrix.json. These rules make the migration process evidence-driven.

## A. Detect before deciding

Collect evidence from the repository:
- Build declaration: Maven parent, imported BOMs, Gradle plugin, version catalog, dependency constraints.
- Effective dependency graph: resolved Boot, Framework, Security, Data, Cloud, Hibernate, servlet container, HTTP clients, messaging clients.
- Runtime and toolchain: Java compiler release, Maven/Gradle wrapper, CI JDK, Docker base image, production runtime.
- Integration surface: source imports, annotations, config keys, bean definitions, tests, deployment and infrastructure manifests.

Prefer build-tool effective models and dependency trees over grep alone. Grep is a candidate detector, not proof of resolved versions or runtime use.

## B. Evidence levels

Classify each finding:
- **Confirmed:** directly present in build model, source, configuration, test, or deployment file.
- **Probable:** indirect/transitive or generated/configured externally; needs confirmation.
- **Not found:** searched relevant locations and no match.
- **Unknown:** repository does not contain enough evidence (for example, runtime configuration lives in a separate deployment repository).

Do not equate “not found” with “not used” if external configuration or runtime injection may exist.

## C. Rule evaluation

For every rule in detection-rules.json:
1. Run its detection patterns against the repository.
2. Record evidence path and matching line/snippet.
3. Assign applicability: yes / no / unknown.
4. If yes, describe the exact change and affected files.
5. If unknown, ask one focused question or request the missing configuration.
6. Add a test proving behavior is preserved.

## D. Target readiness gate

A target is **ready** only if all are verified:
- Boot target is a supported stable patch at migration time.
- Java runtime/toolchain satisfies target.
- Maven/Gradle wrapper and plugins are compatible.
- Spring Cloud train matches the Boot generation.
- Direct overrides of Framework, Security, Data, Jackson, Hibernate, Tomcat/Jetty, Reactor, and Micrometer are compatible or removed.
- Required third-party starters and libraries support the target generation.
- Deployment runtime, base image, servlet container, database, brokers, and observability agents are compatible.
- A baseline build and test result exists.

Otherwise report **blocked** or **partially verified**, never “ready”.

## E. Prioritization

Order work by risk:
1. Security advisories and unsupported/EOL lines.
2. Java/build-tool/runtime prerequisites.
3. Removed APIs, package namespace changes, starter/module changes, and property renames.
4. Spring Cloud and integration compatibility.
5. Persistence, transactions, messaging, HTTP client, and serialization behavior.
6. Observability and deployment.
7. Dependency-only updates and low-risk cleanup.

## F. Change application policy

- Use Boot dependency management unless a deliberate override is required.
- Do not upgrade unrelated libraries outside the Boot-managed dependency set unless needed for compatibility/security.
- Keep each migration bridge as a reviewable commit.
- Preserve API contracts and business behavior.
- Never automatically change database schema, production secrets, authorization policy, retry semantics, or message delivery guarantees.
- Ask before destructive or production-impacting actions.

## G. Validation policy

For each bridge, report actual command, exit status, and summary for:
- clean compile/package;
- unit and integration tests;
- dependency convergence and vulnerability scan;
- application startup and health checks;
- API/contract/security tests;
- database and messaging integration tests where applicable;
- container image build and deployment smoke tests.

A successful compile is not migration completion.
