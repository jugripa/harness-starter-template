@AGENTS.md

## Claude Code specifics

- `AGENTS.md` is the shared instruction file for every AI tool (Claude Code, Antigravity, Codex, Cursor). Edit it, not this file.
- Skills and workflows live in `.agents/`. Claude Code sees them through symlinks in `.claude/` — run `./scripts/sync_agent_links.sh` once after cloning (and after adding a skill). Workflows then work as slash commands, e.g. `/weekly-improvement`.
- Claude Code's built-in memory is enough to start. A dedicated memory module is optional (see `README.md`).
