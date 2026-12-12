%% track: all
%% kicker: Sessions die. Files stay.
# Files over memory: handoffs, steers, briefs and status

In the last chapter the lead session "wrote it down" before sending anything. This chapter is about what it writes, where, and why the habit of writing instructions into files is the most important design decision in AQOS.

## The problem files solve

A Claude Code session holds its understanding in a conversation. That conversation can end in many ways. The session can hit a usage limit. It can be moved to another account. Its context can fill up and be cleared. A safety check can lock it. The machine can restart.

If the only copy of "what you were asked to do and what you have learned so far" is inside that conversation, every one of those events is a small amnesia. With twenty sessions, amnesia is a daily event.

So the rule is: **the instruction lives in a file, and the session is sent one line that points at the file.** The session is the worker. The file is the job.

::: analogy
A hospital does not rely on the day nurse remembering to tell the night nurse everything. There is a handover sheet at the end of every bed: what this patient has, what was given, what to watch for, what must not be done. The night nurse may never have met the patient. The sheet is enough.
:::

## The families of files

Several kinds of file exist. They live in two places: a handoffs folder under the fleet user's home, and the shared state folder.

| File | What it is |
|---|---|
| `handoffs/<SESSION>.md` | The birth certificate of a maestro or side control: mission, rules, what is already known, steps. |
| `handoffs/<SESSION>-steer-N.md` | A numbered course correction for a running session. |
| `state/S-<X>-BRIEF.md` | The brief a sprint was born with. |
| `state/S-<X>-STATUS.md` | The status file that sprint must keep current. |
| `state/M-CONTROL-MISSION.md` | The lead session's standing mission. |
| `state/M-CONTROL-STATUS.md` | The lead session's running picture of everything in flight. |
| `state/M-CONTROL-HANDOFF.md` | The lead session's note to its own next incarnation. |
| Plan and contract files | For example a production-promotion plan with numbered preconditions, or a contract shared by two sessions. |

## Anatomy of a handoff

Here is the shape of a real maestro handoff, with the content made generic.

```markdown title="handoffs/M-SHOP-STAGING.md (shape)"
# Maestro: M-SHOP-STAGING (box: box-1).
Spawned 2026-10-04 by M-CONTROL.

## Mission
1. <first ask>
2. <second ask>
3. <third ask>
Nothing goes to prod.

## Hard rules
- Never merge into main.
- Touch only the rehearsal services.
- Never kill a tmux session.
- Models: the strongest ones only.
- Report with `aq up --kind ...`.
- If you need Ahmed: ONE short numbered question, reported up.
  Keep working on everything else.

## What is already known (do not re-derive)
- Open pull requests: ...
- Known facts: ...
- Known dead ends: ...

## Steps
1. ...
2. If X is true, STOP and report up.
```

Each section answers a question a new worker would otherwise waste time on.

**Mission** answers "what am I here for?" and, just as important, ends with what is out of bounds.

**Hard rules** answer "what must I never do, whatever seems reasonable in the moment?" Notice the rule about questions. A session is not allowed to stop and wait for Ahmed. It asks one small question, sends it up, and continues with everything that does not depend on the answer.

**What is already known** is the section most people forget when they brief an AI. Without it, a capable session spends its first hour rediscovering things the sender already knew, and sometimes re-opening decisions that were already made. The sprint template states the purpose in one phrase: so the session "never re-derives or re-litigates".

**Steps** include explicit stop points. "If X is true, STOP and report up" turns a dangerous surprise into a planned pause.

## Anatomy of a steer

A steer file is shorter and has a different job. The session is already working; something has changed.

```markdown title="handoffs/M-SHOP-STAGING-steer-4.md (shape)"
# Steer 4: M-SHOP-STAGING. Source: Ahmed, voice 19:21 UTC.

## His words
"<the sentence, quoted>" (translated: <...>)

## What stands from steer 3
- ...

## Additions, in order
A. ...
B. ...

## Still forbidden
- Production. Main.

## Report when
- A is done, with evidence.
```

Three things make this format work. It quotes Ahmed's actual words, so the session can judge the intent and not only the lead session's interpretation. It says what **still stands**, so a correction does not accidentally cancel earlier instructions. And it repeats what is forbidden, every time. One maestro reached steer-8 in two days. By the eighth correction, a session that was only told the changes would have lost track of the limits.

## The four parts of a good brief

As documented in Ahmed's earlier book, he writes briefs in four parts:

```cards cols=2 caption="The four-part brief"
[1] The intent | In his own words. Why this matters, what "good" looks like.
[2] The facts | What is known and verified. Links, numbers, file paths.
[3] The standing rules | What is never allowed here.
[4] What he wants back | The exact form of the answer: a PR, three lines, a screenshot, a PDF.
```

Suggestions about **how** to do the work go in a separate block that the agent is free to discard. The reason is a line worth remembering: "A brief that enumerates the method caps the agent at the author's altitude." If you dictate every step, the best you can get back is your own plan, executed.

## Status files: the other direction

Instructions flow down in handoffs and steers. Understanding flows back up in status files. A sprint is required to keep its `STATUS` file current: what is done, what is in progress, what is blocked and on whom.

The lead session keeps one too. `M-CONTROL-STATUS.md` is its running picture of the whole fleet's work: who was asked what, what has landed, what is waiting on Ahmed. If the lead session is cleared, the next incarnation reads that file and is back in the picture within a minute.

## The proof: what a revived session is told

The clearest evidence that files are the real memory is the text typed into a session after it has been cleared and brought back. It is a fixed prompt, and it says, in summary:

> Re-read your memory index and the mission and state files for this session. Reply with a three-line status, then wait. Do not try to reconstruct the conversation that was cleared.

The last sentence is the important one. The lost conversation is treated as gone. Guessing at it would be worse than starting from the files, because a guess looks like knowledge.

## Two halves, one contract

Files also solve a coordination problem between sessions that never talk to each other.

::: story 5 October: one text, two builders
A feature needed work on the web side and on the iOS side. The web side wrote a **contract file** describing exactly what each side would send and expect. The Swift sprint built its half against that text and reported "core landed + green". While doing so it found a problem with one line of the contract. It did not quietly build something different. It sent the finding back through `M-CONTROL`, so the contract itself could be corrected and both halves would still agree.
:::

Two sessions, two languages, two machines, and the thing keeping them aligned was a Markdown file.

## One short section that saves an afternoon

One handoff written on 24 September, when a maestro was promoted to lead a whole project lane, contains a section with a wonderful title: "Things that will bite you if nobody tells you". It lists the traps the previous lead already fell into, including the 95-hour dead dispatch from the last chapter. It also says that no duplicate work had happened, and then adds: "but verify that yourself before trusting it".

That is the tone of a good handoff. It shares what it knows and is honest about how sure it is.

::: key
The instruction lives in a file; the session gets one line pointing to it. A handoff says the mission, the hard rules, what is already known, and where to stop. A steer quotes the new words, says what still stands, and repeats what is forbidden. After a reset, a session reads its files and does not guess.
:::

::: ahmed
I used to explain things to a session and feel productive. Then the session ended and my explanation ended with it. Now I ask one question before I type anything long: where does this live when the session is gone?
:::
