%% track: all
%% kicker: The night guard and his checklist
# Revive and the watchdogs

Sessions fail quietly. That is the hard truth under this whole book. A crashed program at least leaves an error. A session that is waiting for a keypress, or has hit a usage limit, or has been locked by a safety check, just sits there looking calm. From the outside, stuck and idle are the same picture.

So AQOS has a night guard: a collection of small scheduled scripts, each responsible for noticing one kind of quiet failure and doing one safe thing about it. This chapter is organised the way the guard thinks: **what can go wrong with a session, who notices, and what happens next.**

::: analogy
A night guard walks the building with a checklist. Is every door answering? Is anyone standing at a door holding a note nobody took? Is the storeroom full? He may relight a lamp that went out. He may not throw away anything he is not sure is rubbish. And he may never, ever demolish a room.
:::

## The checklist

| What goes wrong | Who notices | What happens |
|---|---|---|
| Text was typed into a session but never submitted | The senders at send time; a pane watchdog every 8 minutes | The same text is sent again, literally, then Enter as a separate key |
| A session is blocked by a usage limit or an expired login | `aqos-auto-switch`, every 3 minutes | The session is moved to a healthy account, keeping its conversation (chapter 19) |
| A session refuses everything, or its account lost access | The blocked-session scan in each box's control bot, every 60 seconds | Ahmed is told once. Safe cases are fixed automatically. Others wait for `/revive` |
| A question is waiting on a screen | The decision bridge, every 15 seconds | Buttons in Telegram; the tap is typed back (chapter 17) |
| A sprint reported an error, is blocked, is asking, or died | `afk_watch`, every minute | One note per event to the lead session |
| The queue stalls because accounts look dead | `aqos-keeper`, every 4 minutes | Accounts are tested with a real call; working ones are freed |
| A sprint has ended | A reconcile script, every 3 minutes | Its queue item moves to `done/` |
| The disk is filling | The janitor, every 4 hours and at 85% full | Only provably safe copies of code are deleted |
| The status page is stale | Timers every 1 to 5 minutes | The page is rebuilt and published to the same link |
| Nobody has looked for an hour | The control sweep, hourly | A cheap snapshot is appended to the day's log |

The rest of the chapter opens the most instructive rows.

## Unsubmitted text: the pane watchdog

You met this failure in chapter 8: text pasted into an input box and never submitted. The senders now verify at send time. But a watchdog also patrols, every eight minutes, in case something slips through.

It has one strict limit, stated in its header:

> It only ever re-sends text the pane already held. It never invents an instruction.

If the pending text has several lines, the watchdog leaves it for a human. A multi-line draft may be something a person was in the middle of writing.

### Two scars

The first versions of this watchdog were dangerous in a way that is worth understanding, because it shows how subtle "read the screen" can be.

::: story The suggestion that almost shipped
When its input box is empty, Claude Code shows a dim, grey **suggestion** for what you might type next. An early watchdog treated any text after the prompt symbol as "pending input" and pressed Enter on it. A suggestion can be anything, for example "merge ... then deploy prod". The watchdog would have submitted such a line, in the header's words, "as if Ahmed had typed it".
:::

The fix: only the real input box counts, and dim text is stripped before looking.

Another early version matched the echo of a message that had already been sent, concluded it was still pending, and typed `/clear` into the control session again. Every eight minutes. It was wiping the lead session's memory on a timer.

Both stories have the same moral. A watchdog has the power to press keys in a session that can merge code and deploy. It must be the most conservative program in the system.

## Blocked sessions: the 60-second scan

Each box's control bot scans every session once a minute. For each one it asks a careful question: is this session **idle at its prompt**, and is its **last message** an error of a known kind?

Both halves matter. A session that is busy printing logs may well contain the words "limit reached" somewhere on screen. Anchoring on the last message of an idle session prevents the scan from being fooled by a session that is merely talking about errors. The code comment even notes that this protects a session that happens to be reading the scanner's own source file.

The scan recognises two kinds of block and treats them differently.

```cards cols=2 caption="Two kinds of blocked session"
[account] An account problem | The login expired, the limit is reached, or the account lost access. Nothing is wrong with the conversation. Fix: move the session to a working account and resume the same conversation.
[safeguards] A safety block | The model's safeguards have flagged the accumulated conversation and now refuse everything. Fix: clear the context and restart from the session's files.
```

What happens automatically, and what waits for a person, is decided by one principle:

- An **account** problem is fixed automatically. Moving a session to another account loses nothing.
- If the **control session itself** is locked by safeguards, it is cleared automatically, "because every Telegram message lands there". A locked front desk blocks everything.
- For any **other** session locked by safeguards, the scan tells Ahmed once and waits for him to type `/revive`. The reason is a sentence about respect for work in progress: "clearing a worker's context is not a call to make for him."

At most one automatic revive happens per session per half hour.

## `/revive` in detail

`/revive` is a command typed to a box's own Telegram bot (chapter 6):

```text title="Telegram, the box's control bot"
/revive M-SHOP
```

What it does depends on the kind of block.

**For a safety block**, it does what a person at the keyboard would do: press Escape, clear the input line, type `/clear`, and then type a fixed prompt. You saw that prompt in chapter 9: re-read your memory index and your mission and state files, reply with a three-line status, then wait, and do not try to reconstruct the conversation that was cleared.

**For an account problem**, it relaunches the session on another account. This is the more intricate path.

```flow dir=v caption="/revive for an account problem"
Find the process | Locate the Claude process in the pane: its account store, its working folder and its resume id.
Pick a new home | Choose the working login that is carrying the fewest live sessions on this box.
Copy the conversation | Copy the transcript into the new account's store.
Respawn | Restart the pane with `--resume` and the same conversation id.
Tell it | Type a note into the session: you were moved, carry on.
```

The "pick a new home" step refuses four kinds of account: any account on which a session is blocked right now; any without a login that can refresh itself; the accounts reserved for one client; and any account that failed in the last 24 hours. That last exclusion was added on 5 October, the day after the tool was written, when a session was automatically moved onto a login whose organisation had the tool disabled. It arrived at its new home and still could not work.

### Why it was written

::: story 4 October: even "hi" was refused
On 4 October the lead session, `M-CONTROL`, was stopped 28 times by the model's safeguards. After that, as the notes put it, "even 'hi' was refused on every model". The one session that every Telegram message lands in could not respond to anything. Nothing typed from the phone could help, because everything typed from the phone went into that same session. `/revive` was written that day. It lives on the per-box bot, a line that does not pass through the lead session.
:::

This is why the fleet has more than one door. The tool that repairs the main entrance cannot itself depend on the main entrance.

## Sprints that went quiet: `afk_watch`

A timer runs `afk_watch` every minute. It watches dispatched sprints using four sources of truth:

1. Events on the bus of kind error, blocked or ask.
2. A heading "## Blocker" appearing in a sprint's progress file.
3. The tail of a sprint's log looking like it is waiting for input.
4. Liveness: a sprint folder exists, but there is no `tmux` session for it and no record that it was merged.

Each event produces one note, at most once every six hours. Since 4 October those notes go to the **lead session**, as one line headed "FLEET NOTES for the leader", and not to Ahmed's private chat. Chapter 20 explains why that changed.

## A disk that fills: the janitor's rule

Sprints work in their own copies of repositories, and copies accumulate. On 22 July there were 172 of them, 145 GB, and the disk was 94% full.

The janitor deletes old copies. Its difficulty is one sentence from its header:

> A sprint clone can hold the only copy of work that was never pushed.

So a copy is deleted only when it is **provably safe**. All of these must be true:

- It is not the working folder of any running process or any `tmux` pane.
- It has no uncommitted changes.
- It has nothing unpushed.
- It is old enough.
- For a sprint's copy, its pull request is merged or closed on GitHub, checked live.

A copy that fails any test is kept. It only loses its `node_modules` folder, which is large and can always be rebuilt.

## The hourly sweep: facts are free

Once an hour, at seven minutes past, a shell script takes a snapshot and appends it to the day's control log: production health, the deployed commit against the newest commit, open pull requests with their CI state, each maestro's last line, free disk.

It uses no AI. On 3 August an earlier design had agents doing this every hour, and it drained tokens for nothing. The rule that came out of it:

> Facts are free; agents are spent only when there is something to decide.

The sweep posts a message only when something is **actionable**. Otherwise it writes to the log and stays silent.

## One sharp edge for the curious

The runner handbook keeps a list of "known sharp edges". One of them is a good reminder that even the guard can hurt himself. The command `pkill -f <pattern>` kills every process whose command line matches a pattern. Run it over ssh, and your own ssh command line contains the pattern too. You kill your own connection.

## Never kill, always prefer to resume

Everything in this chapter operates under the absolute rule from chapter 5: never `tmux kill-session`. The guard revives, moves, clears with permission, and cleans what is provably rubbish. He does not demolish rooms.

The preference order is written in the doctrine: resume the same conversation if you can; switch accounts if you must; start from zero only as a last resort.

::: key
Each quiet failure has one watcher and one safe action. Account problems are fixed automatically because nothing is lost. Clearing a worker's context waits for Ahmed, except for the lead session, which must always answer. Watchdogs only re-send what was already there. The janitor deletes only what is provably safe. Nobody kills a session.
:::

::: ahmed
An early watchdog of mine could have pressed Enter on a suggestion to deploy production. Since then my rule for any automatic fixer is simple: it may repeat what I said. It may never say something new.
:::
