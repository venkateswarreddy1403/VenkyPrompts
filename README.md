# VenkyPrompts

A collection of reusable prompts, engineering skills, and reference material.

## Spring Boot migration skill

The Spring Boot migration engineer skill is located at
[`skills/spring-boot-migration/SKILL.md`](skills/spring-boot-migration/SKILL.md).

Start here:

1. Read the [migration skill](skills/spring-boot-migration/SKILL.md) for the end-to-end workflow and safety rules.
2. Read the [reference index](skills/spring-boot-migration/references/README.md) for the migration playbook, version-hop guides, compatibility matrix, and patch-release history.
3. Run the optional [read-only repository analyzer](tools/spring-boot-migration/README.md) to collect candidate evidence before manual reconnaissance.
4. Follow the [release execution protocol](skills/spring-boot-migration/references/releases/MIGRATION-EXECUTION-PROTOCOL.md) and verify live official support and compatibility before selecting a target.

The analyzer is a triage aid. It does not resolve effective Maven/Gradle dependencies, run builds or tests, prove runtime usage, or establish migration readiness.

## Other prompts

- [Playwright prompt](PlaywrightPrompt.md)

## Repository layout

- `skills/` — reusable task-specific skills and their reference documents.
- `tools/` — supporting scripts and automated checks.
