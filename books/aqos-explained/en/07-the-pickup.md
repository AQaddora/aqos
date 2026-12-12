%% track: dev
%% kicker: The last metre is the hardest
# The pickup: from a queue to a keyboard

The Telegram service has a transcript in its hands. The lead session, `M-CONTROL`, is a program running in a `tmux` room. Somehow the text has to get from one to the other. This chapter is about that last metre, which turned out to be the place where the most messages were lost.

## Why there is a queue in the middle

The obvious design is for the Telegram service to type the text straight into the session. AQOS does not do that. The service **queues** the message and a separate small service **delivers** it.

When a message is routed, two things are written:

1. A row in a database table named `control_commands`. This is the permanent record: what was said, when, to which session.
2. One line of JSON appended to a pickup file for the target session.

```json title="one line in a pickup file (shape)"
{"kind":"command","node":"M-CONTROL","text":"...","ts":"2026-10-05T17:36:00Z"}
```

The reason for the split is practical. The Telegram service runs on one box. Sessions run on several. It cannot type into a `tmux` room on another machine. So it leaves a note in a known place, and something local to the session comes to collect it. The two halves can fail, restart and be repaired independently.

::: analogy
A hotel reception does not walk every message up to every room the moment it arrives. It writes the message down, puts it in the pigeonhole for that room, and a porter does the rounds. If the guest is asleep, the note waits. If the porter is ill, the notes are still there for the next porter.
:::

## The porter

The delivering half is a system service whose description is: "AQOS M-CONTROL Telegram pickup (drains /control/answer into the M-CONTROL tmux)". It runs one command, `aqos-control-pickup M-CONTROL`, which loops forever: every five seconds it asks for pending lines for that session and types them in.

A twin service does the same for the plain `CONTROL` session of the box.

That sounds too simple to go wrong. It went wrong for six days.

::: story 29 September to 4 October: 38 messages into the void
The lead session had become unable to do anything except print an error. The old pickup loop did not know that. It kept collecting Ahmed's messages and typing them into the broken session. Each one was marked delivered. Thirty-eight messages went in. Nothing came out. Nobody told him.
:::

On 4 October the pickup was rewritten. Each rule in the new version is the scar of something specific, and together they are a small lesson in how to deliver anything reliably.

## The five rules of the rewrite

### Rule 1: the exact session, with a real program in it

The pickup delivers nothing unless a session with **exactly** that name exists, and a program, not a bare shell prompt, owns its screen.

The word "exactly" hides a trap. When you ask `tmux` for a session by name, it matches by prefix. If `M-CONTROL` was gone, `tmux` would happily find a similarly named archived session and type into that instead. Writing the name with an equals sign in front, `=M-CONTROL`, asks for an exact match.

```term title="box-1"
$ tmux has-session -t M-CONTROL    # prefix match: may find a cousin
$ tmux has-session -t =M-CONTROL   # exact match: this one or nothing
```

### Rule 2: a spool, so nothing is lost in between

A collected line is written to a **spool** file first. It leaves the spool only after typing succeeded. If typing fails, the line is still there and is retried on the next turn.

Without the spool there is a gap: the message has been taken from the queue but not yet delivered. A crash in that gap loses it forever.

### Rule 3: text is text

Messages are typed with the "literal" option of `tmux send-keys`. Without it, `tmux` interprets certain words as key names. A message from Ahmed containing the word "Enter" would have pressed the Enter key in the middle of his sentence. With `-l`, "Enter" is five letters.

### Rule 4: a typed message is not an answered one

About thirty seconds after delivering a message, the pickup reads the session's screen back. If the screen shows a usage limit, a login error or a safety block, Ahmed receives one line saying so. To avoid nagging, this warning is sent at most once every thirty minutes.

The sentence in the script's header is worth quoting because it is the whole idea: "A typed message is not an answered one."

### Rule 5: hold, requeue, and quarantine

If the session is locked, the queue is **held**. Nothing more is typed in. Whatever was typed into the locked session goes back to the head of the spool, so that when the session is revived it receives that message once.

There is one exception, and it shows real care. Suppose a message is delivered to a freshly revived session and the session locks again immediately. Delivering it a third time would lock the session a third time. So that message is **quarantined**: set aside and reported to Ahmed, never sent again. The header's reasoning: "it is the cause, not a victim".

```flow dir=v caption="One message through the rewritten pickup"
Ask | Every 5 seconds: are there pending lines for this session?
Check the room | Does the exact session exist, with a program running in it? If not, deliver nothing.
Spool | Write the line to the spool file.
Type | Send it literally, then press Enter as a separate key.
Release | Remove it from the spool only after typing succeeded.
Read back | After about 30 seconds, look at the screen. Limit, login error or safety block? Tell Ahmed once.
Hold or quarantine | If the session is locked, hold the queue and requeue. If a message locks a revived session again, quarantine it.
```

## What "delivered" used to mean, and what it means now

The deep change in the rewrite is the definition of one word.

| | Before 4 October | After |
|---|---|---|
| "Delivered" means | The typing command returned without an error | The text was typed into the right, living session, and the session did not show an error afterwards |
| If the session is missing | Type into whatever `tmux` finds | Deliver nothing, keep the message |
| If the session is broken | Keep typing | Hold the queue, tell Ahmed |
| If typing fails halfway | Message lost | Message still in the spool |

You will meet the same shift in the next chapter, in the tools that send work from one session to another. It is the second of the three repeating ideas from chapter 3: verify, do not assume.

::: key
The front door queues; a local porter delivers. The porter delivers only to the exact, living session, keeps every message in a spool until it is truly typed, reads the screen back, and holds the queue when the session is locked. A message that breaks the session twice is set aside, not retried.
:::

::: ahmed
For six days I thought I was giving instructions. I was talking to a wall that said "delivered". The fix was not more intelligence. It was one extra look at the screen thirty seconds later.
:::
