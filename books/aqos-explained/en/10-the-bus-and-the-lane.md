%% track: all
%% kicker: One line, say who you are, keep working
# The bus and the lane: how everything reports

Instructions have travelled down. Now the question turns around. With seventeen sessions on one box and more on others, how does anyone know what happened without opening every screen? The answer is one of the oldest and simplest parts of AQOS: every session can post **one line**, all lines go into **one table**, and one command reads the part that matters.

The table and its plumbing are called the **bus**. The filtered view that controls and maestros report into is called the **lane**.

## Posting a line

A session reports with one command.

```term title="inside any session"
$ aq-report-up --kind result "web half landed, PR #214, tests green"
$ aq up --kind error "cannot push images from this box: AccessDenied"
```

`aq up` is a short alias for the same thing. The `--kind` is one of six words.

```cards cols=3 caption="The six kinds of report"
[plan] I am about to | What the session intends to do, before it starts.
[assign] I gave work to | A dispatch: who was given what.
[result] It landed | Finished work, with the evidence.
[error] It broke | A failure, with what was seen.
[deploy] It is live | A deploy outcome.
[note] Worth knowing | Everything else. The default.
```

The command adds a stamp to the front of the line by itself: the box name from the box file, and the session name from `tmux`. The writer does not have to say who they are, and cannot get it wrong.

## What happens to the line

Four small steps carry the line from a session to a table.

```flow dir=v caption="The life of one report line"
`aq-report-up` | Adds the `[box | session]` stamp and marks the line as belonging to the control lane.
`aqos-report` | A small shell script, present on every box, posts the line to the Telegram service's local HTTP endpoint, with a shared secret read from a file.
The log bus | Writes one row into the `agent_log` table and returns immediately.
Later, separately | A ticker gathers undelivered rows into a digest for Telegram.
```

The row has a handful of columns: an id, the actor, the kind, the project, the text, an optional reference, a timestamp, whether it has been delivered to Telegram yet, and an event id used to avoid duplicates.

## The four NEVERs

The script that posts the line, `aqos-report`, has four rules written at its top. They are the reason the bus can be trusted with everything.

| Rule | What it means in practice |
|---|---|
| **NEVER block the caller** | Hard timeouts. No retries in the foreground. A session never waits on the bus. |
| **NEVER fail the caller** | It always exits with success, even if it is not configured or the bus is down. A script that reports can never break because reporting broke. |
| **NEVER leak the secret** | The shared secret is read from a file and never printed. |
| **NEVER spam** | An identical line sent again within 10 minutes is dropped. |

Think about the alternative. If reporting could fail, careful authors would wrap every report in error handling, or stop reporting to be safe. If reporting could hang, one network problem would freeze every session at the moment it tried to say "done". Ahmed's sentence from the earlier book sums up the design: any reporting channel that can block is a reporting channel that will eventually stall your fleet.

::: analogy
A site radio works because of its etiquette. You press the button, say who you are and one short sentence, and release. You do not wait for a reply. You never stop pouring concrete to chat. And if the radio is dead, you keep working and try again later.
:::

## Reading the lane

The reading side is one command.

```term title="box-1"
$ aq lane 5
10-04 13:48  assign  [box-1 | M-CONTROL] spawned maestro
             M-SHOP-STAGING on box-1: integration branches,
             NOT main
10-04 13:49  plan    [box-1 | M-SHOP-STAGING] started: building
             integration branches, testing rehearsal
10-04 13:49  error   [box-1 | M-SHOP-STAGING] box-1 CANNOT
             push images or read secrets: AccessDenied
10-04 18:48  deploy  [box-1 | CONTROL] [staging] <repo>@b97bcf78
             live in 18m, server web verified on running tasks
10-05 08:37  result  [box-1 | S-SHOP-SWIFT] client-actions v1:
             CORE LANDED + GREEN
```

Read those five lines as a story and you have most of two days. A maestro was spawned with clear limits. It announced its plan. Within a minute it hit a wall and said so plainly. By evening, staging was deploying itself. The next morning the iOS half of a feature landed.

By default `aq lane` shows only lines posted to the control lane: what controls and maestros reported up. With `--all` it shows everything on the bus. From another box, the same command runs the same query over ssh.

## When to speak: the four triggers

A bus that everyone writes to all the time is noise. The doctrine names exactly four moments when a control or maestro must report, "always, and keep each to one line".

1. **Ahmed gave me a directive.** His intent, close to his words, and which box he typed it at.
2. **I spawned something.** What, and its mission.
3. **It landed, or it broke.** With the evidence: a pull request, a build number, a URL.
4. **I am blocked on Ahmed.** The decision needed, stated small.

Everything else is optional. Those four are not.

## The numbers on one day

On 5 October 2026 the table was counted.

| Measure | Count |
|---|---|
| Rows in `agent_log` since about 9 August | 16,461 |
| of kind `note` | 13,383 |
| of kind `status` | 2,004 |
| of kind `result` | 881 |
| of kind `error` | 68 |
| of kind `assign` | 47 |
| of kind `deploy` | 35 |
| of kind `plan` | 14 |
| Owner commands routed to a control session | 319 |

The shape is what you would hope for. Most lines are small notes. Results outnumber errors by more than ten to one. The careful kinds, `plan` and `assign`, are rare, because they are used only at the top of the lane. (`status` is an older kind still present in the history.)

## From the table to the phone: the digest

Rows do not go to Telegram one at a time. Each row waits, marked undelivered, until a ticker comes around and gathers **all** undelivered rows into **one** message. The code comment explains why: "a chatty bus that gets muted is worse than no bus".

Three limits keep the digest readable:

- At most 5 lines per actor, so a session stuck in a crash loop cannot drown the others.
- At most 200 rows per flush.
- The message is split into chunks under Telegram's limit of 4,096 characters.

The last limit has a story behind it.

::: story 11 to 12 August: 1,827 ticks
Before chunking existed, one digest grew larger than Telegram accepts. Telegram rejected it. Because the send failed, nothing was marked delivered. On the next tick the digest was rebuilt, now a little bigger. It was rejected again. The bus stayed wedged like that for 1,827 ticks in a row. Nothing was lost, but nothing arrived either.
:::

## One event, one message

A different bug showed up as a screenshot: one decision had reached Ahmed three times, under three different sender labels. The same event had been reported by three sessions, each stamping its own name on it.

The fix gives every event a stable fingerprint, the `event_id`, computed from **what happened**. For kinds that are really decisions (`ask`, `blocked`, `decision`), the sender's label is deliberately left out of the fingerprint, so relabelling cannot turn one event into three. Before sending, a ledger table is checked. The event is marked as announced only **after** Telegram confirms the send. The order matters: marking first and sending second would silently swallow any event whose send failed. Repeats are suppressed for six hours.

## Closing a session with a brief

As documented in the announce doctrine, there is one more way onto the bus that needs no command at all. When a Claude Code session stops, a hook scans the end of its transcript for a short block between two markers. That block is the session's **close brief**: two to four sentences in the first person saying what shipped, what state was verified, what is still open, and the next action. If the block is there, it is posted as a `result`. If the session wrote none, the last part of its output is posted as a `note` with the prefix "(no close brief)". Either way, the fleet finds out the session has ended.

::: note
As documented, the control Mac also listens to the bus and speaks reports aloud. That Mac could not be read on the day of research, so the voice side is not described here.
:::

## Nine voices

Lines on the bus can carry a **persona**: one of nine fixed roles a session can speak as. They are leader, architect, researcher, designer, builder, reviewer, creative, accountant and assistant. A session's persona comes from a one-line file in its folder or from its environment. Two rules apply: only the leader speaks to Ahmed directly, and nobody invents a tenth.

::: key
Every session can post one line with a kind. The poster never blocks and never fails. One table holds everything; `aq lane` reads what the leads reported. Four moments require a report. Digests are batched and chunked, and one event produces one message.
:::

::: ahmed
Before the lane I had ten tabs. Each one knew something true. Nothing knew all of it. I did not need smarter agents. I needed one place where each of them says one sentence.
:::
