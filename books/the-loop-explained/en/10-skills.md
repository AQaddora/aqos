%% track: dev
%% kicker: This is how we do this kind of work
# Skills: the method in a file

The reviews on the shop started ending with the word `undefined`.

Ronza caught it on her phone, and she knew what to do. She opened the panels the way Book 3 taught her and wrote one sentence.

```text title="Ronza's report"
On the home page, in Chrome on a laptop, under Kind words, I
expected each review to end with the name of the person but got the
word undefined. Network says GET /api/reviews returns 200 and the
response is [{"author":"Lina","text":"The lamp is even better in
person."},...].
```

Adam read it and started typing the usual reply. Reproduce it first. Write a test that fails. Find the cause and not the symptom. Change as little as you can. Run the check. Answer in four lines.

He stopped halfway. He had typed those same six instructions last week, and the week before. Memory was the wrong home for them, because nothing here is a fact about the shop. It is a procedure.

## Three containers, three questions

Book 5 Chapter 11 draws the line in one phrase each. A memory file says "this is true here". A skill says "this is how we do this kind of work". Add `CLAUDE.md` from Book 1 Chapter 13 and you have the three places a lesson can live.

| Container | Question it answers | Loaded | Example from the shop |
|---|---|---|---|
| `CLAUDE.md` | What is this project? | Every session in the repository | `./check.sh` must exit 0 before you call anything done |
| Memory | What is true here, and why? | Index at every start, file on demand | No exclamation marks in customer text |
| Skill | How is this kind of task done? | Name always, method when the task calls for it | Fix a fault from a one-sentence report |

The last column of Book 5's description is what makes a skill cheap. A session loads a skill when the task calls for it, and its instructions then replace the session's improvised approach. A hundred skills cost a hundred short descriptions until one is needed.

On the day Book 5 was researched, 53 skills were installed for the fleet user on box-1, in families such as engineering, passing work on, writing and media. As documented in the earlier book, Ahmed's main setup had more, 64 at that time. Those are two counts on two machines, and they say nothing about how many you need. You need one.

## The file

A skill is a folder with one file in it. We checked the format against the installed CLI, version 2.1.316: a folder under `.claude/skills/`, a file called `SKILL.md`, and a header with a name and a description.

```markdown title="shop/.claude/skills/fix-from-sentence/SKILL.md"
---
name: fix-from-sentence
description: Fix a fault reported as one sentence (where, doing what, expected, got, evidence). Use when a message describes something broken on the shop, with what was expected and what happened instead.
---

# Fix from a one-sentence report

1. Copy the sentence, word for word, to the top of your notes.
   If it has no "expected" or no evidence, ask for that and stop.
2. Reproduce it before you touch anything. Write a Playwright test
   that does what the sentence does and checks what it expected.
   Run `./check.sh`. It must fail, and for the reason in the sentence.
   If it passes, say so and stop. Do not change code you cannot
   show to be wrong.
3. Find the cause. Read the evidence first: the file and line, the
   response, the rule. Fix the cause and not the symptom.
4. Make the smallest change that makes the test pass.
5. Run `./check.sh`. Every test must pass, with exit 0.
6. Reply in this shape and nothing longer:

   Sentence: <the report, word for word>
   Cause: <one line, with file and line>
   Fix: <one line>
   Test: <test name, failed before, passes now>
```

The description is the part a session always sees, so it has to say when to reach for the skill. "Debugging help" would not do. This one names the trigger: a message describing something broken, with what was expected and what happened.

Compare the steps with Book 5 Chapter 9's warning: "A brief that enumerates the method caps the agent at the author's altitude." So is a skill a mistake? No. That warning is about a single brief, where the author is guessing how a new problem should be solved. A skill holds a method that has been tested on many problems of one kind. Step 3 still leaves the diagnosis entirely to the agent. Fix the order of the work, and leave the thinking free.

The skill lives in the repository, so it travels. Every copy that `launch` cuts from `main` has it, with nothing else to set up.

## Did it load?

Do not ask the agent. We tried that first, on a small model with no tools.

```text title="Asked: which skills do you have from this project?"
I can't confirm from this session.
```

That answer is honest, and useless. The record knows better. Run a session with `--output-format stream-json --verbose`, and the first event lists everything the session can see.

```term title="The session's own list, from its init event"
$ claude -p "..." --output-format stream-json --verbose | \
    python3 -c '...print the skills with fix in the name...'
['fix-from-sentence']
```

That proves the skill is available. Whether it is used is a second question, and the tool calls answer it.

## The fault, and the run

We planted the fault for real, on a copy of its own: one commit that renamed a field in `api/reviews.json` from `name` to `author` and left `main.js` reading `r.name`. Then we gave a fresh session only Ronza's sentence. The prompt did not mention a skill, a test or a method.

```term title="Every tool the session called, in order"
TOOL Skill  fix-from-sentence
TOOL Bash   pwd && git status --short && ls -la && cat check.sh ...
TOOL Grep
TOOL Read   main.js
TOOL Read   api/reviews.json
TOOL Read   tests/shop.spec.js
TOOL Bash   git show 79f6723 --stat && git show 79f6723 | head -80
TOOL Edit   tests/shop.spec.js
TOOL Bash   ./check.sh 2>&1 | tail -60
TOOL Edit   main.js
TOOL Bash   ./check.sh 2>&1 | tail -30
```

The first call is the skill, chosen from its description alone. Now check the order, since the skill's whole point is step 2. Did the session run the failing test before it changed `main.js`? The edit to `main.js` comes after the first `check.sh`, and the first edit in the list went to the test file. So yes, and here is what that first check printed.

```text title="The first ./check.sh, before any fix"
  2 failed
    tests/shop.spec.js:27:1 › each kind word ends with the name of the person
    tests/shop.spec.js:35:1 › the page looks the same as last time
  3 passed (26.7s)
check finished with exit code 1
```

Two failed, and the second was the screenshot check doing its job: it could see the word `undefined` on the page too. After the fix, the same check passed all five and exited 0, without any change to the baseline. The fix itself is one word.

```diff title="main.js, the agent's quotation marks and dash simplified"
-    p.textContent = '"' + r.text + '" - ' + r.name;
+    p.textContent = '"' + r.text + '" - ' + r.author;
```

The reply came back in the shape the skill demands, with one short paragraph more than it asked for. Here it is, and the extra paragraph was worth having.

```text title="The session's whole answer"
Sentence: On the home page, in Chrome on a laptop, under Kind words,
each review should end with the name of the person but shows the
word undefined. GET /api/reviews returns 200 with [{"author":"Lina",
"text":"The lamp is even better in person."},...].

Cause: `main.js:40` builds each review line from `r.name`, but the
API now returns `author`. The rename commit 79f6723 changed
`api/reviews.json` and missed this file.

Fix: `main.js:40` now reads `r.author`.

Test: `each kind word ends with the name of the person` in
`tests/shop.spec.js`. It failed before with "undefined" and passes
now. `./check.sh` exits 0 with all 5 tests passing.

The screenshot test was also failing before the fix, with 563 pixels
different. It passes now, so the baseline image shows the names. I
did not change the baseline.
```

Ronza can read that. Adam can check every line of it in a minute, because each claim names a file, a line or a test. Compare it with a screen of tool calls.

Two limits. This was one run on one easy fault, so it shows that a skill can load and steer a session, and it says nothing about how often. And one point in this story is worth a question of your own: the session chose to change the page and left the data alone. Was that the right side to fix? The sentence did not say. The skill made the session fast and tidy, and that judgement still belonged to Adam, who read the diff.

::: note AQ Builder
I use this to turn a request into a spec or into tickets, with the same steps every time, by loading the skill for that kind of task.
:::

## When a skill is the wrong tool

Write a skill after you have done a job by hand a few times and the steps have stopped changing. Write it too early and you freeze a method you have not tested. If what you are holding is one fact, it is memory. If it applies to every task in the project, it is `CLAUDE.md`. If two sessions must behave the same way whatever the task, it is a standing rule, and Chapter 23 has a place for those.

::: try
1. Pick a task you have explained three times. Write the steps as a `SKILL.md`, with a description that names the trigger.
2. Put it in `.claude/skills/<name>/` in a repository, and confirm it is listed in the init event of a `stream-json` run.
3. Give a fresh session the task, without naming the skill. Read the tool calls. Was `Skill` the first one? If not, rewrite the description.
4. Check one step from the record and not from the reply.
:::

::: key
Memory says what is true here. `CLAUDE.md` says what this project is. A skill says how this kind of task is done, and loads only when the task calls for it. The description is what triggers it. Prove a skill from the session's init event and tool calls, because the agent's own word is not evidence.
:::
