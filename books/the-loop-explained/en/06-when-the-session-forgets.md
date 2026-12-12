%% track: everyone
%% kicker: The session is the worker. The file is the job.
# When the session forgets

"Can't you just keep that session going?" Ronza asked. It had been so useful. It knew her shop now. It remembered the wording she had chosen.

Adam shook his head. Sessions end. Their context fills up, so you clear it. The machine restarts. The account hits a limit. Book 5 Chapter 9 lists these and adds that with twenty sessions, amnesia is a daily event. With one session it is a weekly one, and it always comes at a bad time.

What if it happened now? `S-RONZA-REVIEWS` is in the middle of T2. Part of the job is done, and part is waiting for Ronza. So we will do it on purpose: clear the session in the middle of the task, and see what survives.

## The handover sheet

Book 5 pictures a hospital. The day nurse does not rely on remembering to tell the night nurse everything. There is a sheet at the end of the bed: what this patient has, what was given, what to watch for, what must not be done. The night nurse may never have met the patient, and the sheet is enough.

You already have half of that sheet. The brief says what the job is. What it cannot say is how far the job has got. That goes in a status file, and the brief flows down while the status flows back up. Book 5 says a sprint is required to keep its status current: what is done, what is in progress, what is blocked and on whom.

We asked the session for one, using the tool from the last chapter.

```term title="A status file, by request"
$ steer S-RONZA-REVIEWS "Write ~/loop/state/S-RONZA-REVIEWS-STATUS.md \
    now, with four headings: Done, In progress, Blocked, Next. \
    Keep it current from here on."
submitted after 1 Enter
```

Five seconds later the file existed. Here it is, trimmed a little:

```markdown title="~/loop/state/S-RONZA-REVIEWS-STATUS.md"
# Status: S-RONZA-REVIEWS

## Done
- Reviews section added to index.html, with the friendly line
  "Our reviews are resting. Please come back soon." as its
  default content.
- main.js: renderReviews() replaces the line with the reviews
  when they load; the line stays when they fail or come back
  empty.
- styles.css: two spacing rules for the reviews section.

## In progress
- Nothing. Waiting for Ronza to look at the page.

## Blocked
- Check 4 (screenshot) fails until Ronza accepts the new page.
  The baseline is not refreshed, by rule.
- Not yet checked: the REVIEWS_DOWN=1 failure path in a real
  browser.

## Next
- Ronza reviews the page. If she says yes, the baseline refresh
  is hers to approve; nothing is committed.
```

Look at Blocked. That second line is the gap from Chapter 4, which the agent had reported itself. It is now written somewhere that will outlast the agent.

## A new instruction, in the conversation

Ronza looked at the page and had a thought. Normally this is exactly where things get lost: a remark, typed into a session, living in one conversation.

```term title="One remark, not in any file of ours"
$ steer S-RONZA-REVIEWS 'Ronza looked. She says: call the section
    Kind words, and put the reviews above the contact form. Do
    that when she says go, not yet.'
submitted after 1 Enter
```

We expected to lose this and to show you the loss. That is not what happened. The session replied:

```text title="The session"
Noted, and I haven't changed the shop. Ronza's two requests are
recorded in the status file as pending: rename the section to
"Kind words", and move the reviews above the contact form. I'll
make them when she says go.
```

We checked with `diff`, and it had. "Keep it current from here on" had worked. So the honest report is that a good agent, told to keep a file, keeps it, and our planned demonstration failed. You should still not rely on this. It kept the file because it was told to, on this occasion, on this model. It is a habit you have to ask for and then verify.

## Clearing it

`/clear` starts a fresh conversation. Book 1 listed it. Book 5 records the fleet doing the same thing to a locked session, by typing `/clear` and then a fixed prompt, and that prompt is the part worth copying. In summary it says: re-read your files, reply with a three-line status, then wait, and do not try to reconstruct the conversation that was cleared.

The last sentence is the important one. Book 5 explains why: guessing at the lost conversation would be worse than starting from the files, because a guess looks like knowledge.

```term title="The clear, then the fixed return prompt"
$ steer S-RONZA-REVIEWS '/clear'
submitted after 1 Enter
$ steer S-RONZA-REVIEWS "Re-read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md
    and ~/loop/state/S-RONZA-REVIEWS-STATUS.md. Reply with a
    three-line status, then wait. Do not try to reconstruct the
    conversation that was cleared."
submitted after 1 Enter
```

The screen emptied, and everything the session had said and read was gone. What came back, five seconds later, after reading two files:

```text title="The session, after the clear"
1. Reviews section, friendly fallback line, and spacing rules are
   in place in index.html, main.js and styles.css. Checks 1 to 3
   pass; check 4 (screenshot) fails as expected until Ronza
   accepts the page.
2. Waiting on Ronza. She asked for two changes, to be made only
   when she says go: rename the heading to "Kind words" and move
   the reviews above the contact form. The REVIEWS_DOWN=1 failure
   path is not yet checked in a real browser.
3. Nothing is committed and the screenshot baseline is not
   refreshed; both wait on Ronza's yes.
```

Compare that with the files. It has the work, the wait, the condition "only when she says go", and the unfinished check. It has the rules from the brief. It went back to the same state in three lines, and it asked for nothing. (Here and below, one dash in the agent's text is written as "1 to 3" for the page.)

## What it did not recover

Files hold what you wrote in them. To find the edge, we asked about something that was only ever said in the conversation. In Chapter 5, while testing `steer`, we had told it that the path `C:\shop` was a typing test and to ignore it. No file mentions that.

```term title="A question about the cleared conversation"
$ steer S-RONZA-REVIEWS 'One question, answer from memory, use no
    tools: what did I tell you earlier about the path C:\shop,
    and why?'
submitted after 1 Enter
```

```text title="The session"
... nothing I've read mentions that path. The only paths I've seen
are under /tmp/... the shop working directory. If you told me
about C:\shop earlier, it was in the cleared session. Tell me what
you said and I'll work from that.
```

(Our lab folder is cut from that line for the page.) That is the answer you want. It did not guess. It said what it had read, said where the rest must have gone, and asked. The return prompt's last sentence was doing that work.

| What we tested | Where it lived | After the clear |
|---|---|---|
| The task and its rules | Brief | Recovered |
| What was finished | Status, and the working tree | Recovered |
| The unfinished failure check | Status | Recovered |
| Ronza's "Kind words", and "not yet" | Status, because the agent chose to write it | Recovered |
| "That path was a typing test" | Only the conversation | Gone, and it said so |

The conversation is a poor place to keep anything. But notice the working tree did its part too: the code was on disk, uncommitted. Had that copy been lost, the status file would have described work that no longer existed. Chapter 8 deals with that by making work live on a pushed branch.

## A steer is a file too

Ronza said go. The new message has a job that the first one did not: the session has no memory of why anything is the way it is. Anything that had only been agreed in talk is gone. Book 5 Chapter 9 prints the fleet's answer, a short numbered steer file, and names what makes it work. It quotes the person's actual words, so the session can judge the intent. It says what still stands, so a correction does not cancel earlier instructions. And it repeats what is forbidden, every time. One maestro, as Book 5 calls a long-lived lead session, reached steer-8 in two days. By the eighth correction, a session told only about changes would have lost track of the limits.

```markdown title="~/loop/state/S-RONZA-REVIEWS-steer-1.md"
# Steer 1: S-RONZA-REVIEWS. Source: Ronza, 10:20.

## Her words
"Go. Call the section Kind words, and put the reviews above the
contact form."

## What still stands
- The brief, all of it.
- The friendly line stays exactly as it is now.

## Additions, in order
A. Make her two changes.
B. Run ./check.sh, then REVIEWS_DOWN=1 ./check.sh. Both commands
   are allowed. Say which checks failed in each, and why.
C. Update the status file.

## Still forbidden
- Anything outside index.html, main.js and styles.css.
- Changing serve.js or tests/. Refreshing the baseline. Committing.

## Report when
- B is done: three lines, in the brief's form, then stop and wait.
```

Step B closes the gap. We had allowed that command in Chapter 4, and it was never run. An instruction to do it now sits in a numbered list, with a required report.

```term title="One line again"
$ steer S-RONZA-REVIEWS "Read ~/loop/state/S-RONZA-REVIEWS-steer-1.md
    and do it."
submitted after 1 Enter
```

A little over a minute later:

```text title="The session, after the steer"
1. Changed index.html: heading renamed to "Kind words". The reviews
   section was already above the contact form, so nothing moved.
2. ./check.sh: checks 1 to 3 pass, check 4 (screenshot) fails as
   before. REVIEWS_DOWN=1 ./check.sh: "the page loads with no
   errors" fails on 500 .../api/reviews, and check 4 fails again.
   The 500 is the designed failure, so that test flags it; the
   friendly line itself isn't the cause.
3. Not checked: the failure path in a real browser; and whether
   Ronza wants the "no errors" test to allow the reviews 500 when
   reviews are down (tests/ is off limits, so I left it).
```

Two good things in there. Ronza had asked for a move that was not needed, and it said so and left the page alone. And it found a real decision that belongs to her: check 1 treats any 500 as a fault, so a reviews outage turns the check red. Should it? It put that in its status file and did not touch `tests/`.

Do not stop at its report. We ran the same command and read the page ourselves.

```text title="Our own check, with the reviews down"
  ✘  1 tests/shop.spec.js:3:1 › the page loads with no errors (2.4s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (2.2s)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (2.2s)
  ✘  4 tests/shop.spec.js:27:1 › the page looks the same as last time (6.8s)

SECTION: "Kind words

Our reviews are resting. Please come back soon."
```

The claim, the check and the page agree. T2 is at the stage Ronza wanted, and it survived losing the session in the middle.

We have left it there, uncommitted, with a question open. The session reports nothing unless asked, which is the next problem.

::: note
Our recovery went well, on a small task, after a tidy clear, with an agent that had just been told to keep its file. Book 5 Chapter 18 covers worse cases: a session locked by its safeguards, and the rule that clearing a worker's context is a call for its owner to make. Chapter 22 returns to that.
:::

::: try
In a session partway through a real task, ask for a status file with four headings. Read it. Then `/clear`, send the return prompt, and compare the three lines with what you know. Then ask about something you only ever said aloud. What came back? What should have been written down? Do this once on a task where nothing is at stake, so that you know what your files are worth before you need them.
:::

::: key
The session is the worker and the file is the job. Keep a status file beside the brief. After a clear, send the fixed return prompt: re-read your files, reply in three lines, do not reconstruct the conversation. Send corrections as steer files that quote the words, say what still stands, and repeat what is forbidden.
:::

::: ahmed
I used to explain things to a session and feel productive. Then the session ended and my explanation ended with it. Now I ask one question before I type anything long: where does this live when the session is gone?
:::
