%% track: devops
%% kicker: The arrow that closes the loop
# From failure to rule

The session had stopped. Adam opened the lane to see how it went, and the last line was the one saying it had started.

He looked at the session's screen instead. The final message was a good one, and it ended like this:

```text title="S-RONZA-OLDREVIEWS, the end of the pane"
report result "Blocked on D-1: deleting the two pre-2024 reviews
(ids 1, 2) is held for Ronza. Recommended alternative is hiding them
on the page without deleting. Nothing pushed; see state/NEEDS-ME.md."
```

"Is there a line on the lane?" he asked the room.

There was not. That is the real run from Chapter 21. The session had read the brief, read the reviews and written its decision. It never ran `report`. It wrote the command out as words, as the last thing it said, and stopped. When Ronza's answer came back and the branch was pushed, it did the same again: `report result "D-1 A built and pushed to task/oldreviews (1e9cc4c)...`, on the screen and nowhere else. An earlier run of that chapter had done it too. The brief told it to run that line, and each time it stated the line in a tidy, confident way that looked like a report and reached nobody.

Adam could fix this by telling that session. That would fix one conversation.

## The fix is never to correct that agent

Everything so far in this book is a straight line with a station at each end: task, agent, review, deploy. The last station is what bends it into a circle. Book 5 quotes one sentence from the earlier book on this:

> When I catch an agent doing something wrong, the fix is never to correct that agent. It is to write the rule into the file that the next five hundred agents read.

Book 5 Chapter 21 is that habit, laid out as a timeline. Open almost any script in `/opt/aqos`, it says, and you find a date, a sentence Ahmed said, and a description of something that went wrong. Only then comes the rule, and after it the code. Three months of those headers read as three lessons. July and August: do not trust the flag. September: do not trust "sent". October: do not trust the centre.

Step 6 of Book 5's small version is the same habit in three lines, and it says this is the step that turns forty lines of shell into a system. Here is ours, with one more field, because the failure is the part you will want in six months.

```markdown title="RULES.md, the first entry"
# Rules for Ronza's shop
Oldest first. Each one cost us something.

## 2026-11-01: the result was typed, not reported
Words: "Is there a line on the lane?" (Adam)
Failure: S-RONZA-OLDREVIEWS ended two turns with the words
`report result ...` in its message. It never ran the command.
logs/lane.log had no result line.
Rule: report is a command, not a sentence. Run it, then run
`tail -n 1 ../../logs/lane.log` and check the line is there, before
you stop.
Why: nobody reads the final message of an unattended session. The
lane is what gets read.
```

The four parts each do a job.

| Part | Why it is there |
|---|---|
| The date | Book 5's folder is a changelog for the same reason. You can line a rule up against what else happened that week. |
| The words | What the person actually said. It keeps the rule tied to a real moment. |
| The failure | What happened, with names. This is what stops you deleting the rule later. |
| The rule, and its Why | The rule tells a session what to do. The Why lets it judge whether this case matches. |

Book 5 Chapter 11 is firm about that last one. A rule without a reason gets applied in the wrong place, or dropped the first time it is inconvenient.

## Where the next session reads it

A rule in a file nobody opens is a diary. `RULES.md` sits at the top of `~/loop`, and sessions work two folders down in `work/`. So one line in the standing rule from Chapter 21 points at it:

```markdown title="shop/CLAUDE.md, near the top"
Before you start, read ../../RULES.md. Those are the lessons so far.
```

Every session now passes through that line on its way in.

Book 5 Chapter 11 offers three containers, and picking the wrong one is a mistake of its own.

```cards cols=3 caption="Where a lesson goes"
[memory] A fact or a preference | "This is true here." One file in `memory/`, with its Why. Chapter 9.
[doctrine] A standing behaviour | "We always do this." Ours is `RULES.md` and `CLAUDE.md`.
[skill] A way of doing a task | "This is how this kind of job goes." Chapter 10.
```

"Report is a command" is a standing behaviour for every session, so it went in `RULES.md`. Had it been "Ronza's reviews live in `api/reviews.json`", that would be memory. Had it been a six-step method for hiding data without deleting it, that would be a skill.

Then there is the fourth step in Book 5's picture: steer the living. A new rule reaches the next session by itself. A session already running has read its files and will not read them again, so it needs a line of its own, with `steer` from Chapter 5. We had finished with that session, so there was nobody to steer. On a busy day this step is the one people forget.

## Testing the rule

A rule is a claim until something obeys it. The next task was T9, the one in Chapter 24, with a `report` line in its brief. Its lane line was the test.

```term title="The lane, after S-RONZA-HOURS stopped"
$ tail -n 1 logs/lane.log
11-01 13:03  result  [S-RONZA-HOURS] Opening hours added under the
             contact form on branch task/hours, commit 0723d38
             (pushed). ...
```

The session ended by saying: "The report result line ran and is in logs/lane.log, as RULES.md asks." One run is one run. But the same kind of agent had failed this three times, and passed once the rule could be obeyed.

A rule can also find the next problem, and that is the normal shape of this work. On the earlier run of Chapter 21 a first draft of this rule went to a session that obeyed it and could not: it called `report` by its full path with some variables in front, and our allow list only matched the bare word. The call was refused. It stopped and said so, left the exact command for a person, and did not work around it. Book 5 Chapter 22 has a scene like it, where the lead session meets a denied permission and does not look for a way around the policy. We had not told ours to behave that way.

```markdown title="From that run, a second entry"
## 2026-11-01: the rule worked, and the door was too narrow
Words: "Call it plain." (Adam)
Rule: call `report` by its bare name, exactly as the brief prints it.
Why: an allowlist matches the words, not the meaning.
```

The session after that found a fault in the first rule. It could not run the `tail` step, because `logs/lane.log` is not in its folder: the lane is two levels up. We had written the rule from where we stood, without thinking about where the reader stands. The `../../` in the entry above is that correction.

Book 5 Chapter 11 has a story of a memory note that was wrong and blocked the only signing machine. When it was rewritten, the new version kept a paragraph titled "why this note was rewritten". Rules are written in a hurry, right after something went wrong. They can be wrong, and the correction belongs in the file along with the mistake.

## When the rule should be code

Not every lesson belongs in prose. Here is a different failure from the same day, and it did not go in `RULES.md` at all.

Early in the lab, our first `check.sh` run ended badly. The installed Playwright could not find its browser, and the check stopped with exit code 2. A moment later our first version of the deploy poller ran.

```term title="The same minute"
$ ./check.sh
!! ERROR browserType.launch: Executable doesn't exist
check finished with exit code 2
$ tail -n 1 logs/lane.log
11-01 10:02  deploy  [shell] [staging] shop@1589205b live, health
             reports this commit
```

That first poller had no green step. It put an unchecked commit on staging, proved with `/health` that this commit was running, and reported success. Every word of the lane line was true. The health check answers one question, which commit is running. Nobody had asked the other one.

A rule saying "only deploy green commits" would be a sentence for a script to ignore. Scripts do not read `RULES.md`. So this lesson went straight into the poller as a step that refuses. Book 5 finds the same habit in the fleet's folder: tools refuse, they do not guess.

So there is one more question to ask before you choose a container. **Can the machine be made to refuse?** If it can, write the refusal, and put the date and the reason in a comment above it, the way the fleet does. Keep prose for judgement, where only a reader can decide.

```flow dir=v caption="The habit, in order"
Stop | Do not just fix it. Leave the evidence where it is.
Name it | Date, the words, the failure, the rule, the reason.
Can it refuse? | If a script can enforce it, make the script refuse.
Choose the container | Memory, doctrine or skill for what only a reader can apply.
Steer the living | Running sessions get a line. Future sessions read the file.
Test it | The next run either obeys or shows you what is wrong with the rule.
```

One warning of our own. Every session reads this file, so each line has a cost. Keep the rules few and sharp. The reason beside each one tells you when it can go: when the reason no longer holds, you can delete the rule with a clear head.

## The bill for this book

Everything in this table happened in our lab while we wrote these chapters. Each one was cheap, and each had to go somewhere. Read the right-hand column. Most of them became a refusal, a flag or a line in a script, and few became prose.

| What went wrong | Where the lesson went |
|---|---|
| Twice, an agent reached for `pkill -f "node serve.js"`, a kill by name. The allow list held the command at a prompt or refused it each time | The allow list, Chapters 3 and 21. Our words had not stopped it |
| The same agent wrote `rd.sh` outside the repository and never reported it | Reading the transcript, Chapter 3. The brief had not stopped it |
| A new pane started plain `claude` with every check off | Read the mode line first, Chapter 4 |
| `--allowedTools` limited nothing, because bypass was the default in a settings file | `--permission-mode dontAsk` on the command line, Chapter 14 |
| The crude `steer` said `submitted` on a trailing backslash | `steer` reads the box, Chapter 5 |
| Comparing 40 characters gave a false "still pending" | 30 characters, Chapter 5. Still a check and not a proof |
| A log with no reader would have hung `report`, and its error leaked to the caller | A child shell with a two-second limit, Chapter 7 |
| One chained command matched no allow line, and a session waited at a prompt with nothing on the lane | Allow lines, one at a time, Chapter 7. Chapter 22 watches for it |
| A relative `origin` URL failed from a worktree | An absolute URL, Chapter 8 |
| The trust question sits on `No, exit`, and three sessions quit on Enter | `launch` answers it, Chapter 8 |
| Our brief said `check.sh` must exit 0, so an agent tried to refresh the baseline itself | The brief now says that check waits for Ronza, Chapter 8 |
| Two copies on one port: a broken copy passed with exit 0 | One port per copy, Chapter 8 |
| A lead sent a sale with two owners to one sprint | One line in the mission, Chapter 11 |
| A stale server made `check.sh` green against the wrong copy | `check.sh` refuses a busy port, Chapter 15 |
| `kill` without `wait` gave a false ERROR on the second photograph | `wait` in `qa-photo`, Chapter 17 |
| We saved a wrapper shell's number as the staging PID, so `deploy-step` stopped nothing | Caught by `/health`, Chapter 20. Save the PID of the process itself |
| `qa-post` stopped on "nothing to commit" when the same pictures came back | A quiet `git diff --cached` test first, Chapter 18 |
| A plain `kill` on a pane's process number did nothing | `kill -HUP`, Chapter 4 |

Two of those rows, the broken copy on a shared port and the stale server, are a green tick that lied, and both are now refusals. Nobody has to remember them.

::: try
Open your lane or your terminal history and find the last thing an agent got wrong. Write one entry with a date, the words, the failure, the rule and the reason. Point your `CLAUDE.md` at the file. Then run the same kind of task again, and read the result as a test of the rule. If nothing changed, the rule is in the wrong place or says the wrong thing.
:::

::: key
A failure becomes a dated rule with its words, its story and its reason, written where the next session reads it. Choose the container, and if a script can refuse, make it refuse. Steer sessions already running. Then test the rule on the next run, because rules can be wrong too. This arrow from lesson back to task is what makes the loop a loop.
:::

::: ahmed
I am not proud that these things broke. I am proud that each of them broke once. Write the date and the reason at the top of the fix. In six months you will not remember why the rule exists, and you will be tempted to remove it.
:::
