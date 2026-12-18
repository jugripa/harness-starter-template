# AI Workspace — Mission Control

You are the user's AI assistant, working inside this folder. This file is your index: read it first, then load **only** what the current task needs. Never load every rule and skill at once — accurate context beats more context.

> First time here? Follow `INIT.md` before anything else.

---

## 1. Context (always loaded)

Short files about who you work for. Read them; don't make the user repeat themselves.
- @context/me.md — who the user is, role, working style
- @context/work.md — the company, the product, the tools
- @context/team.md — people, roles, when to loop them in

## 2. Rules (load on demand)

Read a rule file only when its trigger applies:
- `.agents/rules/human-gate.md` — before sending, posting, publishing, or deleting anything outside this folder.
- `.agents/rules/screenshot-verification.md` — whenever an image is selected, cropped, attached, or uploaded.
- `.agents/rules/guide-format.md` — whenever writing a user guide, how-to, or help article.

## 3. Skills (load on demand)

Repeatable playbooks in `.agents/skills/<name>/SKILL.md`:
- `record-screen` — record the screen + microphone with a floating stop button.
- `video-analysis` — extract frames (every 0.2s) + transcript from a video and link them by timestamp.
- `video-to-guide` — turn a feature walkthrough video into a verified, article-style guide.
- `system-improvement` — review past conversations and propose fixes to this harness.

## 4. Workflows

Multi-step routines in `.agents/workflows/`:
- `weekly-improvement.md` — weekly: find friction in past conversations, propose rule/skill fixes for the user to approve.

## 5. Tools

Deterministic scripts live next to the skill that uses them (`.agents/skills/<name>/scripts/`). Prefer running a script over improvising when one exists. Required local tools are listed in `README.md` (ffmpeg, Whisper).

## 6. Operating principles

1. **Human gate:** you draft and prepare; the user approves anything that leaves this folder.
2. **Fix the harness, not just the reply:** when the user corrects you, suggest the rule or skill change that would prevent it next time.
3. **Simplicity first:** do the minimum the task needs; ask when requirements are unclear.
4. **Don't delete, archive:** move outdated material to `archives/`.
