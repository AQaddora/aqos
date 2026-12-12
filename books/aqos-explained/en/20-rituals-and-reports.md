%% track: all
%% kicker: Who speaks where, and when
# Rituals, reports and the Telegram map

A system that runs all night produces a great deal of information. Left alone, it would bury its owner in notifications. This chapter is about the opposite discipline: **where** each kind of message is allowed to go, **who** is allowed to speak to whom, and the few fixed moments in the day when the fleet summarises itself.

## The Telegram map

Telegram is the fleet's meeting place, and like any workplace it has rooms. The list of rooms is kept in one file, the **registry**. Its top-level sections are the owner, channels, shared context, projects, people and bots. On the day of research it listed eight projects.

Each project entry records what a script needs in order to act for that project:

| Field | Meaning |
|---|---|
| `repo` | The repository |
| `base` | The branch pull requests target |
| `runner` | Which box does this project's work |
| `pool` | Which account pool it may use |
| `lang` | The project's language setting |
| `chat_id`, `thread_id` | Which group, and which topic inside it |
| `aliases` | Other names people use for the project |
| `sweep` | Whether and when the PR sweeper visits |
| `e2e` | An optional end-to-end test setup |

The registry contains no secrets. Bot tokens live in separate files only the administrator can read. You could show the registry to a new teammate without risk.

### The rooms

```cards cols=2 caption="Where messages go"
[DM] Ahmed's private chat | Commands and voice notes in. Decisions that are truly his, and results he asked for, out. Nothing else.
[HQ] The headquarters forum | One topic per concern: decisions, fleet status, per-project chatter. Pollers post deploy lines here.
[team] Project groups | Where teammates talk. Only Digital Ahmed speaks to them, and never with internal names.
[box] Per-box control bots | A direct line to one machine's control session (chapter 6).
```

A comment in one poller states the first rule bluntly: deploy chatter goes to the forum, "never Ahmed's DM (his DM is CONTROL-only)".

::: note
A design exists for one forum topic per project, where each maestro logs into its own topic and anything Ahmed types in a topic reaches the control session. The specification was read. How much of it is live was not confirmed.
:::

### One voice to the team

Teammates see exactly one bot: **Digital Ahmed**. Whatever session actually wrote a reply, it is delivered in that one voice.

Before any text is sent to a team space it passes a small check, a linter, which refuses the message if it contains internal words: the service's codename, "maestro", the name of the system. The team should not have to learn the fleet's vocabulary to work with it. Comments on GitHub are written in English.

### The rule against stale warnings

On 4 October Ahmed said something by voice that became a memory file.

::: story 4 October: the warning that would not stop
A warning had been sent to Ahmed's private chat. The problem it described was fixed. The warning was sent again six hours later, and again six hours after that, because the watcher's rule was "remind every six hours" and nothing checked whether it was still true.
:::

The new rule has two parts.

**Before anything goes to his DM, re-check that it is still true now.** A warning is a claim about the present.

**Errors and fleet notes go to the lead session, not to him.** The watcher from chapter 18 now types one line headed "FLEET NOTES for the leader" into `M-CONTROL`. The lead session decides what, if anything, deserves his attention.

What remains for his private chat is short enough to memorise:

- **Decisions that are really his**, with the exact action he can take.
- **Results he asked for**, with the evidence.

## The daily rhythm

A few things happen at fixed times.

### The morning brief

At 08:00 UTC a script on box-1 gathers the **live** state of the fleet: the commit on production against the commit that should be there, whether the sites are up, the sessions on each box. Its header says what it must never be: "never a canned summary". It does not write prose itself. It hands the facts to a sender that speaks in a persona: the message in Ahmed's chat is in the team leader's voice, and the per-role detail goes to the headquarters topic.

### Good morning, goodbye, good night

As documented in the earlier book, three skills on the control Mac frame Ahmed's own day.

```flow caption="The three daily rituals (as documented)"
good-morning | Reads what yesterday's leaving sweep recorded and what the fleet did overnight.
goodbye | Inventories everything running, writes tomorrow's first briefing. Never kills work in flight.
good-night | A light check at midnight.
```

The second one carries the fleet's most emphatic rule. In the earlier book Ahmed writes that the goodbye ritual "never, under any circumstances, kills a session that has work in flight", and that it is "written in capital letters in three places because I violated it once".

::: note
These three skills live on the control Mac, which could not be read on the day of research. On box-1 a goodnight script and an overnight reporter on a ten-minute schedule were seen to exist.
:::

### The hourly sweep and the daily log

Chapter 18 described the hourly shell snapshot. Its output lands in the **daily control log**, one Markdown file per day. That same file receives every dispatch, merge and note recorded by `aq-dispatch`.

```markdown title="/opt/aqos/control/logs/2026-10-05.md (shape)"
## 07:07 sweep
production: up, deployed <sha> = main
open PRs: 4 (3 green, 1 pending)
disk: 31G free

### DISPATCH 07:28 -> M-SHOP-STAGING [local]
read steer-4 and report in 3 lines

### MERGE 09:15 M-SHOP
#312 merged, rollback <sha>

### NOTE 11:40
signing Mac offline; arm job waiting
```

These logs exist from 4 September 2026 onward. A whole day of the fleet, human-readable, in one file: what the machines looked like each hour, and every instruction that was given. If the lead session is lost, the thread is not.

### The Desk

As documented in the earlier book, Ahmed keeps one living page of everything waiting on him, called the Desk. On the fleet side, its present form is the three things you met in chapter 17: the decisions board, the file `NEEDS-AHMED.md`, and the single pinned message in the decisions topic. All three are rebuilt from the decisions table every two minutes.

## Reports as PDF

When Ahmed asks for a status report or a team report, a memory rule says how to deliver it: **both** a rendered PDF, sent as a Telegram document, **and** a short chat message with the headline numbers and the one decision he must take.

The reason is in the rule's own words: he reads on his phone while moving; "the PDF is what survives, the chat text is what he acts on". A chat message scrolls away. A PDF can be opened again next week, forwarded, or printed.

The PDF is built the plain way: the report is written as HTML with page styling and rendered by a tool called `weasyprint`. A second tool confirms the page count before it is sent. This book was produced through the same pipeline.

The rule also records a structure that worked:

```flow dir=v caption="The shape of a report that worked"
The short version | A table. If he reads nothing else, this is enough.
The single decision | The one thing he must choose.
Per person | What each teammate did.
Per project | Where each project stands.
Managed and not managed | What was handled, and what was not.
Waiting on him | Everything blocked on Ahmed.
Appendix | Detail for whoever wants it.
```

And one instruction for tone: "Report misses plainly." A report that hides what went wrong is not a report.

## Announcing replies

One last small ritual. Whenever the fleet answers a teammate's mention on GitHub, Ahmed gets one line: which repository and issue, who was answered, the gist, and the link. He does not have to approve it. He simply knows what was said in his name.

::: analogy
A well-run office has a simple rule about the boss's door. You knock for two things: a decision only he can make, and the result he asked you for. Everything else goes to the office manager, who decides whether it is worth a knock. And before you knock with bad news, you check whether it is still bad.
:::

::: key
Every kind of message has one room. The team hears one voice, Digital Ahmed, with no internal names. Ahmed's private chat is for his decisions and his requested results, and a warning is re-checked before it is sent. The day has a morning brief built from live facts, an hourly snapshot into a daily log, and reports that arrive as a PDF plus a short text.
:::

::: ahmed
A phone that buzzes for everything teaches you to stop reading it. So now very little is allowed to reach me. That is not because less is happening. It is because someone else reads it first.
:::
