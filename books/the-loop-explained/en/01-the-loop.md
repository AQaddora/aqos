%% part: Part One: For Everyone | One agent, one task. From a single prompt to a pull request that an agent opens and stops at. Eight chapters, and you never need to read code.
%% partkicker: TRACK ONE
%% track: everyone
%% kicker: Five stations and one arrow
# The loop on one page

"Add a line about free delivery," Ronza said.

Adam opened his laptop. He started an agent in the shop's folder, typed the sentence, and read the answer. It said the line had been added. He pushed the change and went to make coffee.

Three weeks later, a customer asked why the delivery line was missing from the phone page. Nobody could say when it had gone, or who had looked at it, or what had been checked. The agent's session was long gone. All they had was a commit message that said "update".

Nothing in that story is a disaster, and nothing in it was done badly by any one person. The trouble is the shape. A request went in, a change came out, and nothing was left behind except the change.

This chapter gives that shape a better version. It has no commands. You will walk the five stations once on a real request from the fleet, and once on Ronza's.

```text
task -> agent -> review -> deploy -> lesson
  ^                                    |
  +------------------------------------+
```

## One voice note

On the evening of 27 September 2026, at 19:47 UTC, Ahmed recorded one voice note in Arabic and sent it to a Telegram bot. Book 5 opens with that note and follows it across the machines. Here we follow it across the five stations.

The note concerned one product that exists twice, as a web application and as an iOS app. He asked for four things in a single breath:

1. On both the web app and the iOS app, rename one country in a list and move it out of the "recommended countries" section, keeping it findable by search.
2. In a pop-up, fix an expand button that a check mark was covering.
3. Check that some earlier requests on the admin dashboard had really been done.
4. "When you finish, send screenshots, send a TestFlight build, and promote to production."

### Station one: task

That message is no ticket. It has no headings, and it mixes two platforms, a bug, a verification and a release. Someone has to turn it into work that can be handed over.

In the fleet that someone is a session called `M-CONTROL`. It is itself an agent, with a written job description: you do not do the work, you dispatch it, track it and report back. It decided which session owned each part. The iOS session got the iOS half and the release steps. The web session got the web half. The admin check went to the session that owned the admin side. Each hand-off was logged as one line before work began.

No clever routing algorithm did this. A model followed a job description, and ordinary small tools carried the text.

::: note
The note, and the fact that it became work for an iOS sprint, a web sprint and an admin check, are in the system's command table. The exact wording sent to each session that evening was not recovered when Book 5 was written. Book 5 Chapter 2 says so, and so do we.
:::

### Station two: agent

Two things then happened at once. A session whose whole world was Swift and Xcode started changing the iOS app. A different session, in a web project, started changing the website. Neither knew the other existed. Each worked on its own branch and ended with a pull request.

That is what "from one voice note" means in the fleet. It sounds grand, and it rests on something plain. Each session is one agent, in one terminal, with one job, doing what you will do in Chapter 2.

### Station three: review

Book 5 does not follow this one note through review, so we will not pretend to. It gives the general road instead. Work goes on a branch and never straight to the main branch. Before it moves on, other things read it: a pull request sweeper and the long-lived lead sessions, which Book 5 calls maestros, read the change, and a tool called `fleet-ci` runs the tests and posts commit statuses.

The reason for this station is one line from Book 5 that you will meet again and again: agents report what they intended to happen. A session that ran a command and saw no error will tell you the tests pass. Whether the tests ran at all is a separate question.

### Station four: deploy

The return leg had an order, and the order mattered. Screenshots reached Telegram first. Then the TestFlight build. Then the production step.

Screenshots came before any build was uploaded. So a person saw the result before any build went up. In the general road, a web deploy works the same way: a poller notices a new commit, builds it, deploys it, and then asks the running app which commit it is serving. An exit code of zero is not enough. The running copy has to prove it.

### Station five: lesson

Later the same evening, Ahmed typed a standing rule for that app: whenever there are updates, screenshots to Telegram first, then TestFlight, then submit, and confirm that every store language is still present on the signed build.

That rule went into a memory file that every session working on that app reads when it starts. Nobody has to say it again.

Look at what happened. Something was said once, in a hurry. It became a file. The file outlives the session that heard it, and the next task starts from there. That is the arrow at the bottom of the drawing, and Book 5 finds the same pattern in every chapter.

## The same five stations, on one line of text

Now Ronza's request, drawn properly. This is the same small job Adam did badly at the top of the chapter.

| Station | The voice note | Ronza's delivery line |
|---|---|---|
| Task | `M-CONTROL` splits it and writes each part down | "A Free delivery over 500 ILS line under This week", written where it can be found again |
| Agent | Two sessions, each on its own branch | One agent, one branch, one folder of its own |
| Review | Sweeper, maestro review and `fleet-ci`, as a general road | `check.sh` runs. A second agent reads the diff. Ronza looks at the before and after pictures |
| Deploy | Screenshots, then a test build, then the production step | A staging copy reports the commit it serves |
| Lesson | A standing rule in a memory file | One dated line in `RULES.md`, read by every later session |

A few minutes of extra work, for one line of text. It would be silly to hand-build all of that for one line, and you will not. The scripts do it. But go back to the customer's question: why is the delivery line missing from the phone page? With the bottom row of that table, the answer is sitting in a file, and with the row above it you know which commit first lost the line.

```flow dir=v caption="What each station leaves behind"
Task | A file that says what was wanted, in the words of the person who wanted it.
Agent | A branch, and a line saying what the agent claims it did.
Review | A verdict from something that did not write the code, with evidence you can open.
Deploy | A running copy that names its own commit.
Lesson | A rule, with the date and the reason, where the next session reads it.
```

Every station leaves something behind that survives the session. Keep that in mind when a chapter looks like more paperwork than the task deserves. The files are the machine. The agents come and go.

::: analogy
A good restaurant kitchen runs the same loop every night. An order comes in on a slip of paper. A cook makes the dish. The head chef tastes it at the pass, before it leaves. It goes out to the table. If a customer sends it back, the reason goes on the board and tomorrow's cooks read it before service. Take away the board and the kitchen makes the same mistake every Friday, however good the cooks are.
:::

## Where this book goes

The parts of the book walk the stations in order.

```cards cols=3 caption="The stations, by part"
[Part One] task -> agent | One agent does one real job, and you learn to believe what happened instead of what it said.
[Part Two] agent -> review | Rules that last, and a second reader that did not write the code and cannot change it.
[Part Three] review -> deploy -> lesson | The checks run on a server, the pictures land on the pull request, the running copy proves itself, and the failure becomes a rule.
```

Each chapter also carries a piece of `~/loop`, the folder you are building. By the end it holds the shop, one copy of the code per task, a folder of plain state files, a log, a folder of evidence per commit, and a dozen short scripts with a few helpers beside them. Book 5 Chapter 24 says its own miniature is about forty lines of shell. Yours will be longer, because it goes further, and it has the same skeleton.

## What the loop does not do

It does not remove you. Book 5 is direct about this: the system is designed around a single owner, and what only the owner can decide still waits for the owner. The loop takes away the watching. It does not take away the deciding.

It will not make a weak request strong either. Every station passes along what it was given. A muddled task produces a confident, tidy, wrong pull request, which is why the next two chapters are about what you say to an agent, and how you find out what it did.

::: try
Pick one change you made recently, with an agent or by hand. Go through the five stations and write down what it left behind at each. Where is the request, in the words of the person who asked? What did anything other than the author check? How do you know what is running now? What would stop the same mistake next month? Most people find one or two stations with nothing in them. Those are where your next failure will come from.
:::

::: key
Task, agent, review, deploy, lesson. Each station leaves a file behind that outlives the session. The lesson goes back into the next task as a written rule, and that arrow is what makes it a loop instead of a pipeline.
:::

::: ahmed
I talk the way I think: everything at once. I stopped trying to speak in tickets. The system's job is to turn my mess into clean work orders, and to tell me what it understood before it starts.
:::
