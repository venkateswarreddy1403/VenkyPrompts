# Common Spring Boot Migration Playbook

This file covers the engineering areas that appear in most Spring Boot migrations. It is intentionally written as a practical offline reference. Version-specific behavior still needs to be checked against the target release when possible.

## 1. Understand the application before editing

A migration is successful only when the application still behaves correctly. First build an inventory.

### Repository reconnaissance

Inspect:
- Maven: pom.xml, parent POMs, dependencyManagement, profiles, plugins and wrapper.
- Gradle: settings.gradle(.kts), build.gradle(.kts), version catalog, wrapper and convention plugins.
- Runtime: Dockerfile, base image, entrypoint, JVM flags, startup scripts and environment variables.
- Configuration: application*.yml/properties, config imports, secrets references and profile-specific files.
- Code: controllers, services, repositories, entities, security configuration, HTTP clients, schedulers and messaging consumers.
- Tests: unit, slice, integration, contract, end-to-end and test fixtures.
- Platform: CI workflows, deployment manifests, Helm charts, Kubernetes probes, service mesh and observability agents.

Useful searches (adapt paths and tools to your operating system):

```bash
# Find Spring and Java version declarations
grep -RInE 'spring-boot|spring-framework|java.version|<maven.compiler|sourceCompatibility|toolchain' pom.xml build.gradle* settings.gradle* gradle.properties 2>/dev/null

# Find legacy HTTP client usage
grep -RInE 'RestTemplate|TestRestTemplate|RestClient|WebClient|FeignClient' src

# Find old javax imports (review each result; not every javax package is Jakarta EE)
grep -RIn 'import javax\.' src

# Find configuration files and likely deprecated keys
find . -type f \( -name 'application*.yml' -o -name 'application*.yaml' -o -name 'application*.properties' \)

# Find framework annotations and integration points
grep -RInE '@Enable|@ConfigurationProperties|@ConditionalOn|@Entity|@FeignClient|@KafkaListener|@RabbitListener' src
```

On Windows, use IDE-wide Find in Files or PowerShell Select-String equivalents.

### Establish a baseline

Before changing versions:
1. Run a clean build.
2. Run all tests that are expected to pass in the current branch.
3. Start the application with representative profiles.
4. Exercise important endpoints and downstream calls.
5. Capture startup logs, health endpoints, API responses and key metrics.
6. Record known failures separately; do not misattribute pre-existing failures to the migration.

Example Maven baseline:

```bash
./mvnw clean verify
```

Example Gradle baseline:

```bash
./gradlew clean check
```

Use the repository's wrapper and documented build command. Do not silently switch to a globally installed Maven or Gradle.

## 2. Java runtime and language compatibility

Spring Boot versions impose a minimum Java version and may raise the minimum across major releases. The exact requirement belongs to the selected Boot version; never infer it from the Java version currently installed on a developer laptop.

Check all of these independently:
- Compiler JDK used by Maven/Gradle.
- Java toolchain configured by the build.
- Runtime JDK in the Docker/base image or server.
- CI JDK matrix.
- Local development JDK.
- Production JVM and any agent/monitoring compatibility.
- Kotlin plugin and Kotlin runtime, if applicable.

A build can compile with one JDK and fail in production if the runtime image uses an older JDK.

Maven example (set the version only after confirming the target Boot requirement):

```xml
<properties>
    <java.version>YOUR_SUPPORTED_JAVA_VERSION</java.version>
</properties>
```

Gradle example:

```kotlin
java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(YOUR_SUPPORTED_JAVA_VERSION)
    }
}
```

Do not leave the placeholder in a real build. Update the CI image and runtime image in the same change, then run the packaged application on that runtime.

### Java migration checks

- Review removed/deprecated JDK APIs and illegal reflective access.
- Check TLS defaults, certificate stores and cryptographic provider behavior.
- Check timezone/database driver compatibility.
- Check JVM flags: obsolete flags can prevent startup.
- Verify agents (APM, profiler, coverage, security) support the target JDK.
- Run load tests if the JDK change affects GC, memory or startup behavior.

## 3. Maven and Gradle dependency management

### Prefer the Spring Boot parent or BOM

Maven applications commonly inherit the Spring Boot parent. If the project cannot inherit it, import the Boot dependency BOM and explicitly configure required plugin versions.

Maven parent pattern:

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>YOUR_TARGET_BOOT_VERSION</version>
    <relativePath/>
</parent>
```

Maven BOM pattern when a different parent is required:

```xml
<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-dependencies</artifactId>
            <version>YOUR_TARGET_BOOT_VERSION</version>
            <type>pom</type>
            <scope>import</scope>
        </dependency>
    </dependencies>
</dependencyManagement>
```

Gradle Kotlin DSL pattern:

```kotlin
plugins {
    id("org.springframework.boot") version "YOUR_TARGET_BOOT_VERSION"
    id("io.spring.dependency-management") version "A_COMPATIBLE_PLUGIN_VERSION"
}
```

Alternatively use Gradle's platform support with the Boot BOM. Follow one coherent dependency-management approach; avoid overlapping mechanisms that make version selection opaque.

### Dependency rules

- Do not pin Spring Framework modules individually unless there is a documented reason.
- Do not override Hibernate, Jackson, Tomcat/Jetty/Undertow, Micrometer or Netty versions casually.
- Check Spring Cloud compatibility as a coordinated release train, not as an isolated starter.
- Check every third-party starter for support of the target Boot major version.
- Remove duplicate and obsolete dependencies after verifying they are not transitively required.
- Use dependency insight/tree reports to understand why a version is present.

Maven diagnostics:

```bash
./mvnw help:effective-pom
./mvnw dependency:tree
./mvnw dependency:tree -Dincludes=org.springframework
```

Gradle diagnostics:

```bash
./gradlew dependencies
./gradlew dependencyInsight --dependency spring-core --configuration runtimeClasspath
```

A successful dependency resolution is not proof of runtime compatibility. Run integration tests and start the packaged application.

## 4. Spring Cloud, OpenFeign and BFF integrations

Spring Cloud release trains have explicit compatibility relationships with Spring Boot. Select the Cloud train intended for the target Boot line. Do not independently force Spring Cloud Commons, OpenFeign, LoadBalancer, Gateway or Config versions.

For OpenFeign-based services, inventory:
- Every @FeignClient name, contextId, URL and configuration class.
- Request interceptors and authentication propagation.
- ErrorDecoder and retryer behavior.
- Connect/read timeouts.
- Load-balancing and service discovery.
- TLS, proxy and connection pooling.
- Logging level and sensitive-data redaction.
- Fallback/fallbackFactory behavior and circuit-breaker integration.
- Contract tests for downstream request/response formats.

Example client:

```java
@FeignClient(
    name = "customer-service",
    contextId = "customerReadClient",
    configuration = CustomerFeignConfiguration.class
)
public interface CustomerClient {
    @GetMapping("/api/customers/{id}")
    CustomerResponse getCustomer(@PathVariable("id") String id);
}
```

Keep client configuration explicit and test it. Example configuration (adapt APIs to the actual Spring Cloud/OpenFeign release):

```java
@Configuration
public class CustomerFeignConfiguration {
    @Bean
    RequestInterceptor correlationIdInterceptor(CorrelationIdProvider provider) {
        return template -> provider.currentId()
            .ifPresent(id -> template.header("X-Correlation-Id", id));
    }
}
```

Do not accidentally make a client configuration global to every Feign client. Check package scanning and configuration isolation.

### BFF-specific behavior checks

For a Backend-for-Frontend service, test:
- Fan-out to multiple downstream services.
- Parallel versus sequential call behavior.
- Per-downstream timeout and overall request deadline.
- Partial failure and fallback policy.
- Authentication/authorization propagation.
- Correlation/trace context propagation.
- Response aggregation, null handling and ordering.
- Pagination, sorting and filtering translation.
- Rate limits and retry amplification.
- Error mapping: do not convert every downstream failure into HTTP 200.
- Avoid retrying non-idempotent operations unless the API has a safe idempotency design.

A migration must preserve the external API contract even if internal client libraries change.

## 5. Spring MVC, WebFlux and REST clients

Do not mix blocking and reactive execution models without understanding the consequences. Spring MVC is generally servlet/blocking; WebFlux is reactive. A dependency upgrade can change transitive libraries without changing the intended programming model.

For every REST endpoint, verify:
- HTTP method, route and status code.
- Request validation and validation error shape.
- JSON field names, date/time formats, enum serialization and null behavior.
- Exception-to-response mapping.
- Content negotiation and supported media types.
- Multipart upload limits and streaming behavior.
- CORS, forwarded headers and proxy behavior.
- Security filters and authorization rules.

### Choosing an HTTP client

- RestClient: synchronous fluent client for blocking code.
- WebClient: reactive/non-blocking client; can also be used in some blocking integrations, but avoid blocking reactive event-loop threads.
- RestTemplate: legacy synchronous API; where the target framework deprecates it, plan a deliberate migration rather than a blind search-and-replace.
- OpenFeign: declarative interface-based client commonly used with Spring Cloud.

When changing clients, preserve connect/read/response timeouts, TLS, proxy, connection pool, headers, authentication, interceptors, error mapping, retries, metrics and tracing.

Example RestClient pattern:

```java
@Service
public class InventoryGateway {
    private final RestClient restClient;

    public InventoryGateway(RestClient.Builder builder) {
        this.restClient = builder
            .baseUrl("https://inventory.internal")
            .build();
    }

    public InventoryResponse getItem(String sku) {
        return restClient.get()
            .uri("/api/items/{sku}", sku)
            .retrieve()
            .body(InventoryResponse.class);
    }
}
```

This is an illustrative pattern, not a complete production client. Configure authentication, timeouts, error handling and observability explicitly for the application.

## 6. Jackson and JSON compatibility

A Boot upgrade can change the managed Jackson generation and defaults. JSON is a public contract: compare actual serialized payloads, not just Java object fields.

Check:
- Naming strategy (camelCase/snake_case).
- Unknown-property handling.
- Missing versus explicit null fields.
- Date/time and timezone formats.
- Enum values and unknown enum handling.
- Polymorphic type metadata.
- Custom serializers/deserializers and modules.
- Records, constructor binding and parameter names.
- Java time module registration.
- Numeric precision and BigDecimal formatting.

Create representative JSON contract tests for every externally consumed API. Save before/after payloads and compare them. Do not change global ObjectMapper behavior to fix one endpoint if a local DTO or converter is safer.

## 7. Persistence: Spring Data JPA, Hibernate and databases

Treat ORM changes as data-integrity risks.

Inventory:
- Spring Data repositories and custom implementations.
- Entity mappings, converters, embeddables and inheritance.
- Lazy/eager relationships and fetch joins.
- JPQL, native SQL, named queries and projections.
- Transaction boundaries and propagation.
- Auditing, locking and optimistic version fields.
- Schema migration tool (Flyway/Liquibase).
- JDBC driver and database server version.

Run tests against the same database engine/version family as production when feasible. In-memory H2 tests are useful but do not prove PostgreSQL/Oracle/MySQL compatibility.

### Common ORM regression checks

- SQL generated for critical repository methods.
- N+1 query behavior and query counts.
- LazyInitializationException behavior.
- Pagination with joins and sorting.
- Batch inserts/updates.
- Transaction rollback and isolation.
- Optimistic/pessimistic locking.
- Timestamp precision and timezone.
- Enum and UUID storage.
- Native query parameter binding.
- Schema validation and migration ordering.

Use schema migration scripts for structural changes. Never let an ORM auto-update production schemas as a shortcut for a framework migration.

## 8. Database connection and transaction configuration

Verify driver coordinates and managed versions, JDBC URL, TLS parameters, pool settings, validation query, max lifetime, idle timeout, max pool size and leak detection.

A pool that is too large can overload the database; a pool that is too small can create queueing. Validate settings under realistic concurrency.

Test:
- Database unavailable during startup.
- Brief network interruption.
- Connection pool exhaustion.
- Transaction timeout.
- Failover and reconnection.
- Application shutdown with active transactions.

Keep credentials in a secret manager or environment injection, not in committed application files.

## 9. Redis, cache and session state

If Redis is used, check client library compatibility, serialization format, key naming, TTL, eviction policy, cluster topology, TLS and authentication.

Migration checklist:
- Preserve key schema or explicitly version it.
- Test old and new serialized values.
- Avoid Java native serialization for long-lived cross-version data where possible.
- Confirm cache invalidation and TTL semantics.
- Verify session compatibility if sessions are stored in Redis.
- Test behavior when Redis is slow or unavailable.
- Ensure cache failure does not silently expose stale or unauthorized data.

## 10. Kafka, RabbitMQ and asynchronous processing

For Kafka, verify broker/client compatibility, serializers, consumer group IDs, offset behavior, ack mode, retries, dead-letter routing, partition assignment and transaction semantics.

For RabbitMQ, verify connection recovery, exchange/queue/binding declarations, durability, acknowledgements, prefetch, retry and dead-letter behavior.

For both:
- Test duplicate delivery and idempotency.
- Test poison messages and dead-letter routing.
- Confirm retry backoff does not create message storms.
- Check payload schema compatibility.
- Preserve ordering assumptions.
- Validate graceful shutdown and in-flight message handling.
- Monitor consumer lag, redelivery count and queue depth.

A framework upgrade must not turn at-least-once delivery into accidental duplicate business processing. Make handlers idempotent where required.

## 11. Spring Security and identity

Security configuration must be migrated semantically, not merely until compilation succeeds.

Review:
- SecurityFilterChain bean ordering and matchers.
- Authentication providers and password encoders.
- OAuth2 client/resource server configuration.
- JWT issuer, audience, signature and clock-skew validation.
- CSRF, CORS, session policy and cookie flags.
- Method security annotations.
- Role/authority mapping.
- Exception handling for 401 versus 403.
- Security headers and request caching.
- Test identities and mock authentication.

For a stateless API, explicitly test that protected routes reject anonymous requests, accept valid credentials, reject invalid/expired tokens and enforce role-level authorization. Also test actuator endpoints and management port exposure.

Never disable CSRF, authentication, authorization or certificate validation just to get a test passing. If a control is intentionally changed, document the threat-model reason and obtain the appropriate review.

## 12. Configuration properties and profiles

Treat configuration as code. Search for every property used by the application and compare its target-version meaning.

Use typed configuration:

```java
@ConfigurationProperties(prefix = "downstream.customer")
@Validated
public record CustomerClientProperties(
    @NotBlank String baseUrl,
    @NotNull Duration connectTimeout,
    @NotNull Duration readTimeout
) {}
```

Example YAML:

```yaml
downstream:
  customer:
    base-url: ${CUSTOMER_SERVICE_URL}
    connect-timeout: 2s
    read-timeout: 5s
```

Register configuration properties using the project's established scanning or explicit enablement approach. Validate required properties at startup. Do not commit real credentials.

Check profile precedence, environment variable binding, config imports, secrets, command-line overrides and Kubernetes ConfigMaps/Secrets. Run startup tests with every production-relevant profile.

## 13. Testing strategy

Use multiple test levels; no single test style is sufficient.

| Level | What it proves | Typical examples |
|---|---|---|
| Unit | Local business logic | JUnit, Mockito |
| Slice | One framework layer | @WebMvcTest, @DataJpaTest |
| Integration | Real collaboration | @SpringBootTest, Testcontainers |
| Contract | API/message compatibility | OpenAPI, consumer/provider contracts |
| End-to-end | User-visible workflow | API/UI automation |
| Performance | Latency and capacity | Load/stress tests |

Migration test sequence:
1. Compile and run unit tests.
2. Run slice tests.
3. Run integration tests against real dependencies or Testcontainers.
4. Run contract tests for downstream and frontend-facing APIs.
5. Run end-to-end smoke tests.
6. Run performance/security tests for high-risk changes.

Use assertions that prove both presence and absence. For example, test that a protected endpoint returns 401 without a token and that an unauthorized role receives 403. Test that a deprecated banner/header/field is not present when absence is part of the contract.

## 14. Observability and operational behavior

Verify that the application still emits:
- Structured logs with useful context.
- Correlation IDs and trace IDs.
- Metrics for HTTP, JVM, database pools, caches and messaging.
- Distributed traces across downstream calls.
- Health/readiness/liveness information.
- Startup and shutdown signals.

Check metric names/tags and dashboards if the managed Micrometer generation changes. Avoid high-cardinality tags such as user IDs, raw URLs or request IDs.

Health endpoints should reflect the intended dependency policy. A temporary optional dependency outage should not necessarily make the entire service unready; critical dependency failure may need to.

## 15. Docker, Kubernetes and deployment

Inspect:
- Base image JDK version and architecture.
- Build stage versus runtime stage.
- Non-root user and file permissions.
- Container memory/CPU limits and JVM ergonomics.
- Exposed port and server binding.
- Readiness/liveness/startup probes.
- Graceful shutdown and termination grace period.
- ConfigMap/Secret mounts and environment variables.
- TLS certificates and trust stores.
- Image scanning and SBOM generation.

After migration, build and run the actual container image. A successful IDE run does not prove the container works.

For Kubernetes, validate probes against the new application startup time and health semantics. Ensure rolling deployments do not create incompatible message consumers or database schema states.

## 16. CI/CD and release controls

Update CI JDK, Maven/Gradle wrapper, cache keys, build image, test services and deployment runtime together. Pin versions deliberately and make builds reproducible.

Recommended pipeline gates:
- Formatting/static analysis.
- Compile.
- Unit and integration tests.
- Dependency/security scan.
- Package and container build.
- SBOM/image scan.
- Smoke test.
- Deployment health verification.

Do not skip tests or security scans as a permanent migration workaround.

## 17. Safe rollout and rollback

Before production:
- Confirm database changes are backward-compatible with both old and new application versions.
- Confirm messages produced by the new version can be read by the old version if rollback is possible.
- Keep the previous image artifact available.
- Define rollback trigger thresholds.
- Confirm dashboards and alerts.
- Plan a canary or staged rollout for high-impact services.

Rollback is not always just redeploying the old image. Database schema, cache formats, message payloads and persisted sessions may have changed. Prefer expand-and-contract database migrations and backward-compatible message/API changes.

## 18. Definition of done

A migration is complete only when:
- Build uses the intended JDK and wrapper.
- Dependency tree is understood and has no accidental overrides.
- All relevant tests pass.
- API and message contracts are unchanged or intentionally versioned.
- Security behavior is verified.
- Database and transaction behavior is verified.
- Downstream client timeouts/retries/error mapping are verified.
- Container starts and passes health checks.
- Logs, metrics and traces are available.
- Deployment and rollback plans are documented.
- Known risks and deferred work are explicit.

## 19. Example migration report

```text
Service:
Current Boot:
Target Boot:
Java build/runtime:
Build tool:
Spring Cloud:
Database / ORM:
Messaging / cache:

Changes made:
- ...

Compatibility decisions:
- ...

Validation:
- [ ] clean build
- [ ] unit tests
- [ ] integration tests
- [ ] API/contract tests
- [ ] security tests
- [ ] container smoke test
- [ ] health/metrics/traces
- [ ] deployment/rollback reviewed

Open risks:
- ...

Rollback:
- ...
```
