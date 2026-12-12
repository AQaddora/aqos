%% number: no
%% track: all
%% kicker: Read this first
# Before you start

This is the fifth book in the series. Book 1 taught you to read a terminal. Book 2 taught you Git and GitHub: branches, pull requests, CI. Book 3 taught you to read the browser's panels. In Book 4 you built your own small loop. This book uses all of those vocabularies without re-explaining them. If words like `tmux`, `cron`, branch, pull request or commit status feel foreign, keep the glossary at the back open, or read the earlier books first.

Here is what this book is about. Ahmed builds software for several projects at the same time. He does it with many AI coding sessions running on a handful of machines, and he steers most of them from his phone, often by voice. The glue that makes this possible has a name: **AQOS**. It is not an app you can download. It is a collection of small scripts, long-running services and written rules that grew one failure at a time.

The earlier book, *How I Build With AI*, was a letter with numbers. It said what Ahmed's quarter looked like. This book is the manual. It explains how each mechanism actually works, step by step, and why it exists.

## Who this is for

Two kinds of reader.

The first is the curious beginner who finished Books 1 to 4 and wants to see what those skills look like when they are pushed far. You do not need to build any of this. Every chapter has an analogy from ordinary life, and you can read it as the story of how a one-person studio is organised.

The second is the developer who already runs one or two AI sessions and wonders what happens at ten or twenty. For you the script names, the file shapes and the failure stories are the point. The last part of the book shows how to build a small version in a weekend.

## The honesty rules of this book

Everything here was checked against the real system on one day, 5 October 2026, by reading the code, the service definitions, the scheduled jobs and the fleet's own log. Nothing was changed or restarted to write it. Three levels of confidence are used, and the text tells you which one applies:

- **Read in the code.** Stated plainly, as fact.
- **Documented.** Written in a rulebook or state file, but the code that implements it lives on a machine that could not be read that day. The text says "as documented".
- **Not confirmed.** Designed, partial or possibly out of date. These appear only in clearly marked notes, or not at all.

::: note How to read the grey boxes
When you see a box with this label, it is the book being honest about a limit: something that exists on paper but was not seen running, or a number that may have moved since the day of writing.
:::

Two more rules.

**No project names.** The work is real, but clients are not named. You will read "an iOS app", "a web platform", "a learning platform". Session names are replaced with neutral ones such as `M-SHOP` and `S-SHOP-SWIFT`. Machines are named by role: the control Mac, box-1, the signing Mac.

**Internal names stay internal.** Inside the system, the Telegram service is called *hermes* and the long-lived lead sessions are called *maestros*. The team that works with Ahmed never sees those words. They see one bot, called **Digital Ahmed**. A small check in the code even refuses to send a team message that contains an internal name. This book uses the internal names because it is the book about the internals.

## How the book is laid out

```cards cols=2
[Part 1] The idea | What AQOS is, one voice note followed end to end, and the map of layers.
[Part 2] The pieces | Machines, sessions, the front door, the queue, dispatch, files, the bus, memory.
[Part 3] Quality and shipping | Reviews, QA, the fleet's own CI, deploy on green, shipping an iOS build.
[Part 4] Staying alive | Decisions, revive and watchdogs, accounts as capacity, rituals and reports.
[Part 5] Lessons | Every failure and the rule it produced, a day in the system, what is still rough, and a small version you can build.
```

You can stop after Part 1 and still be able to explain AQOS to a friend. Parts 2 to 4 are the manual. Part 5 is where the lessons are.

::: ahmed
I did not design this system on a whiteboard. I got stuck, I got angry, and then I wrote a rule so it would not happen twice. If you remember one thing from this book, remember that order.
:::
