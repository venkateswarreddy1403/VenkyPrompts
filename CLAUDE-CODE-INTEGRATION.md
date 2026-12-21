# Claude Code global skill integration

This repository is packaged as a **standalone Claude Code skill**, not as a Claude Code plugin.

## Install globally

Clone this repository so that the repository root is the skill folder itself.

**Windows PowerShell:**
```powershell
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git "$HOME/.claude/skills/spring-boot-migration"
```

**macOS / Linux:**
```bash
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git ~/.claude/skills/spring-boot-migration
```

Do not put another `skills/spring-boot-migration/` directory inside this folder. Do not install it under a project repository. The required layout is:

```text
~/.claude/
└── skills/
    └── spring-boot-migration/
        ├── SKILL.md
        ├── references/
        └── tools/
            └── spring-boot-migration/
```

The `SKILL.md` file must be directly inside the `spring-boot-migration` directory. Claude Code discovers it as a personal skill and can use it across projects for that local user account.

Start a new Claude Code session after installation. Ask Claude to use the Spring Boot migration skill, or use `/spring-boot-migration` where skill slash commands are supported.

## Update

From the skill directory:
```bash
git pull origin main
```

## Safety

The dependency resolver requires explicit `--execute` because Maven/Gradle build scripts and plugins can execute arbitrary code. Run only in a trusted, isolated application checkout. The skill must not deploy, mutate production data, disable tests/security controls, or claim success without actual validation evidence.

This is global to the current user's Claude Code setup, not automatically deployed to every developer in an organization.
