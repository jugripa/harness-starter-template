---
name: system-improvement
description: Review recent AI conversations for friction (corrections, repeated explanations, failed steps) and propose concrete fixes to AGENTS.md, rules, and skills for the user to approve. Use weekly, or when the user says "improve the system" or "what should we fix in the harness".
---

# System Improvement

The harness compounds through this loop: **work → friction → proposed fix → user approves → harness updated**. Don't add new things for their own sake; fix what actually caused friction.

## 1. Collect the conversations (last 7 days unless told otherwise)
Read-only. Where transcripts live:
- **Claude Code:** `~/.claude/projects/<this-folder-path-with-non-alphanumerics-as-dashes>/*.jsonl` (one JSON event per line; `type` is `user` / `assistant`).
- **Antigravity:** `~/.gemini/antigravity/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`.
- **Other tools:** ask the user to export the chats, or to paste the ones that went badly.

Filter by modification date. Only read the user's messages and the assistant's final replies; skip tool output.

## 2. Find friction
Look for:
- **Corrections:** "no", "that's wrong", "I said...", "again", the user rewriting your output.
- **Repeated explanations:** the same fact given in more than one conversation → belongs in `context/`.
- **Repeated workflows:** the same multi-step request done by hand 2+ times → candidate skill.
- **Failures:** a script error, a missing tool, a step the AI couldn't do.

## 3. Propose fixes
Write `sessions/system-improvement-YYYY-MM-DD.md`:

```markdown
## Friction found
| # | When | What happened | Evidence (quote) |

## Proposed changes
| # | File | Change (exact text to add/edit) | Fixes friction # |

## New skill candidates
- <name>: <trigger> → <steps>  (seen N times)
```
Keep each change surgical: a line in a rule, a term in `context/work.md`, a step in a skill. No rewrites.

## 4. Review with the user
Walk through the proposals one by one. Apply only what the user approves. Record rejected ideas at the bottom of the file so they aren't proposed again.
