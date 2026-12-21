# Spring Boot Migration References

These notes are a navigation and risk checklist for the master skill. They are **not a replacement** for the official Spring documentation. Always re-open the official source links and verify the latest maintenance patch, support status, and configuration changelog before a real migration.

## Migration path references

| Migration hop | Local reference | Official source |
|---|---|---|
| Spring Boot 3.5.x → 4.0.x | [3.5-to-4.0.md](3.5-to-4.0.md) | [Spring Boot 4.0 Migration Guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide) |
| Spring Boot 4.0.x → 4.1.x | [4.0-to-4.1.md](4.0-to-4.1.md) | [Spring Boot 4.1 Release Notes](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.1-Release-Notes) |
| Spring Boot 4.1.x → 4.2.x | [4.1-to-4.2.md](4.1-to-4.2.md) | [Spring Boot 4.2 Release Notes](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.2-Release-Notes) |

## Current documentation snapshot

Checked: **2026-12-21**

The official Spring documentation currently lists these stable lines: 4.2.0, 4.1.3, 4.0.10, 3.5.16, 3.4.13, and 3.3.13. The 4.2.1 line appears as a snapshot, not a stable release, in the documentation snapshot checked. Do not treat these values as evergreen; re-check before every migration.

- [Spring Boot documentation / stable versions](https://docs.spring.io/spring-boot/reference/)
- [System requirements](https://docs.spring.io/spring-boot/system-requirements.html)
- [Supported versions and support policy](https://github.com/spring-projects/spring-boot/wiki/Supported-Versions)
- [Upgrading guide](https://docs.spring.io/spring-boot/upgrading.html)
- [Spring Boot release feed](https://github.com/spring-projects/spring-boot/releases)

## How to use these notes

1. Determine the application's exact current Boot version and all intermediate releases.
2. Follow the official migration guide for each hop, plus release notes for every skipped release.
3. Treat each bullet as a prompt to inspect the actual application; a change only applies if the affected feature/property/library is used.
4. Inspect the official configuration changelog and dependency management for the exact target patch.
5. Record source URL, affected source/config file, required change, test evidence, and unresolved risks in the migration report.
6. Do not apply a suggested code/config change automatically where it could alter API, security, data, messaging, or deployment behavior.

## Accuracy and scope

- These references summarize selected high-impact changes, not every change in a release.
- Patch releases can contain important fixes and security changes; review the complete release notes between the source and target.
- Spring Boot does not formally label a release as "LTS". Use the official supported-versions policy and the organization's support requirements.
- Do not infer a target patch from this checked-in snapshot. Select a supported stable patch at migration time.
