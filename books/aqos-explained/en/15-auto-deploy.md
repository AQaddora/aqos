%% track: all
%% kicker: Pollers, not people
# Auto-deploy on green

A change has been written, read and tested. It is merged into the branch that represents "what should be live". One step remains: making it live. In many teams that step is a person running a command, or pressing a button, usually at an inconvenient hour. In AQOS it is a small scheduled script per project, called a **poller**, and a written rule about when no person is needed at all.

## What a poller is

A poller is a script that wakes up every few minutes, asks one question ("is there a new commit on the deploy branch?"), and if the answer is yes, carries that commit all the way to a running application. Then it goes back to sleep.

The cleanest example in the fleet runs every two minutes for one of the web applications. Its whole logic fits in a picture.

```flow dir=v caption="One tick of an auto-deploy poller"
New commit? | Compare the newest commit on main with the one recorded as live. Same? Do nothing.
Is it green? | Run `fleet-ci ref <repo> main`. The repository's own test job must pass.
Build | Build the application image, with the commit id baked inside it.
Push | Push the image to the registry and note its digest: the exact fingerprint of what was built.
Deploy | On the app host, deploy from that image, by digest.
Prove it | Ask the live site's health address which commit it is serving. It must answer with this one.
Remember | Record the commit as live. Post a `deploy` line on the lane.
```

If any step fails, the commit is not live and the lane says so. If the same commit fails **twice**, it is parked: the poller stops trying until a newer commit arrives. That prevents a broken commit from being rebuilt every two minutes all night.

## The details that make it safe

Each small detail in that script exists to prevent a specific kind of wrong.

**A lock.** The cron line starts with `flock`, so two ticks never overlap. If a deploy takes six minutes, the ticks at two and four minutes simply skip.

**A memory of what is live.** A file named `deployed-sha` holds the commit that was last proven live. No new commit, no work.

**By digest, not by name.** An image name like "latest" can point at different contents from one minute to the next. A digest is a fingerprint of the exact bytes. Deploying by digest means the thing that was tested is the thing that runs.

**The commit baked into the image.** The build writes the commit id inside the application, and the health address reports it. The script's comment explains why it checks that field and not the host's own idea of the current revision: checking the other field "would pass on the wrong thing".

**A status on GitHub.** The poller posts a commit status named `fleet-deploy`, so the commit page shows both whether it passed tests and whether it reached users.

**No credentials in the script.** It relies on a registry login and an ssh host alias that already exist on the box. Reading the script teaches you nothing secret.

**No invention.** The script mirrors the repository's own deploy workflow, step for step, and says so: "There is NO staging hop, because [the workflow] has none ... I did not invent one."

An illustration of how a commit looks afterwards:

```gh kind=commit state=success title="Fix the date format on the profile page" meta="a commit on main (illustration)"
+ fleet-ci / test
+ fleet-ci
+ fleet-deploy: live, health reports this commit
```

## "Never trust the exit code"

The learning-platform poller is older and carries the best warning in the fleet. It handles two repositories every five minutes: one deploys to production, the other to staging. The build happens on box-1, the image goes to a registry, and the app host pulls it. It applies **no database migrations**: those are done by hand first.

One comment in it reads:

> Never trust [the build script's] exit code. The [platform] once went green for weeks while prod served old code; this is exactly the check that catches it.

Think about what that sentence describes. For weeks, every deploy reported success. Every dashboard was green. And users were looking at old code the whole time, because the deploy command "succeeded" without actually replacing what was running. The only reliable test of a deploy is to ask the running application what it is.

This poller is paired with a daily job at 03:30 UTC that promotes the staging line to production.

## Staging automatically, production deliberately

The poller for the voice-agent platform shows a third pattern. The development branch deploys to **staging** automatically, every five minutes. The **production** path exists in the same script but is "dry-run until armed": it does nothing until someone explicitly arms it for one specific promotion.

The lane shows the rhythm of the staging half, and what a failure looks like:

```term title="aq lane (deploy lines, sanitised shapes)"
10-04 18:48  deploy  [staging] <repo>@b97bcf78 live in 18m,
             server web verified on running tasks
MM-DD HH:MM  deploy  [staging] <repo>@<sha> live in 15m,
             server web verified on running tasks
MM-DD HH:MM  error   <repo>@<sha> NOT deployed (attempt 1/2):
             admin tests failed. Log: <path>
```

Other pollers of the same shape exist for a student-hosting platform (every three minutes), a code-map site, a news template and a demo application.

## The standing rule: no need to wait for me

Pollers are mechanism. On 4 October Ahmed added policy.

::: story 4 October: blocked by his own approval
For days, finished pull requests had been parked with the label "awaiting Ahmed". One of them was a 23-line database file that only added things. Nothing in it was dangerous. It waited because the rule said he must approve. He said "no need to wait for me" twice that day, and then made it a standing rule.
:::

The rule, recorded in a memory file, applies to one family of repositories: a learning platform, a freelancing platform and its backend, a recruitment tracker and a single-sign-on service. A named teammate leads them. For those repositories, a change is merged and deployed **without asking Ahmed first** when three things are all true.

```cards cols=3 caption="The three conditions of auto-deploy on green"
[1] Reviewed | Someone has read it, and no blocker is open.
[2] Green | CI has passed.
[3] Validated | After deploy, the running application has been checked.
```

He is told afterwards, in one line per deploy.

The rule is just as clear about what it does **not** cover. These remain his alone:

| Still Ahmed's decision | Why |
|---|---|
| Database changes that destroy data | They cannot be undone |
| DNS | A mistake takes everything offline |
| Billing | Money |
| Production of the voice-agent platform | The most sensitive product |
| Accepting a security risk | Only the owner can accept risk |

Two refinements show the care in it. Database changes that only **add** (a new column, an index created only if it does not exist) may be applied and then acknowledged. And the single-sign-on service keeps its own stricter habit: a confirmed database backup before any migration.

::: analogy
A vending machine does not need the manager to hand over every can. That is the point of a vending machine. But the safe in the back room needs two keys, and one of them is always in the manager's pocket. Auto-deploy on green decides which things are cans and which things are the safe.
:::

## A production gate from Telegram: designed, not yet in use

There is one more mechanism in the code that this book must describe carefully. It is a way to deploy by typing a command in Telegram, with a second step for production.

```text title="the deploy gate grammar (designed and tested, not wired in)"
deploy <app> staging [part] [ref]       runs at once
deploy <app> prod [part] <sha|tag>      asks for confirmation
confirm <id> <code>                     ships exactly that request
cancel <id>
```

The rules the code enforces are a good checklist for anyone designing such a thing:

- Only Ahmed, in his private chat, with a message that is not forwarded, edited or sent via a bot.
- A production request does nothing except write a pending row and reply with an id and a one-time six-digit code.
- The confirmation must match the chat, the user, the id and the code.
- Production must name an exact commit or image tag. A branch name is rejected, because a branch moves.
- The request expires after ten minutes, can be used once, and three wrong codes cancel it.
- No AI decides what is deployed. The command is parsed by a fixed grammar.
- Every request, refusal and confirmation is written to an audit table.

::: note
This gate was built and has 23 tests. On 4 October 2026 it was explicitly **not** connected to the running bot: the piece that would actually perform a production deploy is not supplied, so a production command is refused before anything is written. Read this section as a design that exists, not as something in daily use.
:::

As documented elsewhere, a few older gates remain in force: production of the most sensitive application requires Ahmed to be present in the conversation; submitting publicly to the App Store needs a one-time permission file that only he places on the signing Mac; TestFlight builds need no approval.

## What Ahmed sees

Put it together from the phone's point of view. He does not deploy. Lines appear on the lane: `live in 15m, verified`. Once in a while one says `NOT deployed`, with a reason and a log path, and the owning maestro is already looking at it. For the reserved things, a decision card arrives. Shipping has stopped being an event and become a background process with a receipt.

::: key
A poller turns a new green commit into a running application and then proves it by asking the live app which commit it serves. Two failures park a commit. For one family of repositories, reviewed plus green plus validated ships without waiting for Ahmed. Destructive data changes, DNS, billing, the most sensitive production and security risk stay his.
:::

::: ahmed
I was the slowest part of my own pipeline. Good work sat for days waiting for me to say yes to something I would obviously say yes to. So I wrote down what I always say yes to, and what I never want decided without me.
:::
