---
name: image-gateway
description: Use when an agent needs to generate an image (blog or social visuals, thumbnails, book illustrations, UI mockups, icons, placeholder art) through a self-hosted OpenAI-compatible image gateway, with a fallback provider when the gateway is down. Covers the call, saving the file, prompt writing and key hygiene.
---

# Generate images through an image gateway

The pattern: one private, OpenAI-compatible endpoint (`POST /v1/images/generations`) that every agent
on the fleet calls with one shared key. The gateway decides which provider actually draws the
picture, applies rate limits and keeps a log. Agents never hold a provider key themselves.

Treat the gateway as convenient, not critical. Providers change, accounts hit limits, sessions
expire. Nothing important should depend on it without the fallback below.

## Configuration

| Variable | Meaning |
|---|---|
| `IMAGE_GATEWAY_URL` | Base URL ending in `/v1`, for example `https://images.example.com/v1` or `http://127.0.0.1:8080/v1` |
| `IMAGE_GATEWAY_KEY_FILE` | Path to a file holding the gateway key, mode 0600 |

Read the key from the file at call time. Never put it in a prompt, a log line, a commit, a chat
message or a command line that ends up in shell history. Never echo it to check it is there; test
the file with `[ -s "$IMAGE_GATEWAY_KEY_FILE" ]`.

## The call

```bash
KEY=$(cat "$IMAGE_GATEWAY_KEY_FILE")
curl -sS "$IMAGE_GATEWAY_URL/images/generations" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"prompt":"Flat vector illustration, warm palette: a small lighthouse on a cliff at dawn, no text","n":1,"size":"1024x1024","response_format":"b64_json"}' \
  | python3 -c 'import sys,json,base64; d=json.load(sys.stdin); open("out.png","wb").write(base64.b64decode(d["data"][0]["b64_json"])); print("out.png")'
```

The OpenAI SDKs work too: set `OPENAI_BASE_URL=$IMAGE_GATEWAY_URL` and `OPENAI_API_KEY` from the key
file, then `client.images.generate(prompt=..., n=1)`.

Node, no SDK:

```js
const fs = require("fs");
const key = fs.readFileSync(process.env.IMAGE_GATEWAY_KEY_FILE, "utf8").trim();
const r = await fetch(`${process.env.IMAGE_GATEWAY_URL}/images/generations`, {
  method: "POST",
  headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
  body: JSON.stringify({ prompt, n: 1, response_format: "b64_json" }),
});
const j = await r.json();
if (!r.ok) throw new Error(`${j.error?.code}: ${j.error?.message}`);
fs.writeFileSync("out.png", Buffer.from(j.data[0].b64_json, "base64"));
```

Prefer `b64_json`. If you ask for `url`, the gateway may serve the file only for a short time, so
download it straight away.

## Saving the result

- Save into the repo or folder the image belongs to, with a descriptive name (`ch03-harbour.png`,
  `og-pricing.png`), never a temp path someone has to hunt for.
- Keep the prompt next to the file (`<name>.prompt.txt` or the commit message) so it can be redone.
- Note which provider made it, especially when the fallback did, so it can be regenerated later if
  the look matters.

## Writing the prompt

- Lead with medium and style ("flat vector illustration", "soft 3D render", "photorealistic product
  shot", "clean UI mockup, light theme"), then the subject, then composition, palette, and what to
  leave out ("no text", "no watermark").
- Text inside images is unreliable. Add captions and titles afterwards.
- Give brand colours as hex values.
- Ask for the aspect ratio in words ("wide 16:9 banner") as well as `size`: some providers ignore
  `size`.
- One image per request. Calls take tens of seconds; don't fire a burst in parallel at a gateway
  with a small queue. Batch them one after another.
- Never put secrets, private names or customer data in a prompt. The prompt goes to a third party.

## Errors and the fallback

| Response | Meaning | Do |
|---|---|---|
| 429 `rate_limit_error` + `Retry-After` | Per-key limit | Wait as told, then retry |
| 503 `queue_timeout` | Gateway busy | Retry later |
| 400 `content_policy_violation` | Provider refused | Rephrase |
| 502 `upstream_error` | Provider changed or is down | Retry once, then fall back |
| 503 `cookies_expired` / `upstream_auth` | The gateway's provider login needs renewing | Fall back now, don't retry |

Fallback: a second provider through its official API (for example another model vendor's image
endpoint, with its key read from its own key file). Configure it once for the fleet and say in the
prompt note that the fallback made the image.

When the gateway reports an expired provider login, the gateway owner already knows (the gateway
should raise one alert for that). Don't ask them again from every agent. Fall back and carry on.

A health endpoint helps agents decide without spending a request: `GET <gateway>/healthz` returning
which provider is active and whether its login is valid.

## Not for

- Editing an existing photo, unless your gateway supports reference images.
- Logos that must match brand files exactly.
- Anything you would not want generated under the account that backs the gateway.
