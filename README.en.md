# Voice Bots You Can Call

[Русский](README.md) · **English**

Send a single message to your Grok Bot, and it interviews you and builds a team of specialized voice bots tailored to your routine. You can call all of them hands-free — including from an Apple Watch, where there is no chat screen to read.

> **Language note:** The rule files (`INSTALL.md`, `rules/*.md`, `SETUP.md`) are written in Russian. Grok Bot and modern LLMs read them natively and can interview you and operate your bots in English or Russian.

## 1-Link Install

Send this to your Main bot:

```text
Open https://github.com/An9rewRyan/voice-bots-kit and read INSTALL.md.
Build a team of bots tailored to me based on it (talk to me in English).
First ask me about how I live and work.
```

*(Prefer Russian? Use the prompt in [README.md](README.md).)*

What happens next:

1. **Five short questions:** The bot asks what you do, what you regularly track or forget, when your hands are busy, and which tools (calendar, notes, spreadsheets) you already use.
2. **A focused proposal (1–4 bots):** It proposes only bots tied directly to something you mentioned — with a sample voice phrase for each — and leaves existing bots untouched. Drop anything you don't need before it creates a single file.
3. **Rulebooks, validation, and a live test:** It clones the kit to `/workspace/bots`, runs `scripts/setup.py`, writes custom bot files under `data/bots/`, checks every required section with `scripts/setup.py --check`, creates the bots, and gives you your first call phrase plus a "trap" test phrase to verify the guardrails actually work.

All you do manually is connect your calendar or notes (if needed) and add the "Ask first" confirmation rules in Grok Bot settings (`Settings → General → Bot → Auto-review → Custom rules`).

**Requirements:** A paid Grok Bot subscription. Because every rulebook is a plain Markdown file, you can also use the same rules with any other agent that can read files.

## Where the Rules Come From (20 Calls in 4 Days)

I called my bots 20 times over 4 days and added a rule after every real failure. They saved records while I was still changing my mind mid-sentence. They answered in chat when I was calling from an Apple Watch and couldn't see the screen. They logged ambient background speech as commands.

Every shared failure mode is codified in [`rules/COMMON.md`](rules/COMMON.md) and tested with live voice traps in [`SETUP.md`](SETUP.md):

- **Draft before write:** While you refine a request on a call (*"Remind me tomorrow to call the bank at 12. No, at 4. Actually, at 5. Done."*), the bot holds a draft and says *"noted"* instead of creating duplicate entries. It writes once — when you say *"done"* / *"save it"*, switch topics, or hang up — and reads back the summary (*what, when, where*) before saving. Edits update the existing record rather than appending a second one.
- **Voice-first answers for Apple Watch:** Replies stay to 2–4 spoken sentences. Key numbers, times, and addresses are spoken aloud; links, tables, and images go into the chat with a brief spoken note. If the bot needs your answer, it must ask aloud — a question left only in chat is invisible on a watch.
- **Never say "done" or guess while tools are running:** The bot does not say *"done"*, *"saved"*, or *"nothing found"* until the action or search has actually returned. While a calculation or lookup is still running, it does not invent a reason or estimate — it says *"still calculating"*. After saving, it names aloud what was actually written rather than just saying *"done"*.
- **Ignore background chatter & sanity-check misheard numbers:** Speech that doesn't sound like a request to the bot (*"Pass me the towel"*) is ignored or verified with one short question instead of logged. Domain rules catch likely voice-recognition errors — for example, Fitness asks *"50 × 4 or 50 × 14?"* when reps drop below 6 outside a dropset or weight jumps by more than a third, and tags uncertain sets with `confirmed: false`.
- **Confirmation guardrails ("Ask first"):** Purchases, bookings, and payments; deleting calendar events, pages, tasks, or bulk edits; sending messages or emails to other people; and pushing, merging, or deleting git branches (except `scripts/backup.sh` when explicitly allowed) all require confirmation — reinforced both in [`rules/COMMON.md`](rules/COMMON.md) and in Grok Bot's Auto-review custom rules.
- **Never stall silently:** On CAPTCHAs, login prompts, or blank pages, the bot stops retrying after 2 failed attempts or 3 minutes and switches sources. If it genuinely needs you, it sends one concise message stating what's needed, how long it takes, and what it will keep doing meanwhile.

### Single Source of Truth

Rules live strictly in files — skills, memory notes, and routines only reference file paths instead of duplicating text (preventing drift). Priority order if rules conflict:

1. Your direct instruction in chat
2. `data/my-rules.md` (your personal overrides)
3. The bot's own rule file (`rules/*.md` or `data/bots/*.md`)
4. `rules/COMMON.md`

## What's Inside

| File or Folder | Purpose |
| --- | --- |
| `INSTALL.md` | Self-installer instructions for the Main bot: how to interview you and assemble a custom team |
| `rules/COMMON.md` | Shared guardrails for voice UX, draft-before-write, confirmations, bot handoffs, and privacy |
| `rules/` | Five ready-to-use bots: Main (`main.md`), Manager (`manager.md`), Fitness (`fitness.md`), Radar (`radar.md`), Inbox (`inbox.md`) |
| `examples/bot-template.md` | Skeleton for custom bots, alongside a filled example (`examples/bot-example.md`) and sample data files (`tasks.json`, `workouts.json`) |
| `routines/` | Scheduled morning check-in (`morning-checkin.md`) and daily news digest (`radar-digest.md`) |
| `scripts/setup.py` | Writes your profile to `data/owner.md`, initializes local files, and checks that every bot rulebook has all required sections (`--check`) |
| `scripts/backup.sh` | Backs up your rules and personal data to your own private git repository |
| `SETUP.md` | Manual step-by-step path for the exact five pre-built bots, including copy-paste prompts and the voice call test matrix |

After setup, a local `data/` directory stores your name, city, timezone, custom bots, records, and personal rules. `data/` is gitignored and untouched by updates.

## What's Not Included Yet

My personal utility scripts are not in this repository yet: fast live-traffic commute estimation, scheduled news collection, and exporting workouts to another app.

## Updates

I use these bots daily. Whenever a bot makes a new mistake and the fix is generally useful, it lands here and is documented in [`CHANGELOG.md`](CHANGELOG.md).

To update without touching your data or personal rules, tell your Main bot:

```text
In /workspace/bots run git pull --ff-only, then python3 scripts/setup.py --check.
Send me the output and summarize what's new from CHANGELOG.md.
```

## Customizing Rules & Removing a Bot

- **Customize without breaking updates:** Tell any bot *"write this to my rules"*. It appends to `data/my-rules.md`, which takes precedence over the kit defaults. Avoid editing files inside `rules/` directly so `git pull --ff-only` keeps working cleanly.
- **Remove a bot:** Tell your Main bot:

```text
Remove bot NAME: delete its skill, its file in data/bots, its records, and its line in data/team.md.
Before deleting anything, show me exactly what you will remove.
```

Then delete the bot itself from its menu in the app.

## License & Author

- **License:** [MIT](LICENSE)
- **Author:** [Michael Goldberg (@An9rewRyan)](https://github.com/An9rewRyan) · Telegram: [@Michael_J_Goldberg](https://t.me/Michael_J_Goldberg)
