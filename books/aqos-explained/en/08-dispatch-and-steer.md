%% track: all
%% kicker: One request in, several work orders out
# Dispatch and steer: how one request fans out

The transcript is now sitting in the input box of `M-CONTROL`. This is the moment the voice note from chapter 2 becomes several pieces of work. The chapter has two halves. The first is about the **judgement**: who decides which session gets what. The second is about the **delivery**: the two small tools that carry text from one session to another and prove it arrived.

## The judgement: a mission, not an algorithm

`M-CONTROL` is a Claude Code session. What makes it the lead is a file, `M-CONTROL-MISSION.md`, which it reads when it starts and re-reads when it is revived. The mission says, in summary:

- You are the single place Ahmed talks to.
- You do not do the work. You dispatch it, track it and report back.
- Answer in two or three lines, because he is usually on a phone.
- Keep a running picture in a status file.

When a message with several requests arrives, the lead session works through five steps.

```flow dir=v caption="What M-CONTROL does with a multi-part request"
Read | The transcript line. If something is unclear, the saved audio path is there too.
Decide ownership | Which existing session owns each part? If none does, spawn one.
Write it down | Put each instruction in a handoff or steer file (chapter 9).
Send | One line to each target session, pointing at its file, using `aq-dispatch` or `aqos-steer`.
Log | Report each one on the lane as kind `assign`, before the work starts.
```

The second step uses one principle: **routing by ownership**. Every part of a request belongs to whoever already owns that piece of the product. The iOS part goes to the iOS sprint. The web part goes to the web sprint. The mission states the other side of the same rule: anything outside a session's own lane goes back to the controller, instead of letting that session improvise.

This is why the 27 September note could start an iOS session and a web session at the same moment. The lead session did not need to understand Swift or Next.js. It needed to know who does.

::: analogy
A hospital triage nurse does not treat anyone. She listens to a confused, frightened description and decides: this part is for cardiology, this part is for the lab, this can wait. Her skill is knowing who owns what, and writing the referral clearly enough that the specialist does not have to ask the patient to start again.
:::

### What the logs show

The day's control log for 24 September shows the pattern on paper. Within twenty minutes, the control of one box sent instructions to three sprints working on the same app: the Swift sprint, an onboarding sprint and a redesign sprint. Each got its own text. Each appears in the log under a heading of the same form:

```text title="/opt/aqos/control/logs/2026-09-24.md (shape)"
### DISPATCH 14:02 -> S-SHOP-SWIFT [local]
<the instruction that was sent>

### DISPATCH 14:09 -> S-SHOP-ONBOARDING [local]
<the instruction that was sent>
```

And on 5 October the lane shows two halves of one feature moving in parallel: a staging maestro receives its fourth steer at 07:28, and the Swift sprint reports its half as landed and green at 08:37. Both were working against one shared contract file, so the two halves would fit when they met.

::: note A second fan-out mechanism exists
The Telegram service also contains a coded fan-out. A message written with `---` separators and `@Role` headers is parsed by fixed rules into one assignment per named persona, each written as a contract file with a done-file and a 20-minute timeout. That mechanism exists and has tests. No evidence was found that Ahmed's daily voice dispatches go through it. The daily path is what this chapter describes: the lead session's judgement, plus the two sending tools below.
:::

## The delivery: `aq-dispatch`

Typing into another session's input box sounds trivial. `tmux` has a command for it. The trouble is everything that can go wrong around that command, and `aq-dispatch` is the tool that handles it.

```term title="box-1, inside a control session"
$ aq-dispatch M-SHOP "the instruction text"
$ aq-dispatch M-SHOP --file /path/brief.txt
$ aq-dispatch --merge M-SHOP "#312 merged, rollback <sha>"
$ aq-dispatch --note "anything worth remembering"
$ aq-dispatch --host box-2 M-FOO "text"
```

The first two forms send an instruction, either as text or from a file. The next two do not send anything to a session: they record a merge or a note. The last forces a specific box.

Every one of these also appends an entry to the day's control log. The tool's header explains why that log exists:

> For a whole day of work the only record of what CONTROL told each maestro lived in a tmux scrollback and in one session's memory. Lose the session and you lose the thread, which already caused a maestro to sit blocked for hours on [a database change] nobody remembered it was waiting for.

### Four defects, four lessons

On 24 September four defects were fixed in this tool on the same day. Each is a small lesson about automation in general.

| The defect | What it caused | The fix |
|---|---|---|
| The target machine was hard-coded | A dispatch meant for a local maestro went to a same-named session on another box, while the log said "sent" | Try the local box first, then remote, and record where it actually went |
| "The command returned 0" was treated as "received" | A busy input box swallowed the text | Check that the text was really submitted. Exit code 3 means it is still stuck |
| It typed over whatever was already in the box | A human's half-written line got mixed with the dispatch | Refuse a busy input box unless `--force` is given |
| Words like "Enter" were read as key presses | Instructions were cut in the middle | Send literally |

The tool also refuses rather than guesses. An empty message gets "refusing to dispatch an empty message". A misspelt session name used to be a silent no-op. Now it prints `SEND FAILED: no tmux session 'X'` and lists the sessions that do exist.

## The delivery: `aqos-steer`

The second tool is smaller and does one thing: put a message into a session and make sure it was submitted.

```term title="box-1"
$ aqos-steer S-SHOP-WEB "read the steer file and report in 3 lines"
$ echo $?
0
```

Exit code 0 means verified submitted. Exit code 3 means it could not submit. There is nothing in between.

The reason it exists is one of the most quoted lines in the fleet:

::: story 24 September: 95 hours
Text had been pasted into six sessions and never submitted. It sat in each input box, one keypress away from being an instruction. One of those sessions waited like that for 95 hours. The script's header puts the problem exactly: "A dispatch that is pasted but not submitted looks identical to a session that is simply idle."
:::

So `aqos-steer` does not trust a single Enter. If the text is still sitting in the box, it tries again with escalating nudges: Enter, then a space followed by Enter, then a different key code for Enter, then a dot followed by Enter. After each try it looks at the screen.

### The invisible character

One detail from this tool is a perfect example of why "look at the screen" is harder than it sounds.

To know whether the input box is empty, the script looks for the prompt symbol with nothing after it. Claude Code's empty prompt is the glyph `❯` followed by a space. But it is not an ordinary space. It is a **non-breaking space**, a different character that looks identical. The usual way of matching "whitespace" in a script does not match it. In the words of the header: "that alone made every empty box read as stuck".

An empty box looked full. So the tool believed every delivery had failed. One invisible character.

## When to dispatch and when to steer

The two words mean different things in the fleet's vocabulary.

```cards cols=2
[dispatch] A new piece of work | "Here is a task." Usually points at a handoff or brief file. Logged in the day's control log under `### DISPATCH`.
[steer] A course correction | "Change direction on what you are already doing." Usually points at a numbered steer file. One maestro reached its eighth steer in two days.
```

Both end the same way: the sender does not walk away until it has seen that the message was submitted, and the lane gets one line saying what was assigned to whom.

::: key
Fan-out is a judgement made by the lead session using one principle: each part goes to the session that owns it. Delivery is done by two small tools that refuse to say "sent" until they have looked at the receiving screen and seen the message go in.
:::

::: ahmed
"Sent" is the most dangerous word in automation. A message that is pasted and not submitted looks exactly like a quiet colleague. Check that the door actually opened.
:::
