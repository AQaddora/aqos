%% number: no
%% track: everyone
%% kicker: Before you start anything running
# Who this book is for

Ronza can read a Console error now. Adam can branch, push and open a pull request. Between them they can start an agent in a terminal, read what it asks to do, and say no. All of that was hard to learn, and each piece of it still depends on one of them sitting there.

You remember the reviews in Book 3, red for three days. Nobody saw. The check existed. The agent existed. The pull request page existed. Nothing joined them together.

This book joins them.

Books 1, 2 and 3 were skills: the terminal, Git and GitHub, the browser. This one is the machine you build out of those skills. By the end, one sentence from Ronza becomes a task, an agent does the work, a second agent reads it, a program photographs the page before and after, a person signs the merge, a staging copy proves which commit it runs, and whatever went wrong is written down where the next session will read it.

## The one idea

```text
task -> agent -> review -> deploy -> lesson
  ^                                    |
  +------------------------------------+
```

Five stations and one arrow. The arrow matters most. A line that ends at `deploy` is a pipeline, and a pipeline makes the same mistake on Friday that it made on Monday. When the lesson goes back into the next task as a written rule, the line closes and you have a loop.

You will build it in a folder called `~/loop`, on Ronza's shop from Book 3, one station at a time.

## What you need first

```cards cols=3 caption="What each earlier book gave you"
[Book 1] Terminal Explained | An agent in a folder, permission prompts, exit codes, killing by process number, `tmux`, `cron`, trustworthy shell scripts.
[Book 2] GitHub Explained | Commits, branches, remotes, pull requests, reviews, branch protection, CI, runners, narrow tokens, and an agent's road through Git.
[Book 3] DevTools Explained | The one-sentence fault report, Playwright, `check.sh`, baselines, and the rule to stop only what you started.
```

This book will not teach those again. When it needs one, it points back in a single line. If a word such as `tmux`, `check.sh` or branch protection means nothing to you, that is the chapter to read first. An hour there will save you three here.

## AQOS comes next

Book 5 is *AQOS Explained*, the manual for the fleet Ahmed runs. It comes after this one, so you do not need to have read it.

This book builds the small loop, and Book 5 shows the big one: a large system that exists, with many sessions, several machines and scripts that grew one failure at a time. The small one is yours, and this book ends where Book 5 begins. When we borrow an idea from the fleet, we tell it here in plain words and name the Book 5 chapter, so you can read it later with your own version already working.

Book 5 is a photograph of one day. Everything it says about the fleet was read on 5 October 2026, and this book did not check it again. So you will see "on the day Book 5 was researched", and "as documented" where Book 5 itself could only read a document. Where Book 5 says something is unknown or still rough, we leave it unknown and rough. It lists its own limits in Chapter 23, and that may be its most useful chapter.

Everything else in this book is something we ran. If a block shows what a terminal printed, a terminal printed it, lightly trimmed. If a step could not be run, the text says so. Ronza, Adam and their tasks are invented for teaching, as in the earlier books. The commands and the failures are real, and that includes the failures that made us look careless.

## Three tracks, and where to stop

The book has three parts, one for each kind of reader. You choose how far to go.

```cards cols=3 caption="Stop at the end of any part. Each one leaves you with something complete."
[everyone] Part One | One agent, one task. Chapters 1 to 8. A real task, a brief it cannot misread, a named session, a verified message, a recovery from a cleared session, a report line, and a pull request. You can stop at Chapter 8.
[dev] Part Two | Rules, and a second reader. Chapters 9 to 16. Memory as files, skills, a lead session, gates, a second agent that reviews the first, a bounded fix loop, a browser, and a verdict computed from evidence. You can stop at Chapter 16.
[devops] Part Three | The loop on a server. Chapters 17 to 24. Before-and-after pictures, posting them on the pull request, a QA runner, deploy on green, what stays yours, a night guard, and one full turn.
```

Ronza reads Part One with everyone else, and she does not need to read code to finish it. Adam leads Part Two. In Part Three he rents a small Linux server, and Ronza judges changes from pictures on her phone, without opening the diff. That is a skill she builds on purpose, and the book helps her build it.

::: note
A green tick is a claim. Book 5 uses that sentence, and this book keeps testing it. Each part ends with something you can check for yourself, and you should check it.
:::

## What it costs

Three kinds of cost, stated before you start.

**Allowance.** Agents run on a subscription or an API account, and every run spends something. One small task costs very little. A session left running on a large task, or a loop that retries, can spend a day's allowance while you are at lunch. Book 5 calls the fleet's real fuel "account allowance", says the supplier sets the limits, and says a heavy week can still end with work waiting for a reset. The chapters print turn counts and times from our own runs, so you can judge. Your numbers will differ.

**Machine.** Sessions, Playwright and test runs all want a processor. A laptop will do for Part One. Part Three is easier on a small rented server, and Chapter 19 explains why that server should do one heavy thing at a time.

**Attention.** This is the one people leave out. Early on, the loop costs more of your attention than doing the work by hand would, because you read everything it does. That is correct, and it is how you find out what can be trusted. The time comes back later, and only for the parts you have checked.

## The warning

::: warn
From Chapter 4 onwards, you run an agent that keeps working when you are not looking. It can edit files and run commands on your machine, with your account, under whatever permissions you gave it. Start in a folder that holds nothing precious, on a project that is under Git, with everything pushed. Read what the session did before you trust it. Book 1's safe habits still apply, and they matter more here because you will not be there to read the prompt.
:::

Two limits hold for the whole book.

**Do not start with autonomy.** That is Book 5's advice, and it says why: every permission the fleet's agents have was granted after a period of doing the same thing with approval, and was written down with its limits. You will start with an agent you watch, then one that stops at a pull request, and you will widen things only when you have evidence.

**A person signs the merge.** The loop you build here builds, tests, photographs and reviews without being watched. It does not merge by itself. Book 5 is honest that the fleet's own merge policy has moved twice and depends on the repository, and that what happens on each repository today was not confirmed. If the fleet has not settled that question, you do not need to settle it this month.

You will also meet a rule that protected the machines this book was written on: stop only what you started. Keep the process number when you start something, and use that number to stop it. Book 3 taught it for one script. Here it applies to everything, because a loop that cleans up after itself by name will one day clean up something that was not its own.

## How to read it

Read in order, at least through Part One. Each chapter adds one piece to `~/loop`, and later chapters call what earlier ones built. Type the scripts. Run them. Break them on purpose, because every script in this book exists because something went quietly wrong, and you will trust it more once you have seen it catch that.

Keep a small file open as you go. The first time something surprises you, write down the date, what happened and what you would do differently. You will not know why yet. Chapter 23 will tell you, and you will already have started.

::: ahmed
Do not build my system. Build yours, one scar at a time. Start with one session and one file. The day it fails you, write down why. Then you have started.
:::
