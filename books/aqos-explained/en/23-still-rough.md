%% track: all
%% kicker: What a brochure would leave out
# What is still rough

A book that only described what works would be an advertisement. This chapter lists what does not work well yet, what is unfinished, and what this book could not confirm. If you are thinking of building something similar, this may be the most useful chapter.

## Rough edges in daily use

### Long voice notes

Voice is the main way in, and it has a soft ceiling. A 15-minute voice note failed to transcribe on 5 October and had to be sent again. Nobody has measured the real limit. The working habit is human: record shorter notes.

Transcription also makes mistakes with mixed Arabic and English and with unusual names. The "heard:" echo catches these only if Ahmed reads it.

### Sessions nobody ended

`aq box` shows idle time in red after two hours. That makes a forgotten session visible. It does not make anyone deal with it. Sessions have sat idle for hundreds of hours. Because the rule is never to kill a session, and because a session might hold unpushed work, the safe default is to leave it. So they accumulate.

The same goes for disk space. The janitor deletes only what is provably safe, which means that anything ambiguous stays forever. The earlier book records a disk that reached 100%.

Both are discipline problems dressed as technical ones. No script can know that a line of work has been abandoned. Someone has to say so.

### One person in the middle

The system is designed around a single owner. That is its strength: one voice, one set of decisions, one sender the front door trusts. It is also its limit.

The decisions table reduces what needs Ahmed to a tap. The auto-deploy rule of 4 October removed him from a whole class of approvals. But the reserved list (destructive data changes, DNS, billing, the most sensitive production, security risk) is still one person. If he is unreachable for a day, those wait for a day.

### Capacity is rented

The fleet's real fuel is account allowance, and the supplier sets the limits. Everything in chapter 19 is about using that allowance well. None of it creates more. A week of heavy work can still end with every primary account fenced and the queue waiting for a reset.

The same is true of the two outside services that locked on 4 October. The CI lock was survivable because the workflow files and the machines were the fleet's own. Not every dependency has that property.

## Things that are built but not in use

### The production gate from Telegram

Chapter 15 described a careful two-step command for deploying to production from a chat, with a one-time code. It has 23 tests. On 4 October it was deliberately not connected to the running bot. It is a design waiting for a decision to switch it on.

### The coded fan-out

Chapter 8 mentioned a mechanism that parses a specially formatted message into assignments for named personas, with contract files and timeouts. It exists and is tested. No evidence was found that daily dispatch uses it. Daily dispatch is the lead session's judgement.

### One topic per project

A specification describes a forum with a topic for each project, where maestros log into their own topic and Ahmed can type into any topic to reach control. The specification was read. Whether it is fully live was not confirmed.

## Policies that are still moving

### Does anything merge by itself?

The honest answer, repeated from chapter 12: it depends on the repository, and it has changed twice. Before 11 September some auto-merge was allowed. On 11 September it was stopped, after unread work was merged. On 4 October it was allowed again for one family of repositories under three conditions. The sweeper script is able to merge; one repository has that turned off. What the sweeper actually does today on each repository was not confirmed.

This is not sloppiness. It is a real tension between two failures. Merge too freely, and unread code ships. Merge too carefully, and finished work waits for days on a person who would have said yes. The right setting is different for a learning platform than for a payment system, and the fleet is still finding it.

### Is the hosted CI coming back?

`fleet-ci` was written because of a billing lock. Whether the lock still holds after 5 October is unknown to this book. A memory file tells every session to check, not assume. And on the day of research only one repository was wired to the automatic watcher; the rest were gated by hand.

## What this book could not see

The research for this book was done from box-1, read-only, on one day. Some parts of the system live elsewhere.

| Could not be verified | Why | How the book treats it |
|---|---|---|
| The control Mac: the fuller `aq`, spoken reports, the daily ritual skills, the Desk page | The Mac was offline | "As documented", briefly |
| The private QA box's live behaviour | Separate private network | Design described, marked as documented |
| How many accounts are in the pool | Could not be re-counted reliably | No number printed |
| The older "brain" and `approve` flow | Not traced after routing changed | Described as an earlier front-end |
| The orchestrator's HTTP interface | Service runs; endpoints not exercised | One note only |
| The outcome of the 5 October promotion | Still in progress | Not reported |
| Counts of skills, memory files, rules | They differ by machine and date | Both figures given, with their source |

And several smaller scheduled jobs were seen in the schedule but not read: a bot that hands sign-in links to assigned developers, the watchers for teammates' requests, and a handful of minor timers. They are mentioned where relevant and not explained.

## Numbers that will be wrong by the time you read this

Every count in this book is a photograph. 16,461 rows on the bus. 17 sessions on a box. 53 skills. About 60 scheduled jobs. Decision numbers in the seventies. They were true on 5 October 2026. A system that changes six times in fifteen hours, as `fleet-ci` did, will not hold still for a book.

What should stay true longer are the shapes: files over memory, verify before you believe, never block, one job per tool, write the reason next to the rule.

::: analogy
A good doctor's notes include a section that an advertisement never would: "unknown", "not examined", "patient reports, not confirmed". That section is not weakness. It is what makes the rest of the notes trustworthy.
:::

::: key
Long voice notes are fragile. Idle sessions and full disks are discipline problems no tool solves. One person and rented capacity are real limits. Several mechanisms are built but not switched on, and merge policy is still being tuned. Parts of the system could not be seen from where this book was written, and it says so.
:::

::: ahmed
Every system has a list like this. The only question is whether it is written down. Mine is written down, and now it is in a book, so I have no excuse.
:::
