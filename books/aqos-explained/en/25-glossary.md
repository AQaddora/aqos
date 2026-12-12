%% number: no
%% track: ref
%% kicker: The words of this book
# Glossary

The words below are used with these meanings inside AQOS. Many are ordinary engineering words; a few are the fleet's own.

## People and sessions

| Term | Meaning |
|---|---|
| **Digital Ahmed** | The one bot the team sees on Telegram, and the name on this book's message boxes. Whatever session wrote a reply, the team hears this one voice. |
| **session** | One Claude Code process running inside a named `tmux` session. |
| **tmux** | A terminal tool that keeps sessions alive after you disconnect, and lets scripts type into them and read their screens by name. |
| **pane** | The visible screen of a `tmux` session. |
| **CONTROL** | The session that leads one box. It steers and never executes. |
| **M-CONTROL** | The top lead session, on box-1. Ahmed's messages land here, and it reads the whole lane. |
| **maestro** | A long-lived session named `M-...` that owns a project or a lane of work. |
| **sprint** | A short-lived session named `S-...` born with a brief to do one task and end at a pull request. |
| **side control** | A session named `CONTROL-<NAME>` that runs one parallel mission on a box and then retires. |
| **persona** | One of nine fixed roles a session can speak as on the bus. Only the leader speaks to Ahmed. |

## Machines

| Term | Meaning |
|---|---|
| **fleet** | All the machines and the sessions on them, taken together. |
| **box** | One machine in the fleet. |
| **runner** | A Linux box that runs working sessions. |
| **control Mac** | Ahmed's laptop. Dispatches and records; does almost no work. |
| **signing Mac** | The only machine that can sign and upload iOS builds. |
| **app host** | A server that hosts running applications. Never runs sprints. |
| **registry** | The file that maps projects to their repositories, groups, topics and settings. |
| **topic** | A thread inside a Telegram forum group, used as a room for one concern. |

## Instructions and files

| Term | Meaning |
|---|---|
| **dispatch** | Giving a piece of work to a session. Also the tool `aq-dispatch`. |
| **steer** | A course correction to a session already working. Also the tool `aqos-steer` and the numbered steer files. |
| **handoff** | The file a maestro or side control is born with: mission, hard rules, what is known, steps. |
| **brief** | The file a sprint is born with. |
| **status file** | The file a session keeps current with what is done, in progress and blocked. |
| **contract file** | A shared text two sessions build against so their halves fit. |
| **memory file** | One remembered fact with its Why and How to apply, listed in an index that loads at session start. |
| **doctrine** | The fleet's standing rulebooks. |
| **skill** | Packaged instructions a session loads for a kind of task. |

## Reporting

| Term | Meaning |
|---|---|
| **bus** | The single table, `agent_log`, and the plumbing that every session's one-line reports go into. |
| **lane** | The filtered view of the bus that controls and maestros report up into. Read with `aq lane`. |
| **report-up** | Posting one line to the lane with `aq-report-up` or `aq up`. |
| **kind** | The type of a report line: plan, assign, result, error, deploy or note. |
| **the four triggers** | The four moments a lead must report: a directive from Ahmed, something spawned, something landed or broke, blocked on Ahmed. |
| **digest** (message) | One Telegram message that batches many undelivered bus lines. |
| **close brief** | A short first-person summary a session leaves at its end, posted to the bus by a hook. |
| **evidence** | The thing that proves a claim: a pull request link, a build number, a screenshot, a URL. |

## Quality and shipping

| Term | Meaning |
|---|---|
| **pull request (PR)** | A proposal to merge a branch, with a page for review. See Book 2. |
| **commit status** | A small green, red or pending mark that any tool can attach to a commit through GitHub's API. |
| **CI** | Continuous integration: running tests automatically on every change. |
| **CD** | Continuous delivery or deployment: getting a tested change to users automatically. |
| **workflow, job, step** | The parts of a CI definition file. See Book 2. |
| **fleet-ci** | The fleet's own tool that runs a repository's workflow file on fleet machines and reports commit statuses. |
| **green / red** | Passing / failing. |
| **PR sweeper** | A scheduled reviewer that reads open pull requests and comments as Digital Ahmed. |
| **poller** | A scheduled script that checks for something new and acts on it, such as an auto-deploy poller. |
| **staging** | A rehearsal copy of the application, separate from the real one. |
| **production** | The real application that users use. |
| **promote** | Move a version from staging to production. |
| **rollback** | Return production to the previous version. |
| **health check** | An address on the live application that reports whether it is working and which commit it is serving. |
| **digest** (image) | The exact fingerprint of a built container image. |
| **TestFlight** | Apple's service for distributing test builds of an iOS app. |
| **signing** | Apple's requirement that an app be cryptographically signed, on a Mac, before upload. |
| **lease** | Lending a key for the length of one command and destroying the copy afterwards. |

## Staying alive

| Term | Meaning |
|---|---|
| **decision** | A record of a question only Ahmed can settle, with options, one recommendation, evidence and a cost of delay. |
| **cost of delay** | What breaks or stays exposed while a decision waits. It orders the list. |
| **pool** | The set of Claude accounts the fleet runs on. |
| **account** | One Claude subscription with its own rolling allowance. |
| **quota** | An account's allowance in a time window. |
| **fence** | A block placed on an account until its real reset time. |
| **fill reserve** | An account kept back while primaries still have room. |
| **switch** | Moving a session to another account with its conversation attached. |
| **resume** | Restarting a session in the same conversation, using its conversation id. |
| **revive** | Bringing back a blocked session, by moving it or by clearing it and re-reading its files. |
| **watchdog** | A scheduled script that notices one kind of quiet failure and does one safe thing. |
| **keeper** | The script that keeps the sprint queue moving by re-testing fenced accounts. |
| **janitor** | The script that frees disk space by deleting only provably safe copies of code. |
| **cron, timer, service** | The operating system's ways of running something on a schedule or keeping it running. See Book 1. |
