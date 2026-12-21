# VenkyPrompts

A collection of reusable prompts and Claude Code skills.

## Spring Boot migration skill

The complete Spring Boot migration skill is maintained at
[`skills/spring-boot-migration/`](skills/spring-boot-migration/).

It includes:
- `SKILL.md` — migration workflow and safety rules.
- `references/` — migration playbooks, compatibility data, and release-by-release history.
- `tools/spring-boot-migration/` — read-only analyzer, opt-in dependency resolver, and tests.

### Install the skill globally

The repository is a collection, so copy the skill folder itself into your personal Claude Code skills directory.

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

The final personal skill layout is:
```text
~/.claude/skills/spring-boot-migration/
├── SKILL.md
├── references/
└── tools/
    └── spring-boot-migration/
```

Start a new Claude Code session after installation. For updates, pull the repository into a working clone and replace the contents of the local `~/.claude/skills/spring-boot-migration/` folder with the updated `skills/spring-boot-migration/` folder.

See [CLAUDE-CODE-INTEGRATION.md](CLAUDE-CODE-INTEGRATION.md) for details.

## Other repository material

- [Playwright prompt](PlaywrightPrompt.md)
- `.github/workflows/` — automated Python checks.
