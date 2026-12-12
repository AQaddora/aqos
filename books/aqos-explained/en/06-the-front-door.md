%% track: all
%% kicker: From a chat message to trusted text
# The front door: Telegram, voice, and who is allowed to speak

Everything Ahmed tells the fleet from his phone enters through one door: a private Telegram chat with a bot. The service behind that bot is the most security-sensitive part of AQOS, because it turns chat messages into instructions that machines act on. This chapter explains how it decides whom to trust, how it handles voice, and what other doors exist.

## One service, one listener

On box-1 there is a system service whose description reads: "Backoffice maestro, Telegram control plane (Digital Ahmed) for the runner fleet". Internally it is called **hermes**. It is one Python program that keeps a long connection open to Telegram and receives every update sent to the bot.

A rule is attached to it: **only one process may listen to the bot**. Other scripts are allowed to send messages through the same bot, but never to listen. Two listeners would each receive some of the messages and neither would see all of them. The code calls this the single-consumer rule.

## The security spine: three kinds of message

The first thing the service does with any incoming message is classify it. This step is plain, deterministic code with no AI involved. There are exactly three outcomes.

```cards cols=3 caption="How every incoming message is classified"
[owner_dm] The owner, in private | The chat is private AND the sender is the owner. This is the only route that can dispatch work.
[group] A registered project group | Team questions and answers, read-only. The code that handles groups contains no call to the dispatch code at all.
[ignore] Everything else | Dropped.
```

The middle card is the clever one. It would have been possible to write "if the message is from a group, do not dispatch". Instead, the group handler was written so that it **cannot** dispatch: the function it would need is never called from there. A rule you must remember to check can be forgotten. A door that was never built cannot be left open.

The service's own notes state the principle:

> A Telegram chat is not proof of identity for anyone but the DM sender. That single line is why group messages can never trigger a dispatch.

## What happens to a voice note

When the owner sends a voice message in the private chat, five things happen in order.

```flow dir=v caption="A voice note inside the front door"
Acknowledge | The bot replies "transcribing your voice note..." so he knows it arrived.
Transcribe | The audio file is downloaded and sent to a hosted speech model with one instruction: transcribe verbatim, it may be Arabic or English, return only the transcript.
Echo | The bot replies "heard:" followed by the first 300 characters of what it understood.
Keep the audio | The file is saved into a fleet inbox, with one line in an append-only list recording who sent it, when, and where it is stored.
Hand over | The lead session receives one line saying Ahmed sent a voice note, where the audio is saved, and the transcript.
```

Three details are worth a closer look.

**The fallback.** If no key for the hosted speech service is configured, the service falls back to a local open-source speech model (`faster-whisper`) running on the box's own processor. It is loaded once and kept in memory. The local model is slower and less accurate, but it means voice still works if the outside service does not.

**The echo.** "heard: ..." looks like a courtesy. It is a safety feature. Speech recognition makes mistakes, especially with mixed Arabic and English and with product names. The echo lets Ahmed catch a misheard instruction in two seconds, before a session has spent an hour on the wrong thing.

**The saved audio.** The transcript is what gets acted on, but the original recording is kept and its path is given to the lead session. If a sentence in the transcript is ambiguous, the audio is still there.

Photos and documents travel the same path, with a caption in place of a transcript.

::: note A known weak spot
Long recordings are fragile. On 5 October 2026 a 15-minute voice note came back as "could not transcribe" and Ahmed had to send it again. No precise limit has been measured. The practical habit is several shorter notes.
:::

## The sender gate: why "it came from his account" is not enough

You might think the owner check is simple: is the sender's id Ahmed's id? For a while it was. Then this happened.

::: story 20 September: 721 cards
Ahmed runs a separate automation that posts music cards into a group topic. It posts them **through his own user account**. To the control service, each card looked like a message from the owner. Seven hundred and twenty-one of them were typed into the box's control session as if they were commands. Real dispatches were buried under them.
:::

The lesson was written into three different services the same day. A message counts as Ahmed's instruction only if **all** of these are true:

1. It is from his user id.
2. It is in his **private** chat with the bot.
3. It is not forwarded from somewhere else.
4. It was not sent via another bot.
5. It was not sent "as a chat" or channel.

Anything that fails one test is dropped and logged. It is never typed into a session, and it is never answered.

::: analogy
A bank does not move your money because a message "came from your phone number". Numbers can be copied and messages can be forwarded. For anything that matters, the bank wants you, at the counter, in person, saying it yourself. The sender gate is that counter.
:::

## Other doors

The private chat with Digital Ahmed is the main entrance. There are a few side entrances, each built for a specific situation.

### A direct line to each box

Each main machine has its own small Telegram bot, whose design note says: "one Telegram bot = direct control of ONE box." Four exist: one each for box-1, box-2, qa-box and the control Mac. Anything the owner types to a box's bot is typed into that box's `CONTROL` session, and the last 30 lines of that session's screen are sent back.

These bots also understand a handful of commands:

| Command | What it does |
|---|---|
| `/status` | Health of the box |
| `/tail [n]` | The last lines of the control session's screen |
| `/new [account]` | Start a control session |
| `/revive [session]` | Bring back a blocked session (chapter 18) |
| `/blocked` | List sessions that are currently blocked |
| `/sh <cmd>` | Run one shell command on the box |
| `/whoami` | Confirm which box is answering |

Their purpose is resilience. If the main Telegram service is down, or the lead session itself is locked, each runner is still reachable on its own line. On 4 October that is exactly what saved the day.

### Typed commands and "the brain"

The main bot also understands typed commands such as `status`, `fleet`, `dispatches`, `review <project>`, `dispatch <project> <what>`, `approve`, `reject` and `routines`. Behind them sits an earlier design: free text went to a model with no tools (called "the brain") which could only do one of four things: answer, propose a dispatch, stay silent, or defer. A proposed dispatch waited for an explicit `approve`.

Every dispatch created this way passes through one function that refuses any request mentioning deploying to production, force-pushing, dropping a database, secrets, or `rm -rf`. That guard sits on the **action**, not on the conversation. An earlier version filtered the conversation instead, and on 16 July the bot refused Ahmed's own innocent questions about deploys. The guard was moved the same day.

::: note
Since owner messages began routing to `M-CONTROL`, most of Ahmed's free text goes there instead of to this older "brain". It still exists in the code. Which typed commands are still answered directly was not traced for this book, so think of it as an earlier front-end that remains available.
:::

### The overnight queue

There is also a door with no chat at all. A folder named `queue/` accepts spec files. Every four minutes a scheduled worker looks at it and launches the next spec as a sprint, as long as fewer than four are running and the night's launch budget is not spent. Finished specs move to `done/`. Its header describes it as a queue worker that does not depend on the Mac: you can load the folder in the evening and close the laptop.

### Requests from teammates

Finally, teammates can reach the fleet without touching any of this. Scheduled watchers follow mentions on GitHub and one Telegram topic, so a teammate's request reaches the maestro that owns the subject. Whenever the fleet replies to someone on GitHub, Ahmed receives one line saying who was answered, where, and with what.

::: note
An HTTP interface for dispatching by repository also exists as a running service, as documented in the runner handbook from July. Its current use was not confirmed, so it is not described further.
:::

::: key
One private chat is the main door. The service behind it classifies every message with plain code, lets only the owner in private dispatch anything, echoes what it heard, and keeps the original audio. A message is trusted only when it is from him, in private, not forwarded, not via a bot.
:::

::: ahmed
The day my own music bot buried my fleet under 721 fake commands, I learned that "it is me" has to mean more than my account number. Now the system wants me at the counter, in person.
:::
