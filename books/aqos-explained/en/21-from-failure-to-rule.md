%% part: Lessons | Every failure and the rule it left behind, a day inside the system, what is still rough, and a small version you can build yourself.
%% partkicker: PART FIVE
%% track: all
%% kicker: The honest chapter
# From failure to rule: the timeline

If you open almost any script in `/opt/aqos` you will find the same three things at the top, before any code: a date, a sentence Ahmed said, and a description of something that went wrong. Only then does the rule appear, and after it, the code that enforces the rule.

This chapter collects those headers into one timeline. It is the most honest way to understand the system, because it shows that nothing in it was designed in advance. Every mechanism in this book is a scar.

All dates are 2026.

## July and August: learning what cannot be trusted

| When | What broke | The rule or tool that came out of it |
|---|---|---|
| 15 Jul | Team automation over a temporary phone number on another messaging app was unreliable | Team automation is Telegram-only. A project with no group is logged and skipped. |
| 16 Jul | The bot refused Ahmed's own questions about deploys, because a safety filter ran on the conversation | Guardrails moved to the action, not the conversation. A too-strict pattern also let rephrasings through; fixed the same day, with a test. |
| 22 Jul | 172 copies of repositories, 145 GB, disk 94% full | The sprint reaper, and later the janitor with its "provably safe" rule. |
| 31 Jul | Account flags said "active" for dead accounts. Five sprints launched and died at once | The pool prober. "A flag is not evidence. A real call is." |
| 2 Aug | The account picker crashed when nothing was usable; queued sprints were silently lost | The keeper. |
| 3 Aug | Agents woken hourly with nothing to decide drained allowance | The hourly sweep became a shell snapshot. Agents are woken only for judgement. |
| Early Aug | A usage-limit incident, followed by three quiet days | A deliberate stop. Fences built from real reset times. |
| 11 to 12 Aug | One oversized digest wedged the bus for 1,827 ticks | Digests are split into chunks under the message size limit. |

The theme of those first weeks is **signals that lie**. A flag said active. A filter said dangerous. A send said rejected and nobody listened. Each fix replaces a cheap signal with an honest one.

## September: learning how instructions get lost

| When | What broke | The rule or tool that came out of it |
|---|---|---|
| 11 Sep | Auto-merge on repositories without branch protection merged work nobody had read | "Review and report, never merge autonomously." Relaxed on 4 Oct for one family of repositories, under three conditions. |
| 15 Sep | A burst of team deploys drove an app host's load into the thousands. Production went dark | Background jobs are health-gated: probe the site first, and refuse to run unless it answers correctly in under 3 seconds. |
| 19 Sep | One account hit its weekly limit and killed ten sprints at once. A hard-coded fallback burned another to 100%. A copied login was wiped | Auto-switch, the account picker, and the ownership map. |
| 20 Sep | 721 automated cards were typed into a control session as commands | The sender gate: private chat, not forwarded, not via a bot. Written into three services. |
| 20 Sep | Every sprint landed on box-1 while box-2 sat idle | The placement script. |
| 24 Sep | Six sessions stalled on text that was pasted but never submitted, one of them for 95 hours | `aqos-steer`, verified dispatch, and the pane watchdogs. |
| 24 Sep | Ten tabs each knew something true; nothing knew all of it | One lane. `M-CONTROL`, the four triggers, `aq-report-up`. |

September's theme is **the gap between sending and receiving**. Messages arrived that should not have. Messages that should have arrived sat one keypress short. And knowledge that existed was scattered where nobody could see it together.

One detail in the 15 September row repays attention. The obvious protection for an overloaded server is "do not run if the load is above some number". The note on the fix says explicitly: "Do not replace this with a raw load threshold." Load is another cheap signal. What matters is whether the site is actually answering customers. So the gate asks the site.

## October: learning to survive losing the centre

| When | What broke | The rule or tool that came out of it |
|---|---|---|
| 29 Sep to 4 Oct | 38 of Ahmed's messages were typed into a session that could only print an error | The pickup rewrite: spool, exact session match, read-back, hold and requeue. |
| 4 Oct | The lead session was locked by safeguards. "Even 'hi' was refused" | `/revive`, automatic revive for the control session, and the blocked-session scan. |
| 4 Oct | The hosted CI was locked over billing. Nothing could go green | `fleet-ci`, then its watcher, then deploy pollers gated on it. |
| 4 Oct | A stale warning was re-sent to Ahmed every six hours after it stopped being true | Notes go to the lead session. Re-check before messaging him. |
| 5 Oct | A session was automatically moved onto a login whose organisation had the tool disabled | A login that failed is excluded for 24 hours. |

Look at how much of that table is a single day. On 4 October the lead session locked, the CI provider locked, and a week of lost messages was discovered, all at once. The centre of the system failed in three ways in one day. By the next evening there was a repaired pickup, a revive command on a separate line, a home-made CI with a watcher, and a new rule about who gets told what.

That is not a story about a system that does not break. It is a story about how fast a break becomes a rule.

## What is still on the list

One row has no date, because it is not finished.

| When | What breaks | Where it stands |
|---|---|---|
| Ongoing | Sessions left idle for hundreds of hours; a disk that once reached 100% | `aq box` colours long idle times red, and the janitor has thresholds. It is still a problem of discipline. |

No tool can decide for you that a session is no longer needed. Chapter 23 returns to this.

## The pattern

Read the three tables again as one sentence each.

```cards cols=3
[Jul to Aug] Do not trust the flag | Replace a cheap signal with a real check.
[Sep] Do not trust "sent" | Verify that the message arrived, at the right place, from the right person.
[Oct] Do not trust the centre | Every critical path needs a second door.
```

Ahmed's earlier book has a line that could be the caption for this whole chapter:

> The process is not the part that does not break. It is the part that converts a break into a rule before it can happen twice.

## Three habits visible in the folder

You can see the same attitude without reading a single line of code, just by listing the directory.

**The directory is a changelog.** Every time a script is changed, the old version is saved beside it with a suffix naming the date and the reason: `.bak-20261004-revive`, and so on. The list of backups tells the history of what went wrong and when.

**Tools refuse, they do not guess.** The messages a tool prints when it will not act are some of the most reassuring text in the system: "refusing to dispatch an empty message"; "refusing to publish" an empty board; "do not launch" when no account is under the ceiling. A tool that guesses will be right most of the time and catastrophically wrong once.

**Some rules are about what you print.** The lead session's mission contains this: never run `git remote -v` on fleet copies of repositories, because access tokens are embedded in the addresses that command displays. Nothing is damaged by running it. The danger is that the output lands in a transcript, and transcripts get copied, summarised and sent. A security rule can be about the screen.

::: analogy
Aviation is safe for one unglamorous reason: every accident is investigated and turned into a rule, a checklist line or a design change, and the rule is published with the story of the accident attached. Pilots do not memorise rules. They remember the crashes behind them. A script header with a date and a quote is a very small accident report.
:::

::: key
Nothing in AQOS was designed ahead of need. July and August taught it not to trust flags. September taught it not to trust "sent". October taught it not to trust its own centre. Each failure was written down with its date and its reason at the top of the tool that now prevents it.
:::

::: ahmed
I am not proud that these things broke. I am proud that each of them broke once. Write the date and the reason at the top of the fix. In six months you will not remember why the rule exists, and you will be tempted to remove it.
:::
