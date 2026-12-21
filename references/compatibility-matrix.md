# Compatibility and target-selection matrix

**Verified snapshot:** 2026-12-21. Treat this as a baseline, not a substitute for checking the live official pages during each migration.

## Current target baseline: Spring Boot 4.2.x

| Dimension | Verified 4.2.x baseline | Migration implication |
|---|---|---|
| Spring Boot patch | 4.2.1 is available in the official Spring project/release announcements | Prefer the latest supported 4.2.x patch, not 4.2.0 |
| Java | Java 17 minimum; supported through Java 27 in the current 4.2.0 system requirements | Confirm deployed JDK, compiler toolchain, test runtime, and container JRE |
| Spring Framework | 7.1.x | Remove manually pinned incompatible Framework artifacts; prefer Boot dependency management |
| Maven | 3.6.3 or later | Use the repository wrapper and check plugins separately |
| Gradle | 8.x (8.14 or later) and 9.x | Check wrapper, convention plugins, and plugin compatibility |
| Servlet stack | Tomcat 11.0.x or Jetty 12.1.x; Servlet 6.1+ | Validate container, filters, servlet APIs, and external servlet deployment |
| Native image | GraalVM 25 or later; Native Build Tools 1.1.x | Validate native build toolchain separately |
| Spring Cloud | 2026.0.x generation | Use the Spring Boot ↔ Spring Cloud compatibility mapping; do not mix trains |
| Spring Security | 7.2.x generation | Review Security 7 migration guidance and custom DSL/configuration |
| Spring Data | 2026.1.x generation | Validate repository APIs, Hibernate/JPA, drivers, and database dialects |
| Spring Kafka | 4.2.x generation | Validate Kafka client, broker, serializers, listener semantics, and retry behavior |
| Spring AMQP | 4.2.x generation | Validate RabbitMQ client/broker and listener/retry behavior |

Official references:
- https://spring.io/projects/spring-boot/
- https://docs.spring.io/spring-boot/system-requirements.html
- https://spring.io/projects/generations/
- https://spring.io/projects/spring-cloud
- https://github.com/spring-projects/spring-boot/wiki/Supported-Versions

## Release-line policy

- 3.5.x is the recommended stabilization line before a 4.x migration when starting from earlier Boot 3.x releases.
- 4.0.x reached the end of open-source support at 4.0.11 (2026-12-17). Do not select 4.0.x for a new migration target unless commercial support or a constrained compatibility requirement justifies it.
- 4.1.x and 4.2.x have later patch releases in the current official release feed. Verify their current OSS support windows and patch levels before selecting one.
- 4.2.1 is the latest stable GA version identified on 2026-12-21, but target it only if dependencies, platform, JDK, build plugins, and Spring Cloud generation are compatible.

## Mandatory compatibility checks

A model must not infer compatibility from the Spring Boot version alone. Check:
1. Java compiler release/toolchain, test JVM, production JVM, container image, native-image toolchain.
2. Maven/Gradle wrapper, parent/plugin versions, annotation processors, Kotlin plugin, code generators, test plugins.
3. Spring Cloud train, Framework, Security, Data, Kafka, AMQP, Batch, Integration, GraphQL, Session, LDAP.
4. Feign, Resilience4j, OpenAPI generators, database drivers, Hibernate extensions, Redis clients, observability agents.
5. Servlet container, reverse proxy, service mesh, TLS, broker/database server versions, Kubernetes probes, base images.
6. API schemas, JSON/XML serialization, authentication/authorization, messaging payloads, database schema and transaction behavior.

If a compatibility mapping is missing or ambiguous, mark it **unverified** and consult the official project compatibility matrix. Never invent a version pairing.
