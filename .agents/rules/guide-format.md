# Guide Format (Article Style)

**Trigger:** writing any user guide, how-to, help-center article, or internal SOP.

## Structure
```markdown
# <Task the reader wants to do, as a verb phrase>  e.g. "Create a Discount Code"

<1–2 sentence intro: who this is for and what they'll achieve.>

**Before you start:** <permissions, plan, or data needed — omit if none>

## 1. <Step title starting with a verb>
<1–3 short sentences. Bold the exact UI labels: click **Save**.>

![<What the image shows>](img/01-<slug>.png)

## 2. ...

## Tips / Troubleshooting   (optional)
- <Common mistake> → <fix>

## Related guides             (optional)
```

## Writing rules
- One action per step. If a step has "and then", split it.
- Use the exact on-screen labels, in **bold**, spelled as the UI shows them.
- Second person, present tense, plain words: "Click **Export**", not "The user should proceed to export".
- No internal jargon, ticket IDs, or developer terms in customer-facing guides.
- Short: aim for 5–10 steps. Long flows become two guides.

## Images
- One cropped image per step, placed **right after** the step text it illustrates (inline, never in a gallery at the end).
- Every image follows `screenshot-verification.md`.
- File names: `img/<step-number>-<short-slug>.png`. Alt text says what the image shows.

## Output location
`guides/<guide-slug>/guide.md` + `guides/<guide-slug>/img/`.
