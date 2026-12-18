# First-Run Setup (for the AI)

Run this once, the first time the user opens this folder. Keep it conversational and short.

1. **Check tools.** Run `ffmpeg -version` and `whisper --help`. If either is missing, show the user the install command from `README.md` for their OS and wait until it works. The video skills cannot run without them.
2. **Interview the user** (max 6 questions, one at a time):
   - Name, role, and what a great week looks like for them.
   - Company / product in one paragraph, and who the customers are.
   - Which tools they use every day (e.g. ClickUp, HubSpot, Gmail, Google Drive).
   - Who they work with most and what each person owns.
   - Preferred language and tone for drafts.
   - The first repeatable task they want the AI to take over.
3. **Fill the context files** (`context/me.md`, `context/work.md`, `context/team.md`) from the answers. Keep each under ~40 lines. Show the user a summary before saving.
4. **Claude Code only:** run `./scripts/sync_agent_links.sh` so skills and workflows are visible.
5. **First win:** offer to run `video-to-guide` on a real feature recording.
6. When done, add the line `INIT complete: YYYY-MM-DD` to the bottom of this file so it isn't run again.
