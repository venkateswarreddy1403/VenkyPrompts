# Claude Code integration

This repository is packaged as a Claude Code plugin. The plugin root is this repository:

- Manifest: `.claude-plugin/plugin.json`
- Skill: `skills/spring-boot-migration/SKILL.md`
- References: `skills/spring-boot-migration/references/`
- Supporting tools: `tools/spring-boot-migration/`

## Test locally

From the repository root:

```bash
claude --plugin-dir .
```

Then invoke:

```text
/spring-boot-migration:spring-boot-migration
```

You can also describe the migration request naturally; Claude Code can select the skill from its description.

For a project-local installation, place or clone this repository's plugin contents under:

```text
your-application/
└── .claude/
    └── skills/
        └── spring-boot-migration/
            ├── .claude-plugin/
            │   └── plugin.json
            ├── skills/
            │   └── spring-boot-migration/
            │       └── SKILL.md
            ├── tools/
            └── ...
```

Important: if using the project-local skills-directory plugin layout above, the plugin manifest belongs inside the plugin folder at `.claude/skills/spring-boot-migration/.claude-plugin/plugin.json`. The plugin's `skills/` and `tools/` directories must be siblings of `.claude-plugin/`, not nested inside it. Accept the Claude Code workspace trust prompt before enabling project-provided code.

## Organization distribution

Recommended long-term approach:

1. Keep this repository as the canonical plugin source.
2. Pin a reviewed tag or commit in the organization's internal Git hosting.
3. Publish it through an internal Claude Code plugin marketplace.
4. Have developers install the approved version through their organization's marketplace process.
5. Upgrade centrally through reviewed releases; do not copy unpinned files into every application.

The plugin currently contains one migration skill. Its scripts are invoked as supporting tools from this repository checkout; run them in the target application's trusted working directory and review the commands before allowing execution.

## Safety

The dependency resolver requires explicit `--execute` because build scripts and plugins can execute arbitrary code. Run only in a trusted, isolated checkout. The skill must not deploy, mutate production data, disable tests/security controls, or claim success without actual validation evidence.
