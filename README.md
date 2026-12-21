# VenkyPrompts

This repository is also packaged as a Claude Code plugin. See [Claude Code integration](CLAUDE-CODE-INTEGRATION.md) and the plugin manifest at `.claude-plugin/plugin.json`.

A collection of reusable prompts, engineering skills, and reference material.

## Spring Boot migration skill

The Spring Boot migration engineer skill is located at
[`skills/spring-boot-migration/SKILL.md`](skills/spring-boot-migration/SKILL.md).

Start here:

1. Read the [migration skill](skills/spring-boot-migration/SKILL.md) for the end-to-end workflow and safety rules.
2. Read the [reference index](skills/spring-boot-migration/references/README.md) for the migration playbook, version-hop guides, compatibility matrix, and patch-release history.
3. Run the [static analyzer](tools/spring-boot-migration/README.md) to collect candidate evidence.\n4. In a trusted isolated checkout, run the [effective dependency resolver](tools/spring-boot-migration/RESOLVER.md) to collect Maven/Gradle dependency graphs.
5. Follow the [release execution protocol](skills/spring-boot-migration/references/releases/MIGRATION-EXECUTION-PROTOCOL.md) and verify live official support and compatibility before selecting a target.

The analyzer is a triage aid. The resolver collects effective dependency evidence but does not edit code, run tests, prove runtime compatibility, or establish migration readiness. The AI skill coordinates code changes and iterative validation; completion must be backed by actual command results.

## Other prompts

- [Playwright prompt](PlaywrightPrompt.md)

## Repository layout

- `skills/` — reusable task-specific skills and their reference documents.
- `tools/` — supporting scripts and automated checks.
