# Spring Boot release knowledge base: 3.5.0 to 4.2.1

**Snapshot date:** 2026-12-21  
**Latest stable GA release in the official release feed checked:** 4.2.1 (2026-12-18).  
**LTS clarification:** Spring Boot does not designate its OSS releases as “LTS”. Use the latest supported stable minor line, and verify the current support policy before selecting a production target.

## Coverage

This knowledge base indexes all **36 GA releases** found in the official Spring Boot GitHub Releases feed from 3.5.0 through 4.2.1:

| Release line | GA releases covered | Count | Digest |
|---|---:|---:|---|
| 3.5.x | 3.5.0–3.5.16 | 17 | [3.5 patch history](3.5-patch-history.md) |
| 4.0.x | 4.0.0–4.0.11 | 12 | [4.0 patch history](4.0-patch-history.md) |
| 4.1.x | 4.1.0–4.1.4 | 5 | [4.1 patch history](4.1-patch-history.md) |
| 4.2.x | 4.2.0–4.2.1 | 2 | [4.2 patch history](4.2-patch-history.md) |

Pre-releases (milestones, release candidates, snapshots) are intentionally excluded from the GA patch inventory. The official release links in each digest are the authoritative exact records, including issue IDs, CVEs, and complete upstream text.

## Compatibility and execution layer

- [Human-readable compatibility matrix](../compatibility-matrix.md)
- [Machine-readable compatibility matrix](../compatibility-matrix.json)
- [Compatibility-driven execution rules](../COMPATIBILITY-DRIVEN-EXECUTION.md)
- [Repository detection rules](../detection-rules.json)

## Navigation

- [Common migration playbook](../common-migration-playbook.md)
- [3.5 to 4.0 migration](../3.5-to-4.0.md)
- [4.0 to 4.1 migration](../4.0-to-4.1.md)
- [4.1 to 4.2 migration](../4.1-to-4.2.md)
- [Model execution protocol](MIGRATION-EXECUTION-PROTOCOL.md)
- [Official Spring Boot release feed](https://github.com/spring-projects/spring-boot/releases)
- [Official supported versions and support policy](https://github.com/spring-projects/spring-boot/wiki/Supported-Versions)

## How to interpret the patch histories

Each release entry includes its publication date, official upstream release link, section/item counts, a concise migration-oriented digest of the notable feature/deprecation/bug-fix/dependency themes, and a concrete review action. The digests are original summaries, not a verbatim reproduction of the upstream release notes. For exhaustive issue-level detail, open the linked official release record.

A patch version should normally be treated as a compatible maintenance update, but still review security fixes, behavior corrections, dependency upgrades, and regressions that affect the application's actual stack. Never assume that every listed fix applies to every application.

## Target selection rule

1. Identify the application's current Boot version and Java/build-tool baselines.
2. Confirm the target line is currently supported using the official support policy.
3. Prefer the latest patch of the selected supported minor line.
4. For 3.5 to 4.x, first stabilize on the latest 3.5 patch, then migrate through the documented major/minor steps.
5. Do not describe any version as “LTS” unless Spring officially changes its product terminology.
