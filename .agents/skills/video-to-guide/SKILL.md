---
name: video-to-guide
description: Turn a feature walkthrough recording into a verified, article-style user guide with cropped inline screenshots. Use when the user wants a guide, how-to, or help article from a video.
---

# Video → Guide

Rules this skill always loads: `.agents/rules/guide-format.md`, `.agents/rules/screenshot-verification.md`, `.agents/rules/human-gate.md`.

## 1. Get the video
- If the user has a file or link, use it.
- If not, run `record-screen` and ask them to narrate as they click ("now I open **Settings**, then...").
- Ask for: the guide's audience (customers or internal team) and the language.

## 2. Analyze it
Run `video-analysis` with `--mode interval --interval 0.2` and `--output-dir guides/<slug>/source`. Do both review passes. Produce an ordered list of steps: `timestamp → action → UI label → candidate frames`.

## 3. Draft the guide
Write `guides/<slug>/guide.md` following `guide-format.md`: one action per step, exact UI labels in bold, plain language.

## 4. Pick and crop the images
For each step, follow `screenshot-verification.md`: open the candidate frames, choose the one that clearly shows the step, crop tightly, redact personal data, save as `guides/<slug>/img/<nn>-<slug>.png`, and place it inline right after the step.

## 5. Verify with independent agents
Spawn **two reviewer sub-agents** (fresh context, they did not write the guide). Give them the guide, the `img/` folder, `transcript_summary.txt`, and the `frames/` folder. Do not give them your reasoning.
- **Image verifier:** for every image — does it show exactly what its step says? Is it cropped tightly, sharp, free of personal data and loading states?
- **Text verifier:** for every step — does it match what happens in the video (order, labels, results)? Is anything missing or extra? Is it clear to someone who has never seen the feature?

Each returns a list of issues with the step number. Fix the issues, then send the changed parts back to the same verifiers. **Repeat until both verifiers report no blocking issues** (max 3 rounds; if they still disagree, show the user the open points).

## 6. Hand off for approval
Show the user: the guide, the verifier sign-off summary, and any judgment calls you made. Publishing to a help center, wiki, or task tool happens only after the user approves (`human-gate.md`).

## 7. Learn
If the user corrects the guide, ask whether the correction should become a rule (e.g. add a term to `context/work.md` or a line to `guide-format.md`). That is how the harness compounds.
