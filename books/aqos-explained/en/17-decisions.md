%% part: Staying alive | How questions reach Ahmed in a form he can answer with one tap, how stuck sessions are noticed and brought back, how accounts are shared, and the daily rhythm.
%% partkicker: PART FOUR
%% track: all
%% kicker: Bring a menu, recommend the fish
# Decisions: questions that arrive as choices

However good the automation is, some things only Ahmed can decide. Should this risky change go out tonight? Which of two designs? Is this cost acceptable? The danger is not that such questions exist. The danger is how they wait.

A session with a question tends to stop and wait. Ahmed is not looking at that session's screen. So the session waits for a person who does not know he is being waited for. AQOS has three mechanisms, built at different times and all still running, whose only job is to carry a question out of a session, put it in front of Ahmed as a choice, and carry the answer back.

## Mechanism 1: the decision bridge

The oldest problem was a specific one. When Claude Code asks a multiple-choice question, it draws a small menu over the terminal. The script that solved this explains the trap:

> An AskUserQuestion prompt is a TUI overlay. It never reaches the session transcript until it is answered, and it blocks the maestro indefinitely. Ahmed is not in the tmux pane, so sessions were silently parked for days.

The question was on a screen nobody was reading. It was not in any log. From the outside the session simply looked quiet.

The fix is a service called the **decision bridge**. Its description: "blocked maestro questions -> Telegram inline buttons -> injected answer".

```flow dir=v caption="The decision bridge, every 15 seconds"
Read every screen | Capture the visible text of every session's pane.
Find a question | A small parser recognises a multiple-choice menu on screen and extracts the question and options.
Post it | Send it to Telegram with one button per option, in three places: a decisions group, the decisions topic of the headquarters forum, and Ahmed's private chat.
Wait for a tap | One tap in any of the three places resolves all three.
Press the keys | In the session, press Down the right number of times, then Enter.
```

The last step is charmingly literal. The bridge does not use any special interface to answer the question. It presses the arrow key and Enter, in the script's words "exactly what a human does at the keyboard".

## Mechanism 2: asks from sessions

The bridge rescues questions that are already stuck on a screen. The second mechanism lets a session raise a question on purpose, without blocking itself. There are two forms.

```cards cols=2
[ask] An open question | Arrives in Telegram with one "Reply to this" button. Ahmed's next message is routed back to the session that asked.
[mcq] A multiple choice | Arrives with one button per option. The RECOMMENDED option is starred.
```

Both have a timer. If there is no answer after 180 seconds, the question is marked stale. And for a multiple choice, something important happens: the **recommended option is delivered automatically**, in the words of the code "so the asking session is never left hanging on silence".

That is a strong design decision. It means a session is expected to ask only questions where its own recommendation is safe to follow if nobody answers. For anything where that is not true, there is the third mechanism.

Answers travel back through the same pickup queue from chapter 7, so they get the same guarantees as any other message.

## Mechanism 3: the decisions table

The newest and most complete mechanism treats decisions as records in a small database with a web page on top, known internally as the Cockpit. Sessions can file a decision into it, and it is the source of truth for everything waiting on Ahmed.

The brief that created it is a good piece of thinking about what a decision **is**. A record needs seven things.

| Field | What it holds | The reason given in the brief |
|---|---|---|
| **id** | A short number a person can say aloud | "he will say 'do 07' in Telegram and the parser must resolve it" |
| **awaiting session** | Which session on which box is blocked | "without this a resolved decision has nowhere to go" |
| **question** | One line | "in his language, not ours" |
| **options** | Each with a one-line consequence, exactly one marked RECOMMENDED | "a decision with no recommendation is a question, not a decision; it makes him do the work we were supposed to do" |
| **evidence** | Links | "he must be able to check us" |
| **status** | Who resolved it, when, through which path | So nothing is decided twice |
| **cost of delay** | What breaks while it waits | "This is what orders the list; not age, not project." |

The last field is the one that changes behaviour. Most to-do lists are ordered by age or by project. This one is ordered by **what it costs to keep waiting**. A decision that is blocking a security fix sits above one that has been open longer but harms nothing.

::: analogy
A poor waiter comes to the table and asks, "What would you like to do about dinner?" A good one brings a menu, says "the fish is very good tonight", and mentions that the kitchen closes in ten minutes. The second waiter has done the thinking. You only have to choose. A decision record is the second waiter: options, a recommendation, and the cost of waiting.
:::

### What a decision looks like

Here is the shape of one decision as it is rendered for Ahmed, with generic content.

```markdown title="NEEDS-AHMED.md (shape of one entry)"
### D-042 | <project> | <one-line title>
Cost of delay: **<what is exposed or broken while this waits>**
open 9h | awaiting `M-SHOP` on box-1 | guarded: production

Ask: <one sentence>
- A: <option> (recommended): <consequence>
- B: <option>: <consequence>
- C: keep it as it is: "Nothing changes; recorded as your
  decision."
Evidence: <links>
Reply: `D-042 A`
```

Notice option C. "Keep it as it is" is a real option with a real consequence, and choosing it is recorded as a decision. Doing nothing on purpose is different from not having answered.

### Three ways to answer, one parser

Ahmed can answer in three places: on the web page, in his private chat with Digital Ahmed, or in the decisions topic of the forum. All three go through the same parser.

In the chat, an answer looks like this:

```text title="Telegram, private chat"
D-042 A
```

Inside the Telegram service, every message from the owner is first offered to the decisions intake before anything else. If it parses as an answer to an open decision, it is recorded word for word. If it is ambiguous, the bot asks "Which decision?". If it is not an answer at all, it falls through and is treated as an ordinary message. And if the decisions database cannot be reached, the message is never swallowed: it continues as a normal message.

### The other half: making the answer happen

Recording an answer is not enough. The brief insists on a sentence that should be printed on the wall of any system like this: "a resolve is an instruction to act, not a status change".

So a script named `aqos-decisions-drain` runs every two minutes and does three jobs.

```flow dir=v caption="aqos-decisions-drain, every 2 minutes"
Deliver | For each decision that is resolved but not yet sent, paste one line into the waiting session, then mark it DISPATCHED, SESSION_GONE or FAILED.
Render | Rebuild the decisions board page and the file `NEEDS-AHMED.md` from the database.
Pin | Keep ONE pinned message in the decisions topic, edited in place, listing what is open.
```

The line pasted into the waiting session looks like this:

```text title="typed into the waiting session"
DECISION D-042 resolved by ahmed via TELEGRAM_DM: option A:
<text of the option> (verbatim from the Cockpit; act on it and
report in your status file)
```

The board and the Markdown file are **views**. The database is the truth. If the file is deleted, it is rebuilt two minutes later.

### The hard requirements

The brief lists a few rules that the implementation must never break.

- **A second tap does nothing harmful.** If a decision is already resolved, a second answer gets a reply saying it was already resolved, by which path and at what time. It never causes a second dispatch.
- **Irreversible ones are confirmed.** Money, production, anything a client will see: an extra confirmation.
- **Never invent a decision.** The table holds real questions from real blocked work. A session may not fill it with speculation to look thorough.

## From the phone

Here is the whole loop as Ahmed experiences it.

::: story A decision from the phone
A maestro needs a call only he can make. It files a decision: three options, one recommended, the cost of delay, links to the evidence. The decision appears at the top of the pinned message, under "Act now". Ahmed is away from any computer. He reads four lines and types `D-042 A`. Within two minutes the waiting maestro receives the resolution, acts on it, and writes the result in its status file. The pinned message updates itself.
:::

On the day of research, decision numbers were in the seventies. That is roughly the number of times, since the table was created, that work would otherwise have sat and waited.

::: key
A question must leave the session, arrive as a choice with one recommendation and a cost of delay, and come back as an instruction. The bridge rescues questions stuck on screens. Asks carry a timer and fall back to the recommendation. The decisions table orders everything by what waiting costs, and a drain script turns every answer into action within two minutes.
:::

::: ahmed
If you bring me a question with no recommendation, you have handed me your job. Bring me three options, tell me which you would pick and what it costs me to wait. Then I can answer from anywhere.
:::
