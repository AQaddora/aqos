%% track: all
%% kicker: The name is the address
# Sessions: CONTROL, M-CONTROL, maestros and sprints

Every agent in AQOS is the same thing underneath: a Claude Code process running inside a named `tmux` session. What makes one a "maestro" and another a "sprint" is its name, the file it was born with, and how long it is expected to live.

## Why tmux

Book 1 introduced `tmux` as a way to keep a terminal alive after you close the window. That one property is the foundation here. A session started inside `tmux` on a server keeps running when the person who started it disconnects, sleeps or loses signal.

`tmux` also gives two abilities that the rest of AQOS depends on. Any script can **type into** a session by name (`tmux send-keys`) and can **read its screen** by name (`tmux capture-pane`). Dispatch, watchdogs and the decision buttons are all built from those two verbs.

::: analogy
Picture a building where the lights in each room stay on after you leave. Every room has a name on the door. You can slip a note under any door without going in, and you can look through the window to see what is on the desk. That is `tmux` for a fleet: named rooms, notes under doors, windows to look through.
:::

## The naming convention

Because scripts address sessions by name, the names follow a strict pattern.

| Name | Kind | Lifetime | Job |
|---|---|---|---|
| `CONTROL` | Box team leader | Long | Owns one machine. Sweeps, classifies, spawns, steers, reports. Does not do the work. |
| `M-CONTROL` | The top lane | Long | Lives on box-1. The one session Ahmed's Telegram messages land in, and the one that reads the whole lane. |
| `CONTROL-<NAME>` | Side control | One mission | A second control on the same box for a parallel mission. Cannot spawn further side controls. Retires when the mission lands. |
| `M-<PROJECT>` | Maestro | Long | Owns a project or a lane of work, such as a staging lane. Steers sprints, reviews, holds the context. |
| `S-<TOPIC>` | Sprint | One task | Born with a brief, works in its own copy of the code, opens a pull request, reports, ends. |

So when you see `S-SHOP-SWIFT` you already know three things: it is a sprint, it concerns the "shop" product, and its topic is the Swift side. When you see `M-SHOP-STAGING` you know it is a long-lived lead for the staging lane of the same product.

One project can have several maestros at once. The doctrine says so directly:

> One project can carry several maestros at once ... that is normal and correct, not a duplication bug. What is a bug is two maestros silently editing the same branch.

## The rule that defines a control

The fleet doctrine, in Ahmed's words and dated 24 September 2026, has two lines about what a control session is.

> A CONTROL that cannot describe its own machine is not a CONTROL. It is a tab.

> CONTROL steers. It does not execute. When CONTROL finds itself doing the work, it has already failed. Spawn a maestro and steer it instead.

The second line explains why the top session can stay useful for days. A session that is writing code fills its context with code. A session that only reads reports and writes instructions keeps a clear head. The site manager who picks up a hammer stops answering the phone.

## Seeing a box at a glance: `aq box`

A control must be able to describe its machine. The tool for that is `aq box`. Its own header calls it a "cheap shell" command with "no model calls": it costs nothing to run.

```term title="box-1"
$ aq box
BOX box-1  |  2026-10-05T19:20:00Z  |  up 20 days
  load 1.12 0.98 0.87   disk 31G free   mem 9.1Gi free

SESSION                    PANES    IDLE      WINDOW
M-CONTROL                  1        live      claude
M-SHOP-STAGING             1        4m        claude
S-SHOP-SWIFT               1        11h       claude
CONTROL                    1        38m       claude
```

The `IDLE` column is the useful one. A session that produced output in the last five minutes shows a green `live`. After that it shows minutes, up to two hours. Beyond two hours it shows hours, in red. A sprint that has been idle for eleven hours is either finished and forgotten or stuck, and either way someone should look. Chapter 18 explains who that someone is at three in the morning.

## The `aq` command

On a runner, `aq` is a tiny dispatcher: one word, then a verb.

| Command | What it does |
|---|---|
| `aq box` | Describe this machine and its sessions |
| `aq lane [n]` or `aq lane --all` | Read the last lines of the lane (chapter 10) |
| `aq up "<line>"` | Report one line up the lane |
| `aq side <name> "<mission>"` | Spawn a side control for a parallel mission |
| `aq doctrine` | Print the fleet doctrine |
| `aq ls` | List sessions |

::: note
The control Mac has a fuller `aq` with visual galleries of panes and tabs. That Mac was offline on the day of research, so those features are known here only from documentation and are not described in detail.
:::

## How a session is born

A session needs three things: a name, an account to run on, and a first instruction.

**The account.** The fleet runs on several Claude subscription accounts (chapter 19). A session is started through a small launcher, `aqos-claude-as <account>`, which pins it to one account by pointing Claude Code at that account's private folder. That folder holds the account's login, its transcripts, its memory files and its model setting. Sessions run as an unprivileged user named `aqos`, never as the administrator.

A consequence worth remembering: **a session keeps the account it started with**. If that account runs out, editing a configuration file does nothing. The session has to be moved, with its conversation, to another account. That move is one of the most carefully written tools in the system.

**The launch.** Sprints started from the queue use one script:

```term title="box-1"
$ /opt/aqos/sprints/launch-sprint.sh S-SHOP-WEB brief.md auto
```

The arguments are the session name, the file containing the brief, and an account. With `auto`, the script picks the least recently used active account, so work rotates instead of draining one account. The account's token is read from a file. It is never passed on the command line, where it would be visible in the process list.

**The first instruction.** A sprint is born with a written spec. The fleet's template for that spec has six parts.

```flow dir=v caption="The sprint spec template"
Header | Which project, which repositories, which branch.
Verified context | Everything already known, "so the sprint never re-derives or re-litigates".
Build requirements | What must exist at the end.
Quality gates | Test first. Two code-review passes. An acceptance test for what the user sees.
Flow | Commit small, push the branch, open a pull request. Never merge unless the spec explicitly grants it.
Final report | The honest state. "Blocked/partial beats cosmetic done."
```

Two sentences from that template deserve to be read slowly. The first: "NEVER merge unless the spec explicitly grants merge-on-green with a named acceptance gate." A sprint's job ends at a pull request. The second: "If a request is TOO BIG for one sprint, it is DECOMPOSED into multiple dispatches." A sprint is small on purpose.

## Side controls

Sometimes a whole separate mission has to run on a box without disturbing its main control: a migration, an investigation, writing a book. For that there is a **side control**:

```term title="box-1"
$ aq side BOOKS "write and render the three books, do not publish"
```

This creates a session named `CONTROL-BOOKS` with a nine-line birth note: your mission, who spawned you, read the doctrine, run `aq box`, you own ONE mission, report on the four triggers, never kill a session, you do not spawn further side controls, retire when it lands. The limit on spawning is deliberate. A control that can create controls that can create controls is how a tidy fleet becomes a crowd.

## The one thing nobody does

One rule in the doctrine is marked absolute:

> Never `tmux kill-session`. Ever.

A session may hold work that exists nowhere else: an uncommitted change, a half-written plan, the only copy of a line of reasoning. Killing it to "clean up" can destroy hours. So sessions are steered, moved between accounts, cleared and revived, or left to retire. They are not killed. A new rule or skill applies to the next session; running ones are steered, never restarted to pick it up.

::: key
A session is Claude Code inside a named `tmux` room. The name tells you its kind. Controls steer and never execute. Maestros hold a project's context. Sprints do one task and end at a pull request. Nobody kills a session.
:::

::: ahmed
I broke this rule once, and a session with work in flight paid for it. Since then it is written in capital letters in three places. If you are not sure a session is finished, it is not finished.
:::
