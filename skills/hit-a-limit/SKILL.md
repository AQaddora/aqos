---
name: hit-a-limit
description: Use when you, a sprint you dispatched, or a lane you supervise stops on a Claude usage-limit message ("You've reached your <Model> limit", "You've hit your 5-hour limit", "usage limit reached", a 429), or when you must decide whether an account is usable right now. Tells you which limit you hit, how long to wait, and how to continue instead of stopping.
---

# You hit a limit. Which one?

Three different things print a "limit" message, and each needs a different wait. Read the message
before you do anything. It tells you which one it is.

| Message | What is spent | What to do |
|---|---|---|
| `You've reached/hit your <Model> limit` (Opus, Sonnet, Haiku...) | One model's weekly window | Switch model and continue now. The account is fine. |
| `You've hit your 5-hour limit · resets <time>` | This account's 5-hour window | Wait until that reset (hours, not days), then continue. |
| `You've hit your weekly limit` / `Claude AI usage limit reached` | This account's 7-day window | Move to another account this machine may use. |

## The trap

A per-model limit prints that model's own weekly reset, and that date can be days away.

We learned this the expensive way. A sprint died on a per-model limit whose reset was six days out.
Someone read that date as the account's cooldown, so a healthy account sat idle for five days. It
was two-thirds through its week, and its 5-hour window freed up the same night. Meanwhile the
autopilot reported "pool exhausted" every minute.

One model being capped does not mean the account is out. Never turn a model's reset into an
account-wide wait.

## Measure before you trust a remembered date

A cooldown you wrote down is a memory. A probe is evidence. Make one tiny request (`max_tokens: 1`)
with the credentials this machine would actually launch with, and read the response headers. They
carry both windows:

```
anthropic-ratelimit-unified-5h-utilization   anthropic-ratelimit-unified-5h-reset
anthropic-ratelimit-unified-7d-utilization   anthropic-ratelimit-unified-7d-reset
anthropic-ratelimit-unified-status           # "rejected" means really limited
```

- A 429 without a full window is a transient or concurrency refusal. Retry it.
- A 401 or 403 is a login problem. Waiting will not fix it; re-authenticate.
- A probe cannot see a per-model cap. It answers fine on a small model while a bigger one is spent.

Never print the token you probe with, and never log the request headers.

## Headroom you may not spend is not capacity

Before you say the pool is exhausted, check what this machine is allowed to use.

1. One account, one machine. A copied OAuth login serves one machine. When a second machine refreshes
   the same login, the first machine's copy is rejected and wiped. Running one account on many
   machines at once can also get it flagged for too many devices. Keep a map of which machine owns
   which account, and treat an account missing from the map as owned by nobody.
2. Accounts reserved for another organisation. Some accounts belong to a different organisation's
   work. However empty they look, they never do yours, and yours never spends theirs.
3. Personal reserves. If someone keeps an account back for their own use, leave it out of automatic
   picks.

If the only account with room is one of these, say exactly that. Don't report "pool exhausted": it
is false, no reset date will change it, and a human will act on it.

## Wait the right amount, then continue

- Wait for the binding window: the earliest reset among the windows that are actually full.
- If the message gives no reset time, back off 1 hour, then 4, then a day on repeats for the same
  account. Don't guess a date.
- Write in your lane what you are waiting for, what lifts it, and when. A silent wait looks the same
  as a dead lane, and a hold with no written reason outlives the reason.
- Then come back and finish the work. A limit is weather. It says nothing about the task.

## Never

- Never turn a per-model limit into an account-wide or fleet-wide pause.
- Never report a pool as exhausted without naming which accounts this machine may use and why each
  one is out.
- Never spend another organisation's reserved accounts on your work, or yours on theirs.
- Never type a reset timestamp from memory. Read it from the message or the headers.
