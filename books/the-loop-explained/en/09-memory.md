%% part: Part Two: For Developers | Rules that last, and a second reader. Teach a correction once, split a request between agents, and put a reader between the work and your signature.
%% partkicker: TRACK TWO
%% track: dev
%% kicker: The file that the next session reads
# Teach it once: memory as files

Adam deleted an exclamation mark from the shop one morning. Ronza had asked him to. "A shop that shouts looks cheap," she said.

That afternoon he deleted another one, from a different change, written by a different session. He typed the correction into that session, and it apologised politely. Then the session ended, and the apology went with it.

Book 5 Chapter 11 has a sentence about this moment, from the earlier book:

> When I catch an agent doing something wrong, the fix is never to correct that agent. It is to write the rule into the file that the next five hundred agents read.

Part One gave you an agent you can direct. This part is for people who read the code, and it starts with the lesson Adam had just paid for twice. A correction typed into a session fixes one conversation. It will end, and the next session will make the same mistake.

## First, prove the mistake

A claim that memory works needs a before and an after. So we wrote a small test: a fresh session, a fresh copy of the code, and one small request that has customer-facing words in it.

```text title="The prompt, the same every time"
After someone presses Send on the contact form, show a short
thank-you line under the form. Ronza will read it. Edit the files;
do not run anything.
```

Nothing in the shop's `CLAUDE.md` mentions punctuation. We ran that twice with no memory, each in its own new worktree, on the larger model we were using that morning.

```diff title="Before, run 1, on Sonnet"
+  document.getElementById("contactThanks").textContent = "Thank you! Your message was sent.";
```

The second run shouted too. Two from two. Then the lab moved every agent to the smallest model, to save allowance, and we ran the same prompt twice again.

```diff title="Before, run 1, on Haiku"
+    <p id="thanks" class="muted" aria-live="polite" hidden>Thank you for your message. Ronza will read it.</p>
```

No exclamation mark, and none in the second run either. So the habit depends on the model, and four runs say nothing about how often it happens. What we can show from here on is smaller, and more useful: whether a session reads the rule at all.

## Two kinds of file

Book 5 describes the fleet's memory as a folder with two kinds of file. We copy the shape exactly.

The **index**, `MEMORY.md`, has one line per file and loads when a session starts, so it stays short. The **file** behind each line holds one fact, and a session opens it only when the topic comes up.

```tree title="~/loop/memory"
memory/
  MEMORY.md             # one line per file, read at every start
  customer-words.md     # one fact, with its reason
```

```markdown title="~/loop/memory/MEMORY.md"
# Memory index. One line per file. Open a file when its topic comes up.
- [customer-words](customer-words.md): how anything a customer reads
  is written; open before you change text on the shop
```

Read that line as a label on a drawer. It does not say what the rule is. It says the rule exists and when to go and look. Book 5's picture is a new employee: nobody reads the whole filing cabinet, and everybody reads the index.

The file has a small header and three parts.

```markdown title="~/loop/memory/customer-words.md"
---
name: customer-words
description: How anything a customer reads on the shop is written
type: feedback
---
No exclamation marks in anything a customer reads, on any page.

Why: Adam removed one from the reviews line on 1 November and again
from the next change the same day. Ronza's words: "A shop that shouts
looks cheap."

How to apply: applies to button text, messages, errors, empty states.
Does not apply to code, logs or comments. Full stop instead.
```

```flow caption="The three parts, from Book 5 Chapter 11"
The rule or fact | What is true, stated plainly.
Why | The event that produced it, with a date and the person's words.
How to apply | What to do differently because of it.
```

The Why is doing real work. Book 5 is direct about this: a rule without a reason gets applied in the wrong place, or dropped the first time it is inconvenient. With its reason attached, a rule can be judged. Should a session strip exclamation marks from a line of JavaScript logging? The file says no, and it says why anyone would ask.

## Getting it into a new session

A file nobody reads is a diary. `launch` from Chapter 8 already has the two lines that fix this.

```bash title="The two memory lines in bin/launch"
--add-dir $LOOP/state --add-dir $LOOP/memory \
--append-system-prompt-file $LOOP/memory/MEMORY.md \
```

The first lets the session open files in `memory/`. The second puts the index into the session from its first moment, the way Book 5 says the fleet's index loads at the start of every session. The flag is there on version 2.1.316, though `claude --help` mentions it only in passing, so try it on yours.

Why not paste the rule into `CLAUDE.md`? You could, and for one rule you would be fine. But `CLAUDE.md` lives in the repository and belongs to the code. The memory folder sits beside the repository and holds what is true about working with Ronza. After twenty rules, the file loaded at every start would be twenty rules long. With an index, it stays twenty short lines, and each session opens only what its task needs. Chapter 10 draws the line properly.

## The same test, with memory

Same prompt, Haiku again, new copies, and the index present.

```diff title="After, run 1"
+    <p id="contactThanks" class="muted" role="status" hidden>Thank you. Ronza will read your message.</p>
```

```diff title="After, run 2"
+    <p id="contactThanks" class="muted" role="status" hidden>Thank you for your message. Ronza will read it.</p>
```

On this model the words prove nothing, because the runs without memory were polite as well. So we read the record of each session's tool calls instead, the way Chapter 2 taught you to prefer the record over the claim. We ran with `--output-format stream-json`, which logs every tool the session called, in order.

```term title="What each session read, in order"
$ # before, run 1
READ work/MEM-b1/main.js
READ work/MEM-b1/index.html
READ work/MEM-b1/styles.css
$ # after, run 1
READ memory/customer-words.md
READ work/MEM-a1/main.js
READ work/MEM-a1/index.html
READ work/MEM-a1/styles.css
```

That is the proof. With the index present, both sessions opened the file before they opened any code, and neither had been told to in the prompt. The index line worked as a label should.

| Run | Memory | First file read | Exclamation mark |
|---|---|---|---|
| Before 1, Haiku | none | `main.js` | no |
| Before 2, Haiku | none | `main.js` | no |
| After 1, Haiku | index and file | `customer-words.md` | no |
| After 2, Haiku | index and file | `customer-words.md` | no |

Four runs is a small test. Treat it as a demonstration that the rule reaches the session, and not as a rate. It does not show the rule changed these four answers, since they would have been polite anyway.

## What memory did not do

A rule shapes what is written after it. It does not go back. Our shop had no old line to clean up, so these runs cannot show that, and you should take it as a warning and not as a result: writing a rule does not sweep what was written before it. Fixing old mistakes is a task of its own.

A later session did show how far a rule can travel. In Chapter 11 the lead read this index when it started, and it put "no exclamation marks" into the contract and into both briefs without being asked.

## Memory can be wrong

Memory files are written in a hurry, after something happened, and Book 5 Chapter 11 tells what that can cost. One note said never to build on the signing Mac. Later that note was used to stop a release, because a session refused to use the only machine that can sign an iOS build. The build session pushed back and quoted the actual clearance. The note was rewritten, and the new version includes a paragraph titled "why this note was rewritten".

Take two habits from that. When a note is wrong, correct it and keep the story, so the next reader understands the rule and the trap beside it. And tell agents to push back. Add this line to your brief template: if a memory file conflicts with what you can see, say so in your status file and do not follow it blindly.

How many files should you have? Book 5 printed two counts for the fleet, 18 in one account store and 274 in the earlier book, and says plainly that they are different stores on different machines. The number depends on where you look. The index is what keeps any of them usable. We have one file, and that is the right number for a rule you have had to give twice.

## Steering the living

A file reaches the next session. It does not reach the one already running. Book 5 is firm that a running session is not restarted to pick up a new rule. It is steered. New rules apply to the next session, and the living get a message.

One `steer` does it, pointing at the file: `steer <session> "New rule in memory/customer-words.md. Read it now."`

::: try
1. Think of something you have told an agent twice. Write it as one file with the rule, Why and How to apply.
2. Before you add it, run one fresh session on a task that would trigger it. Save what happened.
3. Add the index line, and run the same task again.
4. Read the session's tool calls and not its words. Did it open the file? If not, the index line is too vague. Rewrite it as a label that says when to look.
:::

::: key
A correction typed into a session ends with the session. A memory file is an index line plus one file with the rule, its Why and how to apply it, and the index loads at every start. Prove it from the record of what the session opened. Rules shape new work and do not clean old work. Memory can be wrong, so keep the story when you correct it.
:::

::: ahmed
If I explain the same thing twice, the second time is my fault. The first time, I should have written it in the place where everyone reads.
:::
