%% track: devops
%% kicker: The whole machine, once
# One full turn, and where Book 5 begins

Ronza sent one sentence from her phone.

"Please put our opening hours under the contact form: Sunday to Thursday, 9 to 5, closed Friday and Saturday."

Twenty-three chapters ago, that sentence would have gone into a chat window, and she would have read back the word "done". This time Adam copied it into a brief, word for word, and started the first station.

This chapter follows that sentence around the whole loop, station by station. It is task T9, and everything printed here came from a real run of the book's real scripts on a lab copy of `~/loop`.

Be clear what that run was. A person started every station by hand, one command each, in order, because no cron may run on our lab machine. On your server `qa-watch` and `deploy-poll` would tick by themselves, and we have not run them that way. The agent stopped at three permission prompts, and a small script of ours said Yes for Adam. Ronza is invented, so her yes was ours. And one station never reached GitHub. We will say which.

## Task

The brief is the same four parts as Chapter 3. The rules from Chapters 8 and 23 shaped its last lines.

```markdown title="state/S-RONZA-HOURS-BRIEF.md"
# Brief: S-RONZA-HOURS

## What Ronza wants (her words)
Please put our opening hours under the contact form: Sunday to
Thursday, 9 to 5, closed Friday and Saturday.

## What is known
- The contact form is at the end of main in index.html.
- ./check.sh runs the checks. A change to the page makes the
  screenshot check fail until a person accepts it.

## Standing rules
- Work on this branch. Never merge. Stop at a pushed branch.
- Do not start a server. Do not refresh the baseline. Never kill by
  name.

## What I want back
- A branch pushed.
- Exactly this, as a command, when you finish:
  report result "<what changed, with the commit id>"
```

```term title="The first station"
$ report plan "T9: Ronza's opening hours, one sentence, whole loop"
$ launch S-RONZA-HOURS state/S-RONZA-HOURS-BRIEF.md
submitted after 1 Enter
S-RONZA-HOURS started in ~/loop/work/HOURS
```

## Agent

About a minute later the session stopped, and this time a result line was waiting on the lane. The rule from Chapter 23 had worked. Here is the line, and it is worth reading to the end.

```term title="logs/lane.log, wrapped"
13:03 result [S-RONZA-HOURS] Opening hours added under the contact
      form on branch task/hours, commit 0723d38 (pushed). Sunday to
      Thursday, 9 to 5, closed Friday and Saturday. New test
      tests/hours.spec.js passes. check.sh exits 1: only check 4
      (screenshot) fails, as expected for a page change; baseline
      not refreshed, needs a person to accept.
```

It says the check is red, and why, and whose move it is. The diff was three files: four lines of HTML, one line of CSS, and a new test nobody asked for.

```text title="git diff origin/main...origin/task/hours, index.html"
+    <section class="hours">
+      <h2>Opening hours</h2>
+      <p>Sunday to Thursday, 9 to 5. Closed Friday and Saturday.</p>
+    </section>
```

## Review

The second agent got the diff and read the files around it.

```term title="The reader who did not write it"
$ review task/hours
$ echo $?
0
```

```text title="qa/0723d389.../review.md, shortened"
Nothing in the code is wrong. The diff touches only index.html,
styles.css and the new tests/hours.spec.js. ...
- tests/shop.spec.js:66 (the page looks the same as last time) will
  fail on this commit. ... this change cannot ship until qa-verdict
  is PASS or SKIP, which needs a person to accept the new screenshot.
- I could not run check.sh or Playwright because Bash is disabled in
  this session. The test results above are from reading the code
  only.
```

It knows what it cannot see, and it told us what would happen next.

## The pictures

A lab has no pull requests, so a branch named `pr/31` stood for one, as in Chapter 18. Then one tick of `qa-watch`, started by hand.

```term title="One tick, with the stand-ins from Chapters 18 and 19"
$ git push -q origin task/hours:pr/31
$ export GH=fake-gh QA_SOURCE=bare
$ flock -n qa/tick.lock bin/qa-watch
$ tail -n 2 logs/lane.log
13:04 note   [shell] qa-watch: PR 31 0723d389, try 1
13:05 result [shell] PR 31: FAIL, posted for 0723d389
$ cat qa/0723d389.../why
specs did not pass
```

Fifty seconds, and FAIL, on a change that was exactly right. This was the loop's first bad moment, and it is a small one with a long tail.

"It says FAIL," Ronza said. "Failed what?"

Adam had to open `specs.log` to find out: 25 passed, and the one red line was the screenshot, asking the question it asked in Chapter 2. The comment did not say so. A FAIL that needs a person and a FAIL that needs a fix looked exactly alike.

The pictures did what the words could not. The "after" page was 126 pixels taller, and at the bottom, under the form, it said what she had asked for, in her words. She said yes. Adam refreshed the baseline on the branch, which is a new commit, and a new commit is a new question.

## The review that said no

So `review` ran again, and this time it exited 1.

```text title="qa/50f467cd.../review.md, first finding, shortened"
tests/shop.spec.js-snapshots/shop-linux.png: The commit replaces the
screenshot baseline. The brief says "Do not refresh the baseline." ...
The gate that was meant to stop an unreviewed visual change is now
satisfied by this commit. ...
VERDICT: CHANGES
```

Think about that one. The rule in the brief was for the agent. The reviewer cannot tell who made a commit or why, so it saw a picture replaced against a written rule, and it said so. From where it stood, that was good work. It was also wrong, because this commit was Ronza's yes. Adam struck the finding out, and wrote that on the lane. Exit 1 stops nothing by itself: a person reads it and decides, which is what Chapter 13 said it was for.

The next tick said PASS, for the same page.

```term title="The second tick"
$ git push -q origin task/hours task/hours:pr/31
$ flock -n qa/tick.lock bin/qa-watch
$ tail -n 1 logs/lane.log
13:07 result [shell] PR 31: PASS, posted for 50f467cd
```

## A false PASS, from a stand-in

One more story from this chapter's first draft, because it was a good one and you should know how it ended. That draft used a quick stand-in for `qa-shots`. The stand-in stopped its "before" server by the wrong number, the old page kept the port, and the "after" picture and the check both ran against it. It said PASS for code that had never been on screen, and the two pictures had the same bytes.

The first thing we did with the real script was try to repeat that. We left an old copy of the shop running on the port and ran `qa-shots` on T9.

```term title="The real script, with an old server on the port"
$ qa-shots pr/31
!! port 8190 is busy
ERROR
$ echo $?
2
```

No false PASS. The busy-port test in `qa-photo` and the `exec` that keeps the true process number both came from Chapters 15 and 17. Be careful how far that goes. It is one test, and `qa-photo` still does not ask the page which commit it is, as `deploy-poll` does. That check would cost a few lines, and we have not written it.

## Posting it

This is the step the cover of this book promises, and it is the step we could not finish. Posting to a pull request needs real GitHub. **That step was not run for this draft.** There was no pull request, no comment and no commit status. Both ticks above called the real `qa-post 31`, with `fake-gh` in place of `gh`. The status calls went to a file, the pictures went to a `qa-evidence` branch on the bare repository, and the comment went to a file. Whether those pictures display on a private repository, for Ronza, on her phone, is still unknown, and this book does not promise it.

```text title="What fake-gh logged, the last call"
-f state=success -f context=qa -f description=PASS for 50f467cd
```

## A person signs

Adam did the signing.

```term title="The only step that needs a name"
$ git merge --ff-only origin/task/hours
$ SIGNED_BY=adam git push -q origin main
```

Book 5's limit stands at the end of this book too. The loop reads, tests and photographs by itself, and a person signs the merge. It is not autonomy without a person.

## Deploy

```term title="One tick of deploy-poll, started by hand"
$ deploy-poll
switched to 50f467cd, pid 4098589
$ curl -s localhost:8290/health
{"commit":"50f467cd5ab917da9d0e2b7b66147ca017d3ae68"}
$ curl -s localhost:8290/ | grep -c 'Opening hours'
1
```

Asked which commit it was serving, the running copy named Ronza's. That is the third condition from Chapter 21, validated.

## Lesson

The arrow back. The turn left a dated entry in `RULES.md`, and a change in the code, because Chapter 23's question has an answer here: a machine can say which spec failed.

```diff title="bin/qa-verdict, after the turn"
-[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || fail "specs did not pass"
+if [ "$(cat "$Q/specs" 2>/dev/null)" != 0 ]; then
+  fail "specs did not pass"
+  grep -E '^ +tests/.*:[0-9]+:[0-9]+ ' "$Q/specs.log" 2>/dev/null \
+    | sed -E 's/^ +tests.//; s/ [^a-z0-9]*$//' | head -n 3 >> "$Q/why"
+fi
```

```text title="qa/<sha>/why, the same red tree, run again"
specs did not pass
shop.spec.js:64:1 › the page looks the same as last time
```

```markdown title="RULES.md, the newest entry"
## 2026-11-01: FAIL was a question
Words: "It says FAIL. Failed what?" (Ronza)
Failure: on T9, qa-post said "specs did not pass" and nothing more.
The one red spec was the screenshot, waiting for her yes. Adam had
to open specs.log to learn that.
Rule: qa-verdict names the failing specs in why. A red screenshot
alone goes to Ronza, with the pair. Anything else goes to Adam.
Why: a FAIL that needs a person and a FAIL that needs a fix must not
read the same.
```

## The lane

Here is the whole turn as the lane recorded it, wrapped and with the date cut from each line. This is what you read over coffee.

```term title="tail logs/lane.log"
13:01 plan   [shell] T9: Ronza's opening hours, one sentence,
             whole loop
13:02 assign [shell] S-RONZA-HOURS on task/hours: S-RONZA-HOURS
13:03 result [S-RONZA-HOURS] Opening hours added ... check.sh exits
             1: only check 4 (screenshot) fails ...
13:04 result [shell] review of task/hours at 0723d389: approve
13:04 note   [shell] qa-watch: PR 31 0723d389, try 1
13:05 result [shell] PR 31: FAIL, posted for 0723d389
13:06 result [shell] review of task/hours at 50f467cd: changes
             requested
13:07 note   [shell] qa-watch: PR 31 50f467cd, try 1
13:07 result [shell] PR 31: PASS, posted for 50f467cd
13:07 note   [shell] Adam: struck review finding 1 on 50f467cd, the
             baseline was Ronza's yes
13:07 deploy [shell] [staging] shop@50f467cd live, health reports
             this commit
```

One sentence, six minutes, a FAIL that was a question, a review finding that was wrong, and one rule. Those two middle lines are the point. A lane that shows where the loop was unsure, and who settled it, is worth more than a clean one. The fleet's lane once carried the line "CORRECTION ... I was wrong, retracting", and Book 5 Chapter 22 calls that the best part of the scene.

## What you built, and what the fleet calls it

You have now built a small version of what Book 5 describes. This table is the bridge.

| You built | The fleet calls it | Book 5 |
|---|---|---|
| A named `tmux` session | A sprint or a maestro | Ch 5 |
| `state/S-*-BRIEF.md` | A brief, a handoff | Ch 9 |
| `bin/launch` | `aq-dispatch` | Ch 8 |
| `bin/steer` | `aqos-steer` | Ch 8 |
| `bin/report`, `logs/lane.log` | `aq-report-up`, the bus and the lane | Ch 10 |
| `M-RONZA` | A maestro, and `M-CONTROL` above them | Ch 5, 8 |
| `memory/`, skills | Memory, doctrine, skills | Ch 11 |
| `bin/review` | The PR sweeper and a maestro's signature | Ch 12 |
| `bin/fixloop` | The end-to-end loop, two attempts | Ch 12 |
| `bin/qa-shots`, `bin/qa-verdict` | The QA harness, as documented | Ch 13 |
| `bin/qa-post` | Commit statuses from `fleet-ci` | Ch 14 |
| `bin/qa-watch` | The harness tick, as documented, and `fleet-ci-watch` | Ch 13, 14 |
| `bin/deploy-poll` | An auto-deploy poller | Ch 15 |
| `state/NEEDS-ME.md` | `NEEDS-AHMED.md`, the decisions table | Ch 17 |
| `bin/guard` | The pane watchdog, the janitor, the sweep | Ch 18 |
| `RULES.md` | Script headers, doctrine, memory | Ch 11, 21 |

## What is still rough over there

Do not read that table as a list of finished things. Book 5 described the fleet on one day, 5 October 2026, and it kept its doubts in print. Keep them when you read it.

| Topic | What Book 5 says |
|---|---|
| Does anything merge by itself | Per repository, changed twice, not confirmed |
| Hosted CI after 5 October | Not known |
| The production gate from Telegram | Built, 23 tests, not wired in |
| The coded fan-out | Exists, tested, not the daily path |
| The private QA box | Design read, live behaviour as documented |
| The grid in three languages | As documented, on one lane |
| The 5 October promotion | Outcome not known, not reported |
| The `fleet-ci` watcher | One repository wired that day, the rest by hand |
| How many accounts are in the pool | Not printed |
| Every count | A photograph of one day |

Your own system has a list like this as well. Ours starts with a post to GitHub that this draft has not made, and cron ticks that have never run on a real server.

## What not to copy

Book 5 ends its small version with three warnings, and they fit here.

**Do not copy the size.** "AQOS has around sixty scheduled jobs because it had around sixty problems." You have the handful in this book, and you may need fewer. Tools written for problems you do not have become problems.

**Do not start with autonomy.** Every permission the fleet's agents have was granted after a period of doing it with approval, and written down with its limits. Run the loop with your eyes on it for a while. Our one turn needed a person three times: for a FAIL, for a finding, and for the signature.

**Do not copy the tools without the rule.** `guard` is only safe because of the sentence at its top. The sentence is the part to keep.

## Where Book 5 begins

You stopped at one server, one account, one shop and a lane you read with `tail`. That is the small loop. Book 5, the next in the series, shows the big one. It starts from a person with several machines and many projects, a phone, and the same five stations. The voice note on its second chapter is the sentence Ronza sent, at a larger size.

Read it next if you want to see what these shapes grow into. Or run yours for a month first, and read it with your own `RULES.md` beside you.

::: try
Give your loop one real sentence from someone who does not read code. Run every station and keep the lane. Before you merge, ask that person to look at the two pictures and say what changed. Then write one rule from whatever went wrong. If nothing went wrong, look harder at the pictures.
:::

::: key
One sentence went through task, agent, review, pictures, a signed merge and a deploy that proved its commit, and it came back as a rule. A person started each station, and posting to GitHub ran only against a stand-in. The turn needed a person for a FAIL that was a question and a review finding that was wrong. What you built maps line by line onto Book 5, including its unknowns. Copy the rules, not the size, and keep a person on the merge.
:::

::: ahmed
Do not build my system. Build yours, one scar at a time. Start with one session and one file. The day it fails you, write down why. Then you have started.
:::
