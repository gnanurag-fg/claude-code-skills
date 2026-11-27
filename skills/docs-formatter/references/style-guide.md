# Documentation style guide (sample)

A compact style guide based on common industry practice (Microsoft Writing Style Guide, Google developer documentation style guide). Replace or extend it with your team's own rules.

## Voice and tone

- Write in second person ("you"), active voice, and present tense.
- Be direct and concise. Aim for sentences under 25 words; never exceed 35.
- Write for a global audience: avoid idioms, humor, and culture-specific references.

## Words to avoid

| Avoid | Why | Instead |
|---|---|---|
| simply, just, easily, obviously | Condescending if the reader struggles | Delete |
| please | Unnecessary in instructions | Delete |
| click on | Wordy | click / select |
| in order to | Wordy | to |
| utilize | Inflated | use |
| e.g., i.e., etc. | Not clear to all readers | for example, that is, and so on |
| hit (a key) | Informal | press |
| leverage | Jargon | use |

## Terminology

| Use | Don't use |
|---|---|
| sign in | log in, login (as a verb) |
| select | click on, choose (for UI controls) |
| dialog | dialog box, pop-up |
| set up (verb) / setup (noun) | setup (verb) |
| email | e-mail |
| drop-down list | dropdown, pull-down |

## Headings

- Sentence case: capitalize only the first word and proper nouns.
- No end punctuation.
- Task topics: start with an imperative verb ("Install the agent").
- Concept topics: use a noun phrase ("Monitoring architecture").

## Procedures

- Number every step. One action per step.
- Start with the location, then the action: "On the **Dashboard** page, select **Add widget**."
- State the result separately when it helps: "The **Alerts** pane opens."
- Use no more than nine steps; split longer procedures into sub-tasks.

## Formatting

| Element | Format | Example |
|---|---|---|
| UI labels | Bold | Select **Save**. |
| Files, paths, commands, parameters, values | Code | Edit `config.yaml`. |
| Keyboard keys | `<kbd>` | <kbd>Ctrl</kbd>+<kbd>C</kbd> |
| New terms (first use) | Italic | An *alert policy* is ... |

## Admonitions

Use only these four, as blockquotes with a bold label:

> **Note:** Supplementary information.

> **Tip:** A shortcut or best practice.

> **Important:** Information the reader needs to succeed.

> **Warning:** Risk of data loss, security exposure, or downtime.

## Images

- Every image needs alt text that describes its purpose, not its appearance.
- Don't put essential instructions only in an image.
