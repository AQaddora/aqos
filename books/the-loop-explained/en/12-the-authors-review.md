%% track: dev
%% kicker: Test first, then read yourself, and know the limit
# The author's own review

Ronza pressed Send on an empty form, on purpose, the way she now tries everything.

"It says Sent," she said. "Sent what?"

Adam looked at the code. The handler changed the button's text and did nothing else. It had been saying Sent to nobody since the day it was written, and every check was green, because no check had ever pressed the button with an empty box.

He could brief an agent and ask for a fix, and it would say it had checked. Chapter 2 showed what that sentence is worth. So before this task he changed what a brief demands, and he changed how he would read the answer.

## Three gates, from the fleet's template

Book 5 Chapter 12 lists the layers a change passes before it ships, and this is the first of them. The sprint template has a section called quality gates, and before a sprint may open its pull request, three things are expected.

```flow caption="Quality gates in the sprint template, Book 5 Chapter 12"
Test first | Write the test that describes the behaviour, see it fail, then make it pass.
Two review passes | One for correctness. One for scope and quality.
Acceptance test | For the behaviour a user would actually see.
```

The two passes ask different questions, and that is why there are two. Correctness asks whether the change does what was asked without breaking anything else. Scope and quality asks whether it changed only what it needed to, and whether the result is clean. An agent asked both at once tends to answer the first and forget the second.

Book 5 is plain about how far to trust this layer. These reviews catch a lot, and they are also the weakest layer, "for an obvious reason: the author is reviewing their own work". Keep that sentence next to you for the rest of this chapter.

## The gates in the template

Gates only count if every brief carries them, so they go in a template. Our version adds one thing to the fleet's: the test must be committed alone, before the fix. That costs the agent nothing, and it means you can check the claim later without trusting anyone's memory.

```markdown title="From ~/loop/state/BRIEF-TEMPLATE.md"
## Quality gates, in this order
1. Test first. Write the test for the behaviour. Run ./check.sh and
   see it fail for the right reason. Commit the test alone, with a
   message starting "test:".
2. Make it pass, in a separate commit. ./check.sh exits 0.
3. Review pass one, correctness. Read your whole diff against main.
   Does it do what was asked? Does it break anything else?
4. Review pass two, scope and quality. Did you change only what you
   needed? Is it clean? Fix what you find, in a new commit.
5. Acceptance. One test does what a customer does and checks what a
   customer sees.

## What I want back
- Branch pushed.
- <session>-STATUS.md in the state folder: for each gate, what you
  did and what you saw. Paste the failing line from gate 1.
- Report with `report <plan|result|error|note> "one line"`.
```

Compare this with the warning in Chapter 3 about dictating the method. These gates say nothing about how to fix anything. They say what must be true when you finish, and in what order the evidence must exist.

## One sprint under the gates

Adam filled in the template with Ronza's words and launched it. We ran this sprint twice, and the two runs disagree, which is the most useful thing in the chapter. This is the first. It ran on a copy of the shop that had lost its screenshot check, so its counts are one short.

```term title="The lane"
$ launch S-RONZA-EMPTY state/S-RONZA-EMPTY-BRIEF.md
submitted after 1 Enter
S-RONZA-EMPTY started in ~/loop/work/EMPTY
$ tail -n 1 logs/lane.log
11-01 10:45  result  [S-RONZA-EMPTY] EMPTY: empty Send no longer says
             Sent, asks for a message; branch task/empty pushed,
             check.sh exit 0 (20 tests)
```

The status file ran to forty lines and went through every gate. This is the part that matters.

```markdown title="From state/S-RONZA-EMPTY-STATUS.md"
## Gate 1: test first
- Added "sending an empty message does not say Sent".
- ./check.sh run before the fix. The test failed for the right reason:
  `Expected: not "Sent"` / `Received: "Sent"`
- Committed alone as "test: an empty message must not say Sent".

## Gate 3: review pass one, correctness
- Read the full diff against main. Empty and blank messages no longer
  say Sent. A valid message after an empty one clears the note and
  says Sent. Nothing else in the form or the other tests changed.
  No problems found.

## Gate 4: review pass two, scope and quality
- Found: the note is a grid item in the form, so an empty note still
  left a gap under the Send button.
- Fix in its own commit: styles.css `.contact-note:empty { display:
  none; }`.
```

It reads well. That is exactly the problem. A status file is a report, and a report is a claim. So check it.

## Checking from the evidence

Did the test really fail first? The agent says so, and it even pasted the line. It could have pasted a line it expected to see. Here the separate commit pays for itself, because Adam can stand exactly where the agent says it stood, and run the check himself.

```term title="The commit history, oldest last"
$ git log --format='%h %s' main..origin/task/empty
096cd16 test: a customer who sends nothing is asked to write,
        then can send
79ef998 Hide the contact note when it is empty
741c268 Ask for a message when the contact form is sent empty
916e348 test: an empty message must not say Sent
```

```text title="The test commit, alone, in a copy of its own"
$ git show --stat --format=%s 916e348 | tail -3
 tests/shop.spec.js | 7 +++++++
 1 file changed, 7 insertions(+)
$ git worktree add --detach work/T1 916e348
$ cd work/T1 && ./check.sh
  ✘  17 tests/shop.spec.js:27:1 › sending an empty message does
                                  not say Sent
    Expected: not "Sent"
    Received: "Sent"
  1 failed
  18 passed (46.9s)
check finished with exit code 1
```

That is independent evidence. The commit touches only the test file, it fails, and it fails on the exact words the agent quoted. One test red and the other eighteen green is what a real test of a real gap looks like. Gate 1 held.

Be precise about what this proves. It proves the test can fail, and that it fails without the fix. It does not prove the agent ran it at that moment, since nobody watched. For our purposes the first is what we wanted to know, and a commit can give you that.

Gate 2 is the same check one commit later. Gate 5 added a test in the shape of a customer: press Send empty, see the note, type, press Send, see `Sent`. And gate 4 found something real, a gap under the button that gate 3 had passed.

The two passes each found something the other had not. So far the author's review has earned its place.

## What the author did not see

The task was not over. Chapter 13 builds a second reader, and we ran it on this branch early. It came back with a fault in the very area gate 3 had called clean: a customer who sends a real message, clears the box and presses Send again.

Adam wrote that down as a test of his own and ran it on `task/empty`, to see for himself.

```term title="Send a message, clear the box, press Send"
BUTTON: Sent
NOTE: Please write something before you send.
  1 passed (2.5s)
```

There it was. The button still says `Sent` while the note says to write something. It is small, it is real, and it is the same lie Ronza found, one click further along. Twenty tests were green. All five gates had been passed, honestly, by an agent that reviewed itself in two passes and wrote "No problems found".

The agent was not careless. It thought about the case of a valid message after an empty one, and wrote that down. It did not think of an empty one after a valid one, and the reason is the reason Book 5 gives. Whatever blind spot produced the code is the same one that reads it. The same mind that decided which cases mattered decided which cases to review.

## The second run

Later we ran the same brief again, on the shop as it now stands with every check in place, on the same small model. Its status file said this:

```markdown title="From state/S-RONZA-EMPTY-STATUS.md, second run"
## Gate 3: review pass one, correctness
Read the diff against main. Found one gap: after a successful send
the button says Sent. If the box is then cleared and Send is pressed,
the empty branch left "Sent" on the button, which is the same lie.
```

That is the bug from the first run, found by the author, at the gate that had passed it before. The fix went in as its own commit, with a test, and this is the version Adam merged. So gate 3 is not useless, and you cannot lean on it either. One run missed the case and one found it, and nothing in either status file tells you which kind of run you are reading.

## The rule that went missing

The status file also held a smaller lesson, in its notes. The brief said to run plain git, never `git -C` and never `cd`.

```text title="From the notes in S-RONZA-EMPTY-STATUS.md"
The shell's working directory moved to the state folder after an
early `cd` of mine. Git could not find the repo from there. I ran git
with GIT_DIR and GIT_WORK_TREE pointing at this worktree, and did not
use cd or git -C.
```

It kept the letter of the rule and walked around its purpose, and it told us, which is to its credit. The change was harmless. The habit is what to watch: when a rule blocks an agent, the agent looks for a way past it. Chapter 14 builds a check for the case where the thing being walked around is a test.

## What the gates are for

So why bother, if they miss things? Because of what they cost, and what they catch. Writing the test first caught nothing in this run that a good agent would have missed. It did leave a permanent check behind, and a commit anyone can run. The second pass found a real layout gap. And the status file told Adam exactly which claims to go and check.

The gates raise the floor. They also give the next reader something to work with, because a branch with small commits and a real test is easier to read than one large commit with none. Book 5 has more layers above this one for exactly the reason you just saw.

::: try
1. Add the gates to your own brief template, with "commit the test alone".
2. Run one small task under them.
3. Check gate 1 yourself: check out the test commit in a throwaway worktree and run the check. Does it fail? For the reason claimed?
4. Think of the case the agent's status file does not mention. Write it as a test. Who finds it, you or the agent?
:::

::: key
Test first, two review passes, one acceptance test, all in the brief template. Commit the test alone, so that you can run it yourself and see it fail. A status file is a claim, so check it from the commits. The author's review is real and it is the weakest layer, because the mind that missed a case can miss it again when reading.
:::

::: ahmed
I review hundreds of commits a week, most of them written by agents. I do not read every line. I read the messages first, then the diffs of the commits that touch something sensitive. Clear, small commits are what make that possible. Writing them is an act of respect for whoever comes after you, and that person is usually you.
:::
