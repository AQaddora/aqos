%% track: all
%% kicker: The map for the rest of the book
# The layers, from phone to production and back

The last chapter told one story. This chapter turns the story into a map. Every later chapter lives somewhere on it, so it is worth two minutes of attention now.

## The whole path in one picture

```flow dir=v caption="The way down: from the phone to the lead session"
Ahmed, on a phone | A voice note or a typed message in his private Telegram chat with Digital Ahmed.
The Telegram service (hermes) | Checks the sender, transcribes voice, checks whether the message answers an open decision, then routes it.
The queue | One row in the `control_commands` table and one line appended to a per-session pickup file.
The pickup service | Drains the queue and types each line into the tmux session `M-CONTROL`.
M-CONTROL | The single lane. Reads, splits the request, writes handoff or steer files, dispatches, and logs each dispatch as `assign`.
```

Those five layers are the way **in**. They carry an instruction to one place and do nothing clever with it. The next six are where work is done, checked, shipped and reported.

```flow dir=v caption="The work, the gates, and the way back up"
Maestros `M-*` and sprints `S-*` | One per project or per task, each in its own tmux session and its own copy of the code.
Branch, then pull request | Work never goes straight to the main branch.
Review and fleet CI | The PR sweeper and maestro review read the change. `fleet-ci` runs the tests and posts commit statuses.
The auto-deploy poller | New commit on the deploy branch: build, push the image, deploy, then verify the live app reports that exact commit.
The report | One line onto the bus: plan, assign, result, error, deploy or note.
Back to Ahmed | The lane, read by M-CONTROL, becomes a short message, a PDF report, or a decision card with buttons.
```

## Where each layer lives

| Layer | What it is, in one line | Where it runs |
|---|---|---|
| Front door | A Python service that long-polls one Telegram bot | box-1, as a system service |
| Queue | A database table plus small files of JSON lines | box-1, under `/opt/aqos/state` |
| Pickup | A shell loop that types queued lines into tmux | box-1, as a system service |
| Lead session | Claude Code in a tmux session named `M-CONTROL` | box-1 |
| Workers | Claude Code in tmux sessions named `M-...` and `S-...` | Any runner box |
| Bus | One HTTP endpoint and one table, `agent_log` | box-1, reachable from every box |
| CI | A Python script, `fleet-ci`, that runs a repo's own workflow file | box-1, with heavy jobs sent to qa-box |
| Deploy | One cron script per project | box-1, acting on the app hosts |
| Watchdogs | Cron jobs and timers | Every box |
| Decisions | A small web app with a table, plus a drain script on cron | box-1 |

A beginner can read that table and see something reassuring: there is nothing exotic in it. A database table. Some files. Scripts on a timer. Sessions in `tmux`. Book 1 covered every one of those tools.

## Three ideas that repeat everywhere

When you read the scripts, the same three ideas appear again and again. Knowing them now will make the next twenty chapters feel familiar.

### 1. Files over memory

A session forgets. It can be cleared, moved to another account, or replaced by a new one tomorrow. So nothing important is allowed to live only inside a conversation. Instructions are written to a file and the session is sent one line pointing at the file. State is written to a status file. A lesson is written to a memory file. When a session is brought back after being cleared, the first thing it is told is to re-read its files, and explicitly **not** to try to reconstruct the conversation that was lost.

### 2. Verify, do not assume

The oldest bugs in the system have the same shape: something reported success, and it was not true. A command to type text into a session returned zero, but the text sat unsubmitted for 95 hours. An account was flagged "active", but it was dead. A build script exited cleanly, but production was still serving old code. The fixes all look alike: after acting, **look**. Read the screen back. Make a real call. Ask the running app which commit it is serving.

One line from a script header says it best:

> A flag is not evidence. A real call is.

### 3. Never block

Reporting must never stop the work it reports on. The script that posts a line to the bus has four rules written at its top in capitals: never block the caller, never fail the caller, never leak the secret, never spam. It always exits with success, even when the bus is down. The reasoning, in Ahmed's words from the earlier book: any reporting channel that can block is a reporting channel that will eventually stall your fleet.

The same idea protects Ahmed himself. A session that needs a decision from him is told to ask one short numbered question, report it up, and keep working on everything else.

```cards cols=3 caption="Three habits behind almost every script"
[1] Files over memory | If it matters tomorrow, it is in a file today.
[2] Verify | "Sent" is not "received". "Green" is not "reviewed". "Deployed" is not "live".
[3] Never block | Report in one line and keep working. Ask small, and keep working.
```

## Reading the rest of the book

From here the book walks down the map and back up.

- Chapters 4 and 5: the machines and the sessions that live on them.
- Chapters 6 to 8: the way down, from Telegram to a working session.
- Chapters 9 to 11: what holds the memory: files, the bus, the rulebooks.
- Chapters 12 to 16: the way out to users: review, QA, CI, deploy, iOS.
- Chapters 17 to 20: what keeps it alive: decisions, watchdogs, accounts, rituals.

::: analogy
An airport is a good model for the whole map. Passengers (instructions) enter through one checked door. A control tower (the lead session) never flies a plane; it assigns runways and listens to the radio. Pilots (workers) fly one route each. Nothing takes off without the checklist (CI). And there is a duty officer at night whose only job is to notice the plane that stopped answering.
:::

::: ahmed
If you get lost in a later chapter, come back to this page and find the layer. Every tool in the system has exactly one job on this map. When a tool tried to do two jobs, it usually broke.
:::
