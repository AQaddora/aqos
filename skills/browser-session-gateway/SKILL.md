---
name: browser-session-gateway
description: Integration guide for putting a model provider behind a private, keyed, rate-limited gateway that uses the provider's official API first and can fall back to a signed-in web session. Use when designing or operating such a gateway, when a gateway reports an expired session, or when deciding whether a web-session backend is acceptable at all.
---

# Browser-session gateway (integration guide)

> **Terms of service first.** Use this pattern only with accounts and services you are allowed to
> automate. Driving a provider's consumer web app from code, instead of its official API, may break
> that provider's terms and can get the account suspended. Prefer the official API every time it can
> do the job. If you add a web-session backend anyway, checking the terms that apply to you, and the
> consequences, are yours. This is a guide to the gateway around such a backend. It contains no
> endpoints, no request formats, no session or cookie handling and no code for any provider's web
> app, and AQOS ships none.

## Why a gateway

Agents should not each hold provider credentials, and they should not care which backend answered.
A gateway gives them one stable, OpenAI-compatible surface and keeps credentials, limits and logs
in one place.

```
agents ──(gateway key)──▶ gateway ──▶ 1. official API backend (provider API key)
   private network only            └─▶ 2. web-session backend (optional, last resort)
```

## Backend order

1. Official API first. It is supported, stable and within the terms.
2. A web-session backend only as a fallback, only if you accepted the caution above, and only for
   work where breakage is tolerable. It can stop working any day the provider changes its site.
3. If both are out, return a clear error. Never silently route to a different provider than the
   caller asked for; let the caller choose its own fallback.

## Rules for running one

- Private network only. Bind to localhost or a private network interface (a VPN address).
  Never expose it on a public address, and never behind a public reverse proxy without auth in front.
- Keyed. Every caller sends a gateway key. Keys live in files with mode 0600, are read at call time,
  and are never printed, logged, committed or pasted into prompts. Issue one key per team or tool so
  you can revoke one without breaking the rest.
- Rate-limited. Per key: requests per minute and a daily cap, plus a small number of concurrent
  upstream slots with a bounded queue. Return 429 with `Retry-After`, and 503 when the queue
  times out, so callers can back off properly.
- Logged without secrets. Log caller, model, status, latency and size. Never log headers, keys,
  session data or full prompts that may hold private data.
- One web session per account. A signed-in session belongs to one gateway instance on one machine.
  Copying it to several machines gets sessions invalidated and can get the account flagged. If you
  need more capacity, add accounts, each with its own single home.
- A health check that reports which backends are up, whether the web session is still valid, and
  queue depth. Agents check it before a batch.

## When the session expires

Web sessions expire, sometimes within hours. Design for it.

- Detect it and return one specific error, `session_expired`, so callers can tell it from an outage.
- On that error, the gateway falls back to the official API backend by itself if one is configured.
- Raise one alert to the person who owns the account: what expired and that it needs renewing. One
  alert, not one per failed call. Callers must not re-ask the owner.
- Callers treat `session_expired` as "not now": fall back to their own alternative and carry on,
  without retry loops.
- Renewing the session is the account owner's job, done the way the provider allows. Whatever the
  gateway stores for it stays on the gateway machine, readable only by the gateway, and never goes
  into git, chat or a ticket.

## Errors to expose

| Code | HTTP | Meaning |
|---|---|---|
| `rate_limit_error` | 429 | Caller's key is over its limit; honour `Retry-After` |
| `queue_timeout` | 503 | All upstream slots busy for too long |
| `session_expired` | 503 | Web session needs renewing; fall back |
| `upstream_error` | 502 | Backend changed or is down |
| `content_policy_violation` | 400 | Provider refused the request |

## Checklist before turning it on

- [ ] Official API backend configured and preferred.
- [ ] Bound to a private address; a port scan from outside sees nothing.
- [ ] Every route requires a key; keys are per caller and revocable.
- [ ] Rate limits, concurrency cap and queue timeout set.
- [ ] Logs checked: no keys, session data or headers in them.
- [ ] Each web session has exactly one home machine.
- [ ] An expired session triggers fallback and one owner alert.
- [ ] The terms of service question has an owner and a written answer: this account and this service may be automated.
