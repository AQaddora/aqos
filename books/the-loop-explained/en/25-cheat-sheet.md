%% number: no
%% track: ref
%% kicker: The whole loop on two pages
# Cheat sheet

Paths are relative to `~/loop`. Scripts are in `bin/`.

## The stations

```text
task -> agent -> review -> deploy -> lesson
  ^                                    |
  +------------------------------------+
```

## The scripts

| Script | Use | Exit codes | Chapter |
|---|---|---|---|
| `steer` | `steer <session> "<message>"`, prints `submitted after N Enter` | 0 submitted, 3 still pending, 1 no such session | 5 |
| `report` | `report <kind> "<one line>"` | always 0 | 7 |
| `launch` | `launch <S-NAME> <brief-file>` | 0 started, 1 refused | 8 |
| `review` | `review <branch>`, writes `qa/<sha>/review.md` | 0 approve, 1 changes requested, 2 could not review | 13 |
| `fixloop` | `fixloop <branch>` | 0 green, 1 escalated after two passes | 14 |
| `qa-verdict` | `qa-verdict <sha>`, prints one word | 0 PASS or SKIP, 1 FAIL, 2 ERROR | 16 |
| `qa-shots` | `qa-shots <branch>`, writes `qa/<sha>/` | same as `qa-verdict` | 17 |
| `qa-post` | `qa-post <pr>`, posts status and comment | 0 posted, 1 not posted | 18 |
| `qa-watch` | no arguments, one tick | 0 | 19 |
| `deploy-poll` | no arguments, one tick | 0 | 20 |
| `promote` | `promote <full commit id>` | 0 done or dry run, 1 refused | 21 |
| `guard` | no arguments, one tick | 0 | 22 |

## The helpers

| Helper | What it does | Chapter |
|---|---|---|
| `fix-agent <check-log>` | One bounded agent run, called by `fixloop` | 14 |
| `qa-routes <base> <head>` | Prints the routes a change touched | 16 |
| `shoot.js <url> <dir> <route...>` | One picture and one JSON per route and width | 16 |
| `qa-one <branch>` | The first wrapper around the verdict, replaced by `qa-shots` | 16 |
| `qa-photo <commit> <dir> <route...>` | Serves one commit and photographs it | 17 |
| `qa-specs <sha> <out-file>` | Runs `check.sh` on a commit, keeps its exit code | 17 |
| `deploy-step <sha>` | Starts a release, stops the old one by its PID | 20 |

## The files

| Path | What it holds |
|---|---|
| `shop/` | The repository, branch `main` |
| `shop/CLAUDE.md` | The standing rule, read by every session |
| `remote/shop.git` | The bare repository standing in for GitHub |
| `work/<TASK>/` | One copy of the code per task |
| `state/S-*-BRIEF.md` | What a task session was born with |
| `state/S-*-STATUS.md` | Done, in progress, blocked |
| `state/M-RONZA-MISSION.md`, `M-RONZA-STATUS.md` | The lead's mission and state |
| `state/*-CONTRACT.md` | What two halves build against |
| `state/NEEDS-ME.md` | Decisions waiting on a person |
| `state/ARMED` | One commit id, one use |
| `memory/` | `MEMORY.md` plus one file per fact |
| `logs/lane.log` | The bus |
| `qa/routing.json` | Changed files to routes |
| `qa/<sha>/` | Shots, verdict and review for one commit |
| `qa/seen/` | Which commits `qa-watch` has tried, and how often |
| `releases/<sha>/` | One folder per deployed commit |
| `RULES.md` | The lessons |

## The six kinds

| Kind | Say it when |
|---|---|
| `plan` | You have decided what happens next |
| `assign` | Work went to a session |
| `result` | Something landed, with evidence |
| `error` | Something broke |
| `deploy` | A commit reached a running copy |
| `note` | Anything else worth one line |

## The four verdicts

| Word | Meaning | Exit |
|---|---|---|
| PASS | Seen and green: every expected shot taken, specs passed | 0 |
| SKIP | Nothing to look at: no user interface touched | 0 |
| FAIL | Something is wrong: a shot missing, or a spec failed | 1 |
| ERROR | The test itself broke. This says nothing about the change. | 2 |

## What ships alone

A change ships to staging when it is reviewed, green and validated. These stay with a person: destroying customer data, DNS, money, production, and accepting a security risk.

## A brief

```markdown title="state/S-<NAME>-BRIEF.md"
# Brief: S-<NAME>
## What Ronza wants (her words)
## What is known
## Standing rules
## What I want back
```

## A decision

```markdown title="one entry in state/NEEDS-ME.md"
### D-<number> | <one-line title>
Cost of delay: <what waiting costs>
Awaiting: <session>
Ask: <one sentence, in her words>
- A: <option> (recommended): <consequence>
- B: <option>: <consequence>
- C: keep it as it is: nothing changes, recorded as a decision
Evidence: <files, commits>
Reply: D-<number> A
```

## A rule

```markdown title="one entry in RULES.md"
## <date>: <what happened, in a line>
Words: "<what was said>" (<who>)
Failure: <what went wrong, with names>
Rule: <what to do from now on>
Why: <the reason>
```

## Where a lesson goes

| It is | Put it in |
|---|---|
| Something a script can refuse | The script, with the date and reason above it |
| A fact or preference | `memory/` |
| A standing behaviour | `RULES.md` or `CLAUDE.md` |
| A way of doing a task | A skill |
| News for a running session | `steer` |

## Sessions by hand

| Command | What it does |
|---|---|
| `tmux new-session -d -s S-RONZA-X` | Start a named session, detached |
| `tmux send-keys -t =S-RONZA-X: -l "text"` | Type text literally into that exact session |
| `tmux send-keys -t =S-RONZA-X: Enter` | Press Enter, as a separate key |
| `tmux capture-pane -p -t =S-RONZA-X:` | Read the screen |
| `tmux capture-pane -e -p -t =S-RONZA-X: \| cat -v` | Read the screen with its hidden codes |
| `tail -n 20 logs/lane.log` | Read the lane |

## Stop only what you started

```term title="By number, never by name"
$ node serve.js > server.log 2>&1 &
$ SERVER=$!
$ kill "$SERVER"
$ tmux display-message -p -t =S-RONZA-X: '#{pane_pid}'
$ kill -HUP <that number>
```

Keep the number when you start something, and check that it is the process you think it is. No `pkill`, no `killall`, no `tmux kill-session` on a machine you share.

## Five sentences

- "Sent" is not "received".
- A green tick is a claim.
- Green is not reviewed.
- No picture, no verdict.
- Never trust the exit code: ask the running copy what it is.
