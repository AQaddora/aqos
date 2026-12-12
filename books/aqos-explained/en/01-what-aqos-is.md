%% part: The idea | What AQOS is, what one voice note sets in motion, and the map you will carry through the rest of the book.
%% partkicker: PART ONE
%% track: all
%% kicker: An operating system that is not software you install
# What AQOS is, and what it is not

Start with a picture. A person is walking down a street, holding a phone to their mouth. They speak for forty seconds and put the phone back in their pocket. Somewhere else, on machines they are not looking at, three pieces of work begin: one on an iPhone app, one on a website, one checking an admin dashboard. Nobody else was involved. An hour later the phone buzzes with screenshots.

That is the experience AQOS exists to produce. The rest of this book is the machinery behind those forty seconds.

## A definition you can repeat

**AQOS is the set of conventions, small scripts, long-running services and written rules that let one person run many Claude Code sessions on several machines at once, steer them from a phone, and trust what they report.**

Read the sentence again and notice what is missing. There is no "platform". There is no dashboard you log into, no product with a price. The name stands for the way the pieces fit, the way "the kitchen" in a restaurant means the stoves, the people, the order tickets and the habits together.

Concretely, AQOS is seven things.

```cards cols=2 caption="The seven pieces of AQOS"
[a] Machines and sessions | A handful of Linux boxes and Macs. Each runs Claude Code sessions inside `tmux`, so they keep working when nobody is watching.
[b] A Telegram control plane | A service that turns a typed message or a voice note into text typed into the right session.
[c] A reporting bus and a lane | Every session can post one line. One table stores them. One top session reads the part that matters.
[d] Pollers | Scheduled scripts that test, review and deploy without a human pressing a button.
[e] Watchdogs | Scripts that notice a stuck or dead session and bring it back.
[f] A decisions table | Anything only Ahmed can decide reaches him as a multiple-choice question with one option recommended.
[g] Memory, doctrine, skills | Files that every later session reads, so a lesson learned once is not learned again.
```

Most of these pieces are small. A typical one is 30 to 300 lines of `bash` or plain Python with no external libraries. The Telegram service itself says "stdlib only" at the top. There is no framework underneath. The value is in how the pieces fit together, and in the rules written at the top of each script.

## The construction company

::: analogy
Think of a small construction company. The **owner** phones in instructions from his car. The **site manager** takes the calls, never picks up a hammer, and makes sure every instruction reaches the right building. Each building has a **foreman** who knows its whole history. **Tradesmen** are hired for one job and leave when it is done. There is a **site radio** where everyone says one short sentence when something starts, lands or breaks. An **inspector** checks the work. A **delivery truck** leaves only when the inspector has signed. A **night guard** walks the site with a checklist. And on the owner's desk there is an **in-tray** of questions, each with tick boxes and a recommendation.
:::

Keep that company in your head. Here is who plays each role.

| In the company | In AQOS | Chapter |
|---|---|---|
| The owner on the phone | Ahmed, in a private Telegram chat | 6 |
| The site manager | The session called `M-CONTROL` | 5, 8 |
| Foremen | Maestros, sessions named `M-...` | 5 |
| Tradesmen | Sprints, sessions named `S-...` | 5 |
| The site radio | The bus and the lane | 10 |
| The inspector | Reviews, QA and fleet CI | 12 to 14 |
| The delivery truck | Auto-deploy pollers | 15 |
| The night guard | Revive and the watchdogs | 18 |
| The in-tray with tick boxes | The decisions table | 17 |

## What AQOS is not

It helps to be clear about three things it is not.

**It is not a product.** You cannot install AQOS. Paths like `/opt/aqos/bin` exist on Ahmed's machines because he put scripts there, one at a time. If you copied the folder to your own server, most of it would not make sense without the rules and habits around it.

**It is not autonomy without a person.** The sessions do real work without supervision, at night, across machines. But the system is built around one human who decides. Production of the most sensitive app, anything that deletes data, billing, DNS and accepting a security risk stay with Ahmed, by written rule. A large part of the machinery exists only to carry a question to him in a form he can answer with one tap.

**It is not finished.** Almost every script begins with a date, a quote from Ahmed and a description of something that went wrong. Several were rewritten in the week this book was researched. Chapter 23 lists what is still rough.

## Why it is shaped like this

One idea explains most of the design. An AI coding session is very capable for a few hours and then it forgets. It can hit a usage limit, lose its login, be cleared, or simply stop because a line of text was pasted and never submitted. A single session failing is not a disaster. Twenty sessions failing silently is.

So nearly everything in AQOS answers one of four questions:

1. **How does an instruction reach the right session, for certain?**
2. **How do I know what each session did, without reading its screen?**
3. **How does good work get out to users without waiting for me?**
4. **How does the system notice when something has quietly stopped?**

Part 2 answers the first two. Part 3 answers the third. Part 4 answers the fourth.

::: key
AQOS is a way of working written down as small tools and rules. One person, many sessions, several machines, a phone. The pieces are small. The fit between them is the system.
:::

::: ahmed
People ask me which tool I use. The honest answer is boring: a terminal, `tmux`, some shell scripts and a chat app. What is not boring is that every one of them was written the day after something hurt.
:::
