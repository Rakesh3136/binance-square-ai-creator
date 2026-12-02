# NIC task-scoped skills

NIC uses the portable Agent Skills folder convention: one directory per skill,
with a `SKILL.md` file containing `name`, `description`, and instructions.

Skills are dynamically discovered at runtime. They are plain instructions, not
agents, plugins, or executable code. Loading a skill does **not** grant network,
filesystem, shell, publishing, account, or deployment permissions. The NIC
orchestrator must independently select tools through its existing allowlists.

The format is compatible in spirit with the public Agent Skills ecosystem and
Anthropic's published skill examples:
https://github.com/anthropics/skills

NIC's initial examples are original project-authored skills, not copied
Anthropic skill files. Review each upstream skill's individual licence before
vendoring it. Skills can be added by creating a new kebab-case directory with a
valid `SKILL.md`; no fixed agent count or code change is required.
