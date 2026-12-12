%% track: all
%% kicker: Teach it once, in the place everyone reads
# Memory, doctrine and skills

A handoff tells one session about one job. But some knowledge is not about a job. "This person wants reports as PDF." "CI no longer runs on the hosted service." "Never review a teammate's private repository without asking." Knowledge like that should reach every session, forever, without anyone repeating it. AQOS has three containers for it.

```cards cols=3
[memory] Facts and preferences | One small file per fact, plus a one-page index that loads when a session starts.
[doctrine] Standing rules | A few rulebooks about how the fleet behaves: control, announcements, accounts.
[skills] How to do a kind of task | Packaged instructions a session loads when the task calls for them.
```

## Memory files

Each account store has a `memory` folder. Inside it is an index file, `MEMORY.md`, and one Markdown file per remembered fact.

The **index** is one line per file. It loads at the start of every session, so it must stay short. Here are a few index lines, made generic:

```markdown title="memory/MEMORY.md (genericised lines)"
- [fleet-ci replaces Actions] Actions billing-locked since
  2026-10-04; checks run via /opt/aqos/bin/fleet-ci
- [No stale warnings to Ahmed] re-check before DMing him;
  fleet notes go to the leader session, not his DM
- [Ahmed wants PDF reports] status reports = PDF on Telegram
  plus a text summary
- [Stay off repos that are not ours] a teammate's own repo is
  never reviewed; ask Ahmed first
```

Each line is a title and a hook: just enough for a session to know the fact exists and when it is relevant. A session opens the full file only when the topic comes up.

The **file** behind each line has a small header (a name, a description, and a type: feedback, project, reference or user) and then a body with three parts.

```flow caption="The three parts of a memory file"
The rule or fact | What is true, stated plainly.
Why | The event that produced it, often with a date and Ahmed's words.
How to apply | What to do differently because of it.
```

The **Why** is not decoration. A rule without a reason gets applied in the wrong place, or dropped the first time it is inconvenient. A rule with its reason attached can be judged: does this situation match the one that created the rule?

::: analogy
A new employee does not absorb a company's history through the walls. On the first day they get a one-page index, and a filing cabinet they can open when a topic comes up. Every drawer has a label, and the label says why the rule exists. Nobody reads the whole cabinet. Everybody reads the index.
:::

### Memory can be wrong

Memory files are written by sessions and by Ahmed, in a hurry, after something happened. Sometimes they are wrong, or become wrong.

::: story The note that blocked the only signing machine
One memory note said never to build on the signing Mac, because it is Ahmed's personal machine. Later, that note was used to stop a release: a session refused to use the only machine that can sign an iOS build. The build session pushed back and quoted Ahmed's actual clearance. The note was rewritten, and the new version includes a paragraph titled "why this note was rewritten".
:::

That last touch matters. The correction does not erase the mistake. It records it, so a future reader understands both the rule and the trap next to it.

### Memory travels

Memory belongs to an account's store, and sessions get moved between accounts when one runs out. The tools that move a session copy its memory folder along with its transcript. A session that changes accounts arrives with its conversation and its memory intact.

### How many

On the day of research the account store behind this very investigation held 18 memory files. Ahmed's earlier book counted 274 across his main setup. Both numbers are true; they are different stores on different machines. The honest summary is that the count depends on where you look, and the index is what keeps any of them usable.

## Doctrine

"Doctrine" is the fleet's word for its rulebooks. Four were read for this book.

| Document | What it governs |
|---|---|
| The fleet control doctrine | What a control is, how lanes work, the four triggers, the rule against killing sessions. Six sections. |
| The announce doctrine | What reaches Telegram, in what form, and how duplicates are prevented. |
| The account policy | How accounts are used, shared and protected (chapter 19). |
| The runner handbook | How a runner box is set up, with a list of "known sharp edges". |

You have already met lines from the first one: "CONTROL steers. It does not execute." A session can print the doctrine at any time with `aq doctrine`, and a side control's birth note tells it to read the doctrine before doing anything else.

As documented in the earlier book, Ahmed also keeps a personal rulebook of about a hundred rules, each written from a real failure and synced into the instruction file of every tool he uses. Its first rule is "verify the pipeline before changing the code".

## Skills

A **skill** is a packaged set of instructions for a kind of task. Where a memory file says "this is true here", a skill says "this is how we do this kind of work". A session loads a skill when the task calls for it, and its instructions replace the session's improvised approach.

On the day of research, 53 skills were installed for the fleet user on box-1. They fall into a few families:

```cards cols=2 caption="Families of skills on box-1"
[engineering] Building and fixing | Test-driven development, implementing a spec, code review, diagnosing bugs, QA, triage, resolving merge conflicts, turning a request into a spec or into tickets.
[handoff] Passing work on | Writing a handoff another session can pick up cold.
[writing] Writing and teaching | Course and document work.
[media] Media | Video and image tasks.
```

As documented in the earlier book, Ahmed's main setup has more, 64 at that time, including the daily rituals (chapter 20) and business tasks. Those live on the control Mac.

## The principle behind all three

There is one sentence in the earlier book that explains why these containers exist:

> When I catch an agent doing something wrong, the fix is never to correct that agent. It is to write the rule into the file that the next five hundred agents read.

Correcting a session fixes one conversation. It will end, and the next session will make the same mistake. Writing the rule into memory, doctrine or a skill fixes every conversation that comes after.

This is also why a running maestro is never restarted just to pick up a new rule. New rules apply to the next session. Running ones are steered, with a steer file that tells them the new rule directly.

```flow caption="Where a lesson goes"
Something goes wrong | A session does the wrong thing, or Ahmed says "not like that".
Name it | What is the rule? Why?
Choose the container | A fact or preference: memory. A standing behaviour: doctrine. A way of doing a task: a skill.
Steer the living | Running sessions get a steer. Future sessions read the file.
```

::: key
Memory holds facts with their reasons, behind a one-page index. Doctrine holds the standing rules of the fleet. Skills hold the method for a kind of task. A lesson is written where the next session will read it, not explained to the one that happened to be there.
:::

::: ahmed
If I explain the same thing twice, the second time is my fault. The first time, I should have written it in the place where everyone reads.
:::
