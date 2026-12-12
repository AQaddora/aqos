%% track: dev
%% kicker: Fuel, gauges and a dispatcher
# Accounts are capacity: the pool and its limits

Every session in the fleet runs on a Claude account. Not on pay-per-use API billing, but on subscription accounts, the same kind a person uses. Each account has a weekly allowance that refills on a rolling schedule, and shorter windows inside it. When an account's allowance is used up, every session on it stops until the reset.

This makes accounts the fleet's real capacity. Machines are cheap and plentiful. Allowance is not. This chapter is about how several accounts are treated as one shared fuel supply, and about the day that taught the fleet to do it properly.

::: note
This book does not print how many accounts are in the pool. The number changes, and the earlier book's figure could not be re-checked on the day of research.
:::

::: analogy
A small taxi company has a few cars. Each has a fuel tank that refills on its own weekly schedule. A good dispatcher looks at the real gauges, not at a sticky note on the dashboard that says "full". She keeps one car in reserve. She never lends the school-run car to anyone else. And if a car runs dry in the middle of a trip, she moves the passenger and their luggage into another car and the journey continues from where it stopped.
:::

Every part of that analogy is a real tool.

## The policy

An account policy written on 18 August 2026 sets the ground rules.

- **No sharing across machines.** An account is used by the box it belongs to.
- **Remote control only on the control Mac.**
- **Keys come from a protected folder**, "never from a command line, never pasted into a transcript".
- **Blocked means blocked.** While a limit is in force, nobody works around it.

## Four kinds of account

The lead session's mission file sorts accounts into roles.

```cards cols=2 caption="Roles in the pool"
[primary] Team primaries | The everyday accounts. Work goes here first.
[reserve] The fill reserve | Left alone while any primary still has room. It is the car kept in the garage.
[scoped] Scoped to one client | May carry only that client's work. Every tool refuses them by name for anything else.
[off] Unpaid or disabled | Not usable. Listed so nobody tries.
```

## The gauges: a prober that makes real calls

For a while, the fleet trusted a `status` field stored with each account. It said "active" or "limited". On 31 July that field said "active" for accounts that were dead. Five sprints were launched on them and died instantly.

The replacement is a script called the pool prober, run every 20 minutes. Its header contains the sentence this book has already quoted twice:

> The pool's `status` field lies in both directions ... A flag is not evidence. A real call is.

The prober finds out whether an account works by actually using it: one tiny prompt. But probing costs allowance too, so it follows a strict discipline.

| Rule | Why |
|---|---|
| One tiny prompt, never a burst | Measuring must not consume what it measures |
| Never probe an account already proven usable | Running sprints prove those continuously |
| Back off: 20, 40, 80 minutes, up to 6 hours | Do not keep knocking on a dead account |
| An account that reports a real reset time is left completely alone until then | The account itself said when it will be back |
| Announce only changes | No news is not a message |

The prober writes what it learned to one file, the fleet's truth about the pool. Another small job copies that file to the other boxes every five minutes, so every box sees the same honest gauges.

## The dispatcher: picking an account

When something needs an account, it asks `aqos-pick-account`. The answer is the general-pool account with the most weekly headroom, subject to three refusals.

```flow caption="aqos-pick-account"
Never a scoped account | Those belong to one client.
Never the reserve while a primary has room | The reserve is for when it is needed.
Never anything over the ceiling | By default 85% used. Leave a margin.
Otherwise | The account with the most headroom.
```

If nothing qualifies, the picker prints nothing and exits with an error. Its header is firm about what callers must do next:

> Callers must NOT fall back to a hard-coded account; that is exactly how [an account] got burned to 100% on 2026-09-19.

A tool that returns "nothing" must be believed. The 85% ceiling exists for the same reason you do not drive until the tank is completely empty: the last stretch is where you get stranded.

## Starting a session on an account

The launcher from chapter 5, `aqos-claude-as`, starts a session pinned to one account by pointing it at that account's private store. There is a subtlety here that has caused real confusion, so the launcher's notes spell it out. There are **two** ways a session can be authenticated, and they "are NOT interchangeable".

```cards cols=2
[store] A per-account store with a refreshing login | What interactive sessions need. The login renews itself.
[token] A pool token in the environment | Enough for headless, one-shot runs.
```

The trap: a token in the environment **overrides** the store. A stale token left in the environment can break a perfectly good login. It is the kind of bug where everything looks correctly configured and nothing works.

## One login, one box

A login store cannot simply be copied to every machine.

::: story 19 September: the copy that was wiped
An account's login had been copied to two boxes. When box-2 refreshed that login, the service issued a new one and cancelled the old. The identical copy on qa-box was now invalid. It was rejected and wiped.
:::

So there is an ownership map, a small file recording which box owns which account's login. Its comment states the rule: "a copied OAuth store serves ONE BOX ONLY." Every tool that moves sessions consults the map first.

## Changing cars mid-journey

Now the centrepiece. A session is in the middle of a task and its account runs out. The work so far, hours of context, lives in that session's conversation. How do you continue on another account without starting again?

```term title="a runner"
$ aqos-switch-account S-SHOP-WEB account-b
```

The tool does three things:

1. Copies the session's transcript, and its memory folder, into the target account's store.
2. Restarts the `tmux` pane on the target account with `--resume` and the **same conversation id**.
3. The session wakes up in its own conversation, on a different account.

There is one design detail with a story behind it. To know which conversation to resume, the tool takes the id from the running process's own command line. It never searches the transcripts for the session's name. On 19 September an earlier version did search, and the result, in the header's words, was that it "resumed three copies" of the wrong session.

## Doing it automatically

`aqos-auto-switch` runs every three minutes and performs that move without being asked. It came from the worst capacity day the fleet has had.

::: story 19 September: ten sprints at once
One account hit its weekly limit. Ten sprints were running on it. All ten stopped together. In the scramble, a hard-coded fallback sent new work to another account and burned it to 100% as well. Ahmed's instruction that day: "make auto switching on all runners and control sessions."
:::

Auto-switch is deliberately cautious. It acts only on a session that is **already blocked** and not producing output. It never moves a session that is working. After moving a session it leaves that session alone for 30 minutes.

Two rules are encoded in it. The first is the ownership map: only move a session to an account this box owns. The second is the lesson of that day, written as a sentence that deserves quoting in full:

> Never concentrate the fleet on one account again. An account already carrying half the live sessions on this box is not a rescue target, it is the next outage.

In other words, when one car runs dry, do not put all its passengers into a single other car.

## Fences

When an account hits a limit, the error it returns includes the real time at which the limit resets. The fleet records that time and puts a **fence** around the account: nothing may use it until then. The rule is that fences use "REAL reset timestamps from API errors, never invented TTLs". A guessed waiting time is either too short, which wastes attempts, or too long, which wastes capacity.

A small job runs every ten minutes and lifts fences whose time has passed.

## Keeping the queue moving: the keeper

On 2 August the account picker crashed when no account was usable, and sprints waiting in the queue were silently lost. The **keeper** was written in response. Every four minutes it re-tests fenced accounts with a real call and frees the ones that work, so the queue keeps draining. Only if every working account is truly dead does it fall back to a maintenance credential that Ahmed authorised for that window. It reports only when something changes.

## A pinned gauge, and a funny bug

So that teammates can see capacity too, a job edits one pinned message in each team topic every five minutes, showing which accounts are usable.

It once had a comic side effect. Each edit of a pinned message produced an empty service message in the chat. The bot's conversational brain received each empty message, decided it was being greeted, and in the words of the notes "dutifully replied 'Yes, alive and here' every time". Every five minutes. The fix was one line: say nothing in reply to empty text.

## What it adds up to

```flow dir=v caption="Capacity, end to end"
Measure honestly | The prober makes real calls and writes the truth file.
Pick carefully | Most headroom, under the ceiling, never scoped, reserve last.
Respect ownership | A login belongs to one box.
Move, do not restart | Switch accounts with the conversation attached.
Spread the load | Never rescue everyone onto one account.
Wait for real reset times | Fence, then lift the fence when the time passes.
```

::: key
Accounts are the fleet's fuel. Their state is measured by real calls, not by flags. A picker chooses the account with the most room under an 85% ceiling and returns nothing if none qualifies. A login belongs to one box. A blocked session is moved to another account with its conversation intact, and the fleet is never concentrated on a single account.
:::

::: ahmed
One account ran out and ten sessions died in the same minute. That day I stopped thinking of accounts as logins and started thinking of them as fuel tanks. You do not run a company on one tank and a sticky note.
:::
