---
name: browser-session-gateway
description: Integration guide for putting a model provider behind a private, keyed, rate-limited gateway that uses the provider's official API first and can fall back to a signed-in web session. Use when designing or operating such a gateway, when a gateway call returns cookies_expired, or when deciding whether a web-session backend is acceptable at all.
---

# Browser-session gateway (integration guide)

> Caution. Driving a provider's consumer web app from code, instead of its official API, may break
> that provider's terms of service and can get the account suspended. Prefer the official API every
> time it can do the job. If you add a web-session backend anyway, you are responsible for checking
> the terms that apply to you and for the consequences. This guide covers the gateway around such a
> backend. It deliberately contains no endpoints, request formats, cookie names or code for any
> provider's private web API, and AQOS ships none.

## Why a gateway

Agents should not each hold provider credentials, and they should not care which backend answered.
A gateway gives them one stable, OpenAI-compatible surface (`/v1/chat/completions`,
`/v1/images/generations`, and so on) and keeps credentials, limits and logs in one place.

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
  upstream slots with a bounded queue. Return 429 with `Retry-After` and 503 `queue_timeout` so
  callers can back off properly.
- Logged without secrets. Log caller, model, status, latency and size. Never log headers, keys,
  cookies or full prompts that may hold private data.
- One web session per account. A signed-in session belongs to one gateway instance on one machine.
  Copying it to several machines gets sessions invalidated and can get the account flagged. If you
  need more capacity, add accounts, each with its own single home.
- Health endpoint. `GET /healthz` reports which backends are up, whether the session is present and
  valid, and queue depth. Agents check it before a batch.

## When the session expires

Web sessions expire, sometimes within hours. Design for it.

- Detect it and return a specific error: HTTP 503 with `{"error":{"code":"cookies_expired"}}`.
- On that error, the gateway falls back to the official API backend by itself if one is configured.
- Raise one alert to the session owner: what expired, where to renew it, how to hand it back. One
  alert, not one per failed call. Callers must not re-ask the owner.
- Callers treat `cookies_expired` as "not now": fall back to their own alternative and carry on,
  without retry loops.
- The session owner exports a fresh session into the gateway's protected credential file. That file
  stays on the gateway machine with mode 0600 and never goes into git, chat or a ticket.

## Errors to expose

| Code | HTTP | Meaning |
|---|---|---|
| `rate_limit_error` | 429 | Caller's key is over its limit; honour `Retry-After` |
| `queue_timeout` | 503 | All upstream slots busy for too long |
| `cookies_expired` | 503 | Web session needs renewing; fall back |
| `upstream_error` | 502 | Backend changed or is down |
| `content_policy_violation` | 400 | Provider refused the request |

## Checklist before turning it on

- [ ] Official API backend configured and preferred.
- [ ] Bound to a private address; a port scan from outside sees nothing.
- [ ] Every route requires a key; keys are per caller and revocable.
- [ ] Rate limits, concurrency cap and queue timeout set.
- [ ] Logs checked: no keys, cookies or headers in them.
- [ ] Each web session has exactly one home machine.
- [ ] `cookies_expired` triggers fallback and one owner alert.
- [ ] The terms of service question has an owner and an answer.
