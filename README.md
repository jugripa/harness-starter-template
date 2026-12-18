# Harness Starter Template

A ready-to-use **AI workspace** (a "harness") for desktop AI clients like Claude Code, Claude Desktop, Antigravity, or Codex. It's a single folder of plain files that wraps the AI with your context, guardrails, skills, and tools, so you stop re-explaining your job in every chat.

It ships with one complete starter flow: **record a feature → analyze the video → get a verified, article-style guide with cropped screenshots.**

```
.
├── AGENTS.md                 # Mission control: the AI reads this first (index, not an encyclopedia)
├── CLAUDE.md                 # Claude Code entry point (imports AGENTS.md)
├── INIT.md                   # First-run setup the AI walks you through
├── context/                  # Who you are, your work, your team (always loaded, keep short)
├── .agents/
│   ├── rules/                # Guardrails, loaded only when their trigger applies
│   │   ├── human-gate.md
│   │   ├── screenshot-verification.md
│   │   └── guide-format.md
│   ├── skills/               # Repeatable playbooks, loaded only when the task needs them
│   │   ├── record-screen/        # Floating recorder (Linux) + handoff to video-analysis
│   │   ├── video-analysis/       # Frames every 0.2s + Whisper transcript, linked by timestamp
│   │   ├── video-to-guide/       # Draft → crop → independent verifier agents → your approval
│   │   └── system-improvement/   # Reviews past chats, proposes harness fixes
│   └── workflows/
│       └── weekly-improvement.md # Weekly feedback loop (run on a schedule)
├── guides/                   # Generated guides land here
├── sessions/                 # System-improvement reports
└── scripts/sync_agent_links.sh  # Exposes .agents/ to Claude Code via .claude/ symlinks
```

---

## Set it up in 5 steps

### 1. Desktop AI client
Install one that can read and write files in a local folder: **Claude Code** / **Claude Desktop (Code tab)**, **Antigravity**, or **Codex**. Browser chat won't work; it can't see your files or run tools.

### 2. Get the template
Click **Use this template → Create a new repository** on GitHub (recommended, keeps your copy private), or:
```bash
git clone https://github.com/jugripa/harness-starter-template.git my-ai-workspace
```
Open that folder in your AI client.

### 3. Connect the tools (day one)
The video skills need these locally:

| Tool | macOS | Ubuntu / Debian | Windows |
|------|-------|-----------------|---------|
| Python 3.10+ | `brew install python` | `sudo apt install python3 python3-pip` | `winget install Python.Python.3.12` |
| ffmpeg | `brew install ffmpeg` | `sudo apt install ffmpeg` | `winget install Gyan.FFmpeg` |
| Whisper | `pip install -U openai-whisper` | `pip install -U openai-whisper` | `pip install -U openai-whisper` |
| yt-dlp (optional, YouTube input) | `brew install yt-dlp` | `pip install yt-dlp` | `pip install yt-dlp` |

Floating screen recorder (Linux only): `sudo apt install python3-gi python3-dbus pulseaudio-utils`. On macOS use **Cmd + Shift + 5**; on Windows **Win + Alt + R**. Then hand the file to the AI.

Connect your work tools too (task manager, email, help desk) through your AI client's connectors/MCP or small scripts, so the AI can read real data instead of you copy-pasting it.

**Claude Code only:** run `./scripts/sync_agent_links.sh` once so skills and workflows show up.

### 4. Your context
Tell the AI: **"Run INIT.md."** It checks your tools, asks you ~6 questions, and fills `context/`. Keep those files short; they're loaded in every conversation.

### 5. Run the starter skills
Tell the AI: **"Record my screen and turn it into a guide."** Narrate while you click through a real feature, stop the recording, and review the guide it produces in `guides/`.

---

## How it stays clean: context on demand

Every conversation builds its **own** context: `AGENTS.md` + `context/` always, plus only the rules, skills, and tools that conversation's output needs. A guide-writing chat loads the guide and screenshot rules and the video skills; it never sees your email skill. Accuracy of context beats amount of context.

## How it compounds: the feedback loop

```
You work → friction (a correction, a wrong crop) → system-improvement reviews your chats → proposes fixes → you approve → harness updated
```
Run `/weekly-improvement` (Claude Code) or ask "run the weekly improvement" once a week, or schedule it. Compounding comes from fixing what caused friction, not from piling on more files.

## Optional: memory module
Your AI client's built-in memory is enough to start. If you need durable, searchable memory across many projects, add a two-tier memory store such as [mem100](https://github.com/jugripa/mem100).

## Add your own skills
Create `.agents/skills/<name>/SKILL.md` with a `name` and a `description` (the description is what makes the AI pick it up), list it in `AGENTS.md`, and re-run `./scripts/sync_agent_links.sh` for Claude Code.

## License
MIT
