# Architecture

AQOS is a set of small tools and conventions for running many AI coding agents (Claude Code, Codex, or any agent
that runs in a terminal thread) across a few servers, with one human in charge. Nothing here is a daemon you must
adopt whole: each tool works alone, reads plain files under `$AQOS_HOME` (default `~/.aqos`), and is configured by
environment variables (see [config/aqos.example.env](../config/aqos.example.env)).

## The shape of a fleet

```
                 human (phone / laptop)
                        │  reads one place: reports, pinned deliverables, decision cards
                        ▼
  ┌──────────── steering box (steer-1) ─────────────┐        ┌──── build box (build-1) ────┐
  │ steerer threads, one per organisation           │  ssh   │ aqos-heavy queue (N slots)  │
  │ helper threads, one per task                    │ ─────► │ builds, tests, browsers     │
  │ aqos-guard (renices stray heavy jobs)           │ rsync  │ at idle priority, capped    │
  │ aqos-report · aqos-decide · aqos-kb             │        └─────────────────────────────┘
  └─────────────────────────────────────────────────┘
```

- Steerer: a long-lived thread that owns one organisation. It plans, starts helpers, reads results, reports.
- Helper: a short thread with one brief. It reports progress with one keyed line and posts its deliverable once.
- Steering box: where threads run. It never builds.
- Build box: where heavy work runs, through one queue.

## The tools

| tool | pattern |
|---|---|
| `aqos-heavy` | Heavy-job queue. Global, first come first served, a few slots, waits for load, memory and disk, runs at idle priority with CPU and memory caps. From a steering box it ships the work tree to the build box and brings results back. |
| `aqos-guard` | Steering-box guard. When the box is overloaded it renices heavy processes to idle by PID and tells the owning thread to move the job. It never kills. |
| `aqos-priority` | Project priority and account balancing. Maps a project to a priority, picks the account with the most weekly room, keeps the best account for top-priority work when few are left (a lower-priority start queues, exit 3), places work on the least-loaded box that has the repo. Scoped accounts serve only their own organisation. |
| `aqos-report` | Reporting with no spam: keyed posts edited in place, a 24-hour dedupe, a rate cap with a queue, pins until acknowledged, an index of deliverables. File backend by default, Telegram optional. |
| `aqos-decide` | Decision cards: a question, two or three options, a recommendation. Idempotent by id. Rulings are recorded and relayed to the thread that asked. Renders a static HTML page of open and ruled decisions. |
| `aqos-kb` | Knowledge base as memory: markdown files with front matter, ranked search, and a `now` summary to read at session start. |
| `aqos-hygiene` | The cleanup sweep: which threads to settle, which stopped on a usage limit and can be revived, which pull requests a merged one superseded. Prints a plan; only settling is automated. |
| `aqos-notes-relay` | Reviewers leave notes on a published page; the relay files each note into the knowledge base under that page and tells the page's owner thread, grouped per run, idempotent. |

## How the pieces talk

The tools share nothing but files under `$AQOS_HOME` and two hook commands:

- `AQOS_THREADS_CMD` prints the fleet's threads as JSON lines (`aqos-hygiene` reads it).
- `AQOS_NOTIFY_THREAD_CMD` sends a message to a thread (`aqos-decide`, `aqos-guard`, `aqos-notes-relay` call it).

Point those at whatever runs your agents: a T3 Code server, tmux, a hosted agent API. That keeps AQOS free of any
one agent runner.

## What AQOS does not do

- Hold credentials. Config holds the path or the env-var name of a secret, never the value.
- Kill processes, merge, deploy or close pull requests on its own.
- Pool or share anyone's subscription logins. Account balancing reads a usage file you produce; it never moves
  tokens between machines.
