# Spring Boot Migration Skill

This repository is structured as a **standalone Claude Code skill**. Clone it directly into your global skills directory.

## Global installation

**Windows (PowerShell):**
```powershell
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git "$HOME/.claude/skills/spring-boot-migration"
```

**macOS / Linux:**
```bash
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git ~/.claude/skills/spring-boot-migration
```

The resulting structure is:
```text
~/.claude/skills/spring-boot-migration/
├── SKILL.md
├── references/
└── tools/
    └── spring-boot-migration/
```

Restart Claude Code or start a new session. The skill is available globally in projects on this machine. Invoke it by asking Claude to use the Spring Boot migration skill; if your Claude Code version supports slash commands for skills, use `/spring-boot-migration`.

## Contents

- [SKILL.md](SKILL.md) — migration workflow and safety rules.
- [references/README.md](references/README.md) — reference index and migration handbook.
- [tools/spring-boot-migration/README.md](tools/spring-boot-migration/README.md) — static analyzer usage.
- [tools/spring-boot-migration/RESOLVER.md](tools/spring-boot-migration/RESOLVER.md) — effective dependency resolver usage.

The analyzer is a triage aid. The resolver gathers effective dependency evidence but does not edit code, run tests, prove runtime compatibility, or establish migration readiness. Build scripts are executable code; only run the resolver with explicit approval in a trusted checkout.

## Other repository material

- [Playwright prompt](PlaywrightPrompt.md)
- `.github/workflows/` — automated Python checks.
