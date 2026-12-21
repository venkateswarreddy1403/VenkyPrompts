# Claude Code global skill integration

The Spring Boot migration skill is stored in this repository at:

```text
skills/spring-boot-migration/
├── SKILL.md
├── references/
└── tools/
    └── spring-boot-migration/
```

This repository is a collection of prompts and skills. **Do not clone the entire repository directly into** `~/.claude/skills/spring-boot-migration/`, because that would leave the skill one directory too deep.

## Install globally

Copy only the `skills/spring-boot-migration/` directory into your personal Claude Code skills directory.

**Windows PowerShell:**
```powershell
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git "$env:TEMP\VenkyPrompts"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item "$env:TEMP\VenkyPrompts\skills\spring-boot-migration" "$HOME\.claude\skills\spring-boot-migration" -Recurse
```

**macOS / Linux:**
```bash
git clone https://github.com/venkateswarreddy1403/VenkyPrompts.git /tmp/VenkyPrompts
mkdir -p ~/.claude/skills
cp -R /tmp/VenkyPrompts/skills/spring-boot-migration ~/.claude/skills/
```

Your local structure will then be:

```text
~/.claude/
└── skills/
    └── spring-boot-migration/
        ├── SKILL.md
        ├── references/
        └── tools/
            └── spring-boot-migration/
```

The `SKILL.md` file must be directly inside the local `spring-boot-migration` folder. Claude Code can then discover it as a personal skill across projects for that local user account.

Start a new Claude Code session after installation. Invoke it with `/spring-boot-migration` where skill slash commands are supported, or ask Claude to use the Spring Boot migration skill.

## Update

Pull the latest repository changes into your working clone, then replace the local skill folder with the updated `skills/spring-boot-migration/` folder. Keep the destination path unchanged.

## Safety

The dependency resolver requires explicit `--execute` because Maven/Gradle build scripts and plugins can execute arbitrary code. Run only in a trusted, isolated application checkout. The skill must not deploy, mutate production data, disable tests/security controls, or claim success without actual validation evidence.

This is global to the current user's Claude Code setup, not automatically deployed to every developer in an organization.
