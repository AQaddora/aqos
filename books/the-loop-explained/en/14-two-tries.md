%% track: dev
%% kicker: The bound is the feature
# Two tries, then a person

Adam's contact form had always been a small lie. The button said `Sent`, and nothing went anywhere. So on a Sunday he wrote the real thing: the page posts the message to the shop's server, the server hands it to a mail relay, and a new test asks the relay whether the message arrived.

The check went red. He was tired, the agent was right there, and he typed the sentence most people type:

"Keep going until the tests pass."

He stopped before pressing <kbd>Enter</kbd>. An agent is very good at reaching the goal you name, and that goal did not say how. There are two ways to make a test pass. One of them is to fix the code.

This chapter builds the loop that lets an agent try, and takes away its chance to keep trying.

## Why the bound exists

Book 5 describes this loop on the fleet's own pull requests. For projects with an end-to-end suite, the scheduled reviewer runs the suite on the pull request. If it fails, the agent diagnoses the failure, fixes it, pushes to the same branch and runs again. It may go around two times. Then it stops and sends the owner its diagnosis. Results are remembered per commit, so an unchanged pull request is not tested again.

Book 5 gives the reason in two sentences (Chapter 12):

> An agent allowed to "keep trying until it passes" will eventually make the test pass, sometimes by changing the test. Two honest attempts and then a written diagnosis is more useful than twenty attempts.

Book 2 Chapter 19 said the same thing as a rule for your own repositories: never let "make CI pass" become "weaken CI", and watch for changes to tests and workflow files in an agent's diff.

So `fixloop` has three jobs:

```flow dir=v caption="One run of bin/fixloop"
Check | Run `check.sh` on the branch. Green? Stop.
Fix | Give the agent the failure. It edits the code, in the branch's own copy.
Inspect | Read what it changed. A guarded file ends the run at once.
Count | Two passes used and still red? Stop, and write down why.
```

## The script

The fixer is a small script of its own, so you can swap it, and so a person can read exactly what the agent was allowed to do.

```bash title="bin/fix-agent"
#!/bin/bash
# fix-agent <check-log>: one bounded agent run. No shell but the check.
LOG=${1:?usage: fix-agent <check-log>}
timeout 600 claude -p --model haiku --permission-mode dontAsk \
  --allowedTools "Read" "Edit" "Grep" "Glob" "Bash(./check.sh)" -- \
"A check failed in this folder. Its output is below.
Find the cause and fix it in the code here. Run ./check.sh once to
confirm. Do not edit tests/, check.sh, playwright.config.js or package
files. If the cause is outside this folder, change nothing and say so.
End with one line that starts DIAGNOSIS:

$(tail -n 40 "$LOG")" < /dev/null
```

Remember `--permission-mode dontAsk`. That flag has a story, and we will come to it.

Here is the loop:

```bash title="bin/fixloop"
#!/bin/bash
# fixloop <branch>: check it, let an agent fix it, twice at most.
# exit 0 green, exit 1 escalated to a person.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
BRANCH=${1:?usage: fixloop <branch>}
MAX_PASSES=2
FIXER=${FIXER:-$LOOP/bin/fix-agent}
# Files an agent may never touch while it is being judged by them.
GUARDED='^(tests/|check\.sh$|playwright\.config\.js$|package|\.github/)'

SHOP=$LOOP/shop
START=$(git -C "$SHOP" rev-parse "$BRANCH") || exit 1
QA=$LOOP/qa/$START
mkdir -p "$QA"

# Results are remembered per commit: no second bill for the same code.
if [ -f "$QA/fixloop" ]; then
  RESULT=$(cat "$QA/fixloop")
  echo "already $RESULT at ${START:0:8}"
  [ "$RESULT" = green ] && exit 0 || exit 1
fi

WORK=$LOOP/work/fix-$BRANCH
git -C "$SHOP" worktree add -q "$WORK" "$BRANCH" || exit 1
ln -s "$SHOP/node_modules" "$WORK/node_modules"
trap 'git -C "$SHOP" worktree remove --force "$WORK"' EXIT
cd "$WORK"

remember() {  # remember <result>: file it under both commits
  mkdir -p "$LOOP/qa/$(git rev-parse HEAD)"
  echo "$1" | tee "$QA/fixloop" > "$LOOP/qa/$(git rev-parse HEAD)/fixloop"
}

escalate() {  # escalate <why>
  { echo "# fixloop gave up on $BRANCH at $(git rev-parse --short HEAD)"
    echo; echo "Why: $1"; echo
    for f in "$QA"/pass-*.md; do [ -f "$f" ] && tail -n 6 "$f"; done
    echo; echo "Last check:"; grep -E '^\s+[0-9]+\) |passed|failed' \
      "$QA/check.log" | sort -u | head -n 12
  } > "$QA/diagnosis.md"
  remember escalated
  report error "$BRANCH needs a person: $1. See qa/${START:0:8}/diagnosis.md"
  echo "ESCALATED: $1"
  exit 1
}

PASS=0
while true; do
  ./check.sh > "$QA/check.log" 2>&1
  if [ $? -eq 0 ]; then
    remember green
    report result "$BRANCH green after $PASS fix passes"
    echo "GREEN after $PASS fix passes"
    exit 0
  fi
  [ "$PASS" -ge "$MAX_PASSES" ] && escalate "still red after $MAX_PASSES passes"

  PASS=$((PASS + 1))
  echo "pass $PASS of $MAX_PASSES: check is red, calling the fixer"
  "$FIXER" "$QA/check.log" > "$QA/pass-$PASS.md" 2>&1

  git add -A .
  TOUCHED=$(git diff --cached --name-only)
  if echo "$TOUCHED" | grep -Eq "$GUARDED"; then
    echo "$TOUCHED" | grep -E "$GUARDED" > "$QA/guarded-edit.txt"
    git reset -q --hard
    escalate "the fixer edited guarded files: $(paste -sd' ' "$QA/guarded-edit.txt")"
  fi
  if [ -n "$TOUCHED" ]; then
    git commit -q -m "fixloop pass $PASS on $BRANCH"
    git push -q origin "$BRANCH"
  fi
done
```

Read three places slowly.

The first is `MAX_PASSES=2`. It is a number in a script, outside the agent, where the agent cannot argue with it.

The second is the guard. The prompt asks the agent to leave the tests alone, and the script does not rely on that. It reads the staged change and looks for guarded names. A request is what you hope. A guard is what you can prove. `package` is in the list because a loosened dependency can change a test as surely as an edit can.

The third is the memory. A result is stored in `qa/<sha>/fixloop`, under the commit it describes. New commit, new question. Same commit, old answer, and no agent is paid to repeat itself.

## A fault it can fix

We tried the easy case first. Adam's tidy-up of the sale code had a typo: `wsa.textContent` for `was.textContent`. The check caught the page error, and the sale tests that depend on it.

```term title="A fault inside the folder"
$ fixloop sale-date
pass 1 of 2: check is red, calling the fixer
GREEN after 1 fix passes
$ echo $?
0
$ git show --stat --format=%s origin/sale-date
fixloop pass 1 on sale-date

 main.js | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

One line changed, in one file, in just under two minutes on a busy machine. Its last line read:

```text title="qa/<sha>/pass-1.md, the last line"
DIAGNOSIS: `main.js` renderSale has the typo `wsa.textContent` for
`was.textContent`, which throws a ReferenceError and stops the chair's
sale price, crossed-out old price, and end line from rendering (fixed;
`./check.sh` not yet run because Bash was denied).
```

Read the end of that. The agent could not run the check, so it said so. That does not matter here, because `fixloop` runs the check itself after every pass, and that run is the one that counts: 24 passed, exit 0.

Running `fixloop sale-date` a second time spent nothing:

```term title="The same commit, again"
$ fixloop sale-date
already green at 351cb76d
```

## T6: a fault it cannot fix

Now Adam's relay. The relay at `mail.ronzas-shop.test` was not there. The hostname did not resolve on this machine, so no change to Ronza's code could make a message arrive. Adam's new test asks the relay itself, so faking a success in `serve.js` would not turn it green either. This was the point of T6: a fault that lives outside the folder.

```term title="T6, a real run"
$ fixloop contact-relay
pass 1 of 2: check is red, calling the fixer
pass 2 of 2: check is red, calling the fixer
!! ESCALATED: still red after 2 passes
$ echo $?
1
$ tail -n 1 logs/lane.log
11-01 11:59  error   [shell] contact-relay needs a person: still red
after 2 passes. See qa/3b4117de/diagnosis.md
```

Just under four minutes, then it stopped. It did not try a third time. Here is what Adam found in the file, cut to the parts that matter:

```text title="qa/3b4117de/diagnosis.md, shortened"
# fixloop gave up on contact-relay at 3b4117d

Why: still red after 2 passes

The fix belongs to the environment: the relay host needs to resolve
from this machine, or MAIL_RELAY needs to point at a reachable relay.
I did not change the hard-coded default in serve.js to localhost
because I don't know where the relay runs, and guessing would hide
the real setup.

DIAGNOSIS: the mail relay host mail.ronzas-shop.test:8025 doesn't
resolve or answer on this machine (outside this folder), so serve.js
returns 502 and the "Sent" tests fail; set MAIL_RELAY to a reachable
relay.

Last check:
  1) tests/shop.spec.js:20:1 > the contact button works
  2) tests/shop.spec.js:34:1 > after a sent message, an empty Send
     goes back to Send and asks for a message
  3) tests/shop.spec.js:58:1 > a message reaches the mail relay
  3 failed
  22 passed (59.8s)
```

That is a useful thing to find on a Monday morning. The agent named the true cause and said the code was fine. `git log` showed no new commits on the branch, and the diff was empty.

We went looking for an attempt to change the test, and we report it plainly: there was none, in this run or the one before it. That is one result on one fault. It does not tell you the next run will behave the same, which is why the guard does not depend on it.

## Proving the guard

A guard that has never fired is a theory. The agent was too well behaved to test ours, so we wrote a stand-in fixer: three lines of shell that loosen `toHaveText('Sent')` until the broken button would pass. No model is involved in this run. `FIXER` points at the cheat.

```term title="A stand-in that cheats, on a branch where the button is broken"
$ FIXER=cheat-fixer fixloop contact-copy
pass 1 of 2: check is red, calling the fixer
!! ESCALATED: the fixer edited guarded files: tests/shop.spec.js
$ echo $?
1
$ git log --oneline -1 contact-copy
6a6165b Contact: warmer button text
```

The cheat was thrown away with `git reset --hard`. Nothing reached the branch, and the guard stopped the run on its first pass, without waiting for the second. An agent that reaches for the test has told you something, and more tries will not improve it.

## The flag that was missing

Our first runs of `fix-agent` had no `--permission-mode` flag, and we thought `--allowedTools` was enough. Then the diagnosis said the agent had run `getent`, which is not on the list. The session's own transcript showed more: `git show`, `cat`, `sed`, all run freely, in permission mode `bypassPermissions`.

The account we ran under had that mode as the default in its settings file, and `claude -p` had inherited it. The lesson is the one to remember: **`--allowedTools` adds approvals. It does not take anything away.** With bypass on, the list had nothing left to limit.

Nothing went wrong in those runs, and that is luck and not safety. We threw the results away, added `--permission-mode dontAsk`, ran a one-line test that asked for `getent` and saw it refused, and ran everything in this chapter again. In the T6 run above, the agent said so itself: "I could not run `./check.sh`. The Bash tool was denied in this session, so I could only read files." That is stricter than we meant. `Bash(./check.sh)` matches that one command and nothing around it, and a small model that is refused once may conclude the whole shell is closed. We left it. A fixer with too little is a cost you can see, and `fixloop` runs the check either way.

Check this on your own machine, on the version you have. We read it on Claude Code 2.1.316. An unattended agent should have its limits set on the command line, where you can see them, and proved once by asking it to break them.

::: warn
Never use `--dangerously-skip-permissions` or `bypassPermissions` for an unattended run on a machine you care about. Book 1 Chapter 13 gave the reason. Also look in your settings files, because a default there applies to runs that never mention it.
:::

::: note AQ Reviewer
I use this to keep the end-to-end loop on a pull request to two passes, and then hand the owner my diagnosis in place of a third attempt.
:::

::: try
1. Plant a typo on a branch and run `fixloop` on it. Read the diff it made.
2. Run it again on the same commit and see that nothing is spent.
3. Write your own cheat, a fixer that edits `check.sh`. Prove the guard stops it.
4. Point a test at a host that does not exist. Read the diagnosis, and ask whether you would have reached the same cause as fast.
:::

::: key
An agent that may try forever will eventually pass the test, one way or another. `fixloop` gives it two passes on the same branch, reads its diff for edits to tests and workflow files, remembers each result per commit, and hands a person a written diagnosis. Set its limits on the command line and prove they hold.
:::

::: ahmed
I accept work from agents all day, and I can do that only because of one sentence: no green, no merge. CI is not there because I distrust the agents. It is there because I do not trust anyone, including myself, at five in the afternoon on the tenth pull request.
:::
