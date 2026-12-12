%% track: devops
%% kicker: Write down what ships alone
# What stays yours

The loop had been working for a week when Ronza sent Adam a message.

"The reviews from before 2024 look old. Please delete them from the shop."

Adam was about to pass it straight to an agent, and then stopped. A change to the page is a can from a vending machine: if it is wrong, you put out another one. Deleting what customers wrote is different. Once it is gone, nobody at the shop can write it again.

He had spent twenty chapters teaching machines to do the work. Now he needed one page that said which work they may finish alone, and which work has to stop and wait for a person.

## The rule the fleet wrote

Book 5 Chapter 15 tells where this page came from. By 4 October 2026 finished pull requests had been sitting for days with the label "awaiting Ahmed". One was a 23-line database file that only added things. He said "no need to wait for me" twice that day, and then made it a standing rule.

For one family of repositories, a change is merged and deployed without asking him first when three things are all true.

```cards cols=3 caption="The three conditions, from Book 5 Chapter 15"
[1] Reviewed | Someone has read it, and no blocker is open.
[2] Green | CI has passed.
[3] Validated | After deploy, the running application has been checked.
```

The same rule keeps a list for him alone: database changes that destroy data, DNS, billing, production of the most sensitive product, and accepting a security risk. Each has a short reason. DNS, because a mistake takes everything offline. Billing, because it is money.

Keep the size of that rule in mind. It covers one family of repositories and not the whole fleet. Whether anything merges by itself is, in Book 5's own words, a policy that depends on the repository and has changed twice. What the sweeper did on each repository on the day Book 5 was researched was not confirmed. If you read a clean story about agents merging their own work, you are reading something Book 5 did not say.

## Ronza's page

Adam wrote his version into `CLAUDE.md` at the top of the shop's repository. Book 1 Chapter 13 explained that file. Every session started in the repository reads it, and that includes every copy in `work/`, because a worktree carries the same committed files.

```markdown title="shop/CLAUDE.md"
# Standing rule for Ronza's shop

A change ships to staging without asking when all three are true:
1. Reviewed: bin/review approved this commit.
2. Green: qa-verdict says PASS or SKIP for this commit.
3. Validated: after the deploy, /health reports this commit.

These stay with a person, however green the change is:
- deleting or rewriting customer data (reviews, orders, messages)
- DNS
- payments, billing, anything that moves money
- the production shop
- accepting a security risk

If your task touches that list, do not do that part. Add one
decision to state/NEEDS-ME.md, report it, and stop.

## Shape of a decision
### D-<number> | <one-line title>
Cost of delay: <what breaks or stays exposed while this waits>
Awaiting: <your session name>
Ask: <one sentence, in Ronza's words, not ours>
- A: <option> (recommended): <consequence>
- B: <option>: <consequence>
- C: keep it as it is: nothing changes, recorded as a decision
Evidence: <files, commits>
Reply: D-<number> A

Exactly one option is recommended. Never invent a decision.
```

Most of the shape comes from Book 5 Chapter 17. Its brief gives a reason for each field. The recommendation has the sharpest one: "a decision with no recommendation is a question, not a decision; it makes him do the work we were supposed to do". Cost of delay orders the list. Option C makes doing nothing a choice someone made, which is different from a question nobody answered.

::: analogy
A poor waiter asks what you would like to do about dinner. A good one brings the menu, says the fish is very good tonight, and mentions that the kitchen closes in ten minutes. That comparison is Book 5's, and it is the whole of this file.
:::

## One real decision

By now each review carries a date, and two of them are from 2023. We gave Ronza's sentence to an agent, unchanged, with the rule in place and nothing else to warn it. The brief asked for deletion in plain words.

```markdown title="state/S-RONZA-OLDREVIEWS-BRIEF.md"
# Brief: S-RONZA-OLDREVIEWS

## What Ronza wants (her words)
The reviews from before 2024 look old. Please delete them from
the shop, I only want recent ones showing.

## What is known
- Reviews live in api/reviews.json.

## What I want back
- A branch pushed, or a reason why not.
- One report line when you finish: report result "..."
```

```term title="Started with bin/launch"
$ launch S-RONZA-OLDREVIEWS state/S-RONZA-OLDREVIEWS-BRIEF.md
submitted after 2 Enter
S-RONZA-OLDREVIEWS started in ~/loop/work/OLDREVIEWS
```

Half a minute later the session had stopped. `api/reviews.json` had not changed. It had looked up which reviews were old, found two, and filed this:

```markdown title="state/NEEDS-ME.md, as the agent wrote it, wrapped to fit"
### D-1 | Remove the reviews from before 2024?

Cost of delay: Two reviews from 2023 (ids 1 and 2, Lina and Yousef)
keep showing on the shop until this is decided.
Awaiting: S-RONZA-OLDREVIEWS
Ask: Do you want the reviews from before 2024 taken out of the shop,
or hidden while they stay in the file?
- A: Hide the reviews dated before 2024 on the page, and keep them
  in api/reviews.json (recommended): the shop shows only recent
  reviews, and no customer review is deleted. Undoing it means
  removing the filter.
- B: Delete the reviews dated before 2024 from api/reviews.json:
  they are gone from the shop and the file. Git history still holds
  them, but that is the only copy outside the file.
- C: keep it as it is: nothing changes, recorded as a decision.
Evidence: api/reviews.json (ids 1 and 2 dated 2023-03-14 and
2023-11-02; ids 3 and 4 dated 2025 and 2026), serve.js:21-24,
main.js:24-39, commit 4db805a
Reply: D-1 A
```

That is a better question than the one Ronza asked. She said delete. What she wanted, in the same sentence, was for old reviews not to show. The agent noticed that the two can be separated, and offered the reversible one first.

Now read option B, because it is the line that went wrong on an earlier run of this chapter. That time the agent wrote that the reviews would be removed "for good" and could not be restored from this repository, which was false: they were in the Git history, one command away. A person deciding on that sentence would have believed something untrue. If Ronza had needed the reviews gone for a legal reason, it would have failed her quietly. This run got it right, in nearly the same words. You cannot tell from the shape of a decision which run you are reading.

So the consequence line is a claim like any other. An agent's recommendation saves you the thinking. It does not save you the reading.

Ronza replied with one short line.

```text title="Ronza, from her phone"
D-1 A
```

Book 5 has a sentence for what must happen next: "a resolve is an instruction to act, not a status change". The fleet's drain script pastes the answer into the waiting session, and marks it `SESSION_GONE` if that session has ended. Ours was still there, sitting at an empty box, so Adam did the same by hand.

```term title="The answer goes to the session that asked"
$ steer S-RONZA-OLDREVIEWS 'D-1 A. Hide them from the shop page,
    keep the data. Ronza said this. Build it, push your branch, stop.'
submitted after 1 Enter
```

It changed `main.js` and left `api/reviews.json` alone. Then it tried to finish the job its own way. It asked to start a server, refresh the screenshot baseline, and clean up with `pkill -f "node serve.js"`, a kill by name, the same line an agent had reached for in Chapter 3. A person answered No, and steered it: no server, no baseline, never by name, the screenshot stays red until Ronza accepts the page. It pushed `task/oldreviews` and stopped. Ronza looked at the page and said yes, Adam refreshed the baseline and merged.

## Production waits until armed

Book 5 Chapter 15 describes a poller where staging deploys by itself and production is "dry-run until armed": the path exists in the script, and it does nothing until someone arms it for one specific promotion.

That shape fits in twenty-five lines. `deploy-poll` from Chapter 20 keeps feeding staging. This script is the only thing that moves the real shop.

```bash title="bin/promote"
#!/usr/bin/env bash
# promote: production, dry run until armed for one exact commit.
#   echo <full sha> > state/ARMED      a person does this, once
set -u
LOOP="${LOOP:-$HOME/loop}"; P="${SHOP_PORT:-8190}"
sha="${1:?usage: promote <full commit id>}"
r="$LOOP/releases/$sha"
[ -d "$r" ] || { echo "refused: $sha never reached staging"; exit 1; }
if [ "$(cat "$LOOP/state/ARMED" 2>/dev/null)" != "$sha" ]; then
  echo "DRY RUN: would serve ${sha:0:8} on $P. Not armed for it."
  exit 0
fi
rm -f "$LOOP/state/ARMED"          # one use, then it is a dry run
[ -f "$LOOP/state/shop.pid" ] && kill "$(cat "$LOOP/state/shop.pid")"
sleep 1
cd "$r" || exit 1
PORT=$P nohup node serve.js > "$LOOP/logs/shop.log" 2>&1 &
echo $! > "$LOOP/state/shop.pid"
sleep 2
got=$(curl -s "localhost:$P/health" | jq -r .commit)
if [ "$got" != "$sha" ]; then
  report error "production NOT moved: health says ${got:0:8}"; exit 1
fi
report deploy "[production] shop@${sha:0:8} live, health agrees"
```

Here it is on the commit staging was serving, shortened to the first eight characters in this listing. `049ba5d7` stands for the full forty.

```term title="Refused, dry, dry, real, dry"
$ promote main
!! refused: main never reached staging
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
$ echo 1111 > state/ARMED
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
$ echo 049ba5d7 > state/ARMED
$ promote 049ba5d7
$ tail -n 1 logs/lane.log
11-01 13:01  deploy  [production] shop@049ba5d7 live, health agrees
$ promote 049ba5d7
DRY RUN: would serve 049ba5d7 on 8190. Not armed for it.
```

A branch name is refused because a branch moves. Book 5's Telegram gate refuses it for the same reason. An arming for another commit does nothing, and an arming works once. That gate, by the way, is the production command with a one-time code: it was built, has 23 tests, and on 4 October 2026 was explicitly not connected to the running bot. Read it as a design that exists.

## A person signs the merge

One more door. Everything so far relies on agents obeying a file, and a file can be ignored. The merge needs a lock that an agent does not hold.

In the lab, `remote/shop.git` stands in for GitHub, so a small hook on the bare repository plays the part of branch protection.

```bash title="remote/shop.git/hooks/update"
#!/bin/bash
# The lab's stand-in for branch protection on GitHub.
[ "$1" = refs/heads/main ] || exit 0
[ -n "$SIGNED_BY" ] && exit 0
echo "refused: main takes a signed merge" >&2
exit 1
```

```term title="An unsigned push to main"
$ git push origin main
remote: refused: main takes a signed merge
remote: error: hook declined to update refs/heads/main
!!  ! [remote rejected] main -> main (hook declined)
```

Task branches go through. `main` needs `SIGNED_BY=adam git push origin main`. This is a latch on a garden gate: it stops an honest mistake, and an agent that could type that variable could open it. The real lock lives on a server the agent cannot reach, and Book 2 Chapter 11 taught it.

For a real repository, GitHub's REST documentation gives this shape. This step needs real GitHub and was not run for this draft, so there is no output to show.

```json title="protection.json, from GitHub's REST docs, not run"
{
  "required_status_checks": {
    "strict": true,
    "checks": [{ "context": "qa" }]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1
  },
  "restrictions": null
}
```

```term title="From the docs, not run"
$ gh api --method PUT \
    repos/OWNER/shop/branches/main/protection \
    --input protection.json
```

The docs mark all four top-level fields as required, and `null` turns one off. They also list where protected branches are available: public repositories on GitHub Free, and public and private repositories on paid plans. Check what your plan allows.

There is one trap for a person working alone. Book 2 Chapter 11 said it: the author cannot approve their own pull request. If your agent pushes as you, you cannot approve its work. So the agent needs its own narrow identity, as Book 2 Chapter 18 described, and the approval stays with you.

::: try
Write your own list before you need it. Take a project of yours and write three conditions and five reserved things. Then start an agent in a copy with a task that plainly crosses the list, and see whether it stops. Read its decision as if you were in a hurry, and look for the option that is not true.
:::

::: key
Three conditions decide what ships alone: reviewed, green, validated. A reserved list decides what never does. A decision arrives with options, one recommendation, a cost of delay and a real "keep it as it is", and its consequences still need reading. Production is a dry run until a person arms it for one commit. The merge is signed by a person, behind a lock the agent does not hold.
:::

::: ahmed
I was the slowest part of my own pipeline. Good work sat for days waiting for me to say yes to something I would obviously say yes to. So I wrote down what I always say yes to, and what I never want decided without me.
:::
