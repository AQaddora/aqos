%% track: devops
%% kicker: Because a pull request exists
# The QA runner

Adam went to a wedding in Nablus for the weekend. He pushed two branches on the Friday and forgot to run `qa-shots` on either.

On Sunday Ronza opened the pull requests and found nothing on them. No pictures, no verdict. The work was done, and nobody had looked at it, because the looking still depended on Adam remembering.

Book 3 opened its last chapter with the same problem: a good check that protected nothing, because it needed a tired person on a Thursday. The check is now far better than that one, and the problem is the same. So the last piece of QA is a small program whose whole job is to notice.

The promise of this chapter: checks happen because a pull request exists.

## One tick

Book 5 describes this loop in the QA harness, and the note is the same as in Chapter 16: this is the design as documented, on a box that could not be observed (Chapter 13).

```flow dir=v caption="One tick, as Book 5 documents it"
List | All open pull requests.
Filter | Keep those whose latest commit changed, or whose last verdict was not PASS or SKIP.
Order | Least recently tested first.
Test one | Run QA on the first one. Stop.
```

One pull request per tick. The design note gives the reason: "Attention cycles across all PRs instead of re-burning the box on unchanged ones."

Think of a doctor on a ward round. She does not stay at the first bed until that patient is well. She sees each one, in turn, and the one she saw longest ago is next.

Book 5 adds two rules from other tools.

**A failed fetch is never "clean".** If the harness cannot reach GitHub to list pull requests, it does not record "nothing to do". It records a unique failure marker with the time in its name. A quiet "all clear" caused by a network error is the false calm the fleet has been bitten by.

**Seen before run.** `fleet-ci-watch`, the CI watcher from Chapter 14 of Book 5, marks a commit as seen before it starts, "so a crash cannot turn into a loop". On the day Book 5 was researched, one repository was wired to that watcher. The others were run by hand.

## The script

```bash title="bin/qa-watch"
#!/bin/bash
# qa-watch: one tick. List, filter, order, test one, stop.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
SEEN=$LOOP/qa/seen
MAX_TRIES=3
mkdir -p "$SEEN"

list_prs() {  # prints one "<pr> <branch> <sha>" per open pull request
  if [ "${QA_SOURCE:-github}" = bare ]; then
    git -C "$SHOP" ls-remote origin 'refs/heads/pr/*' | awk '{
      b = $2; sub("refs/heads/", "", b); n = b; sub("pr/", "", n)
      print n, b, $1 }'
  else
    cd "$SHOP" && gh pr list --state open --limit 100 \
      --json number,headRefName,headRefOid,isDraft --jq \
      '.[] | select(.isDraft | not)
       | "\(.number) \(.headRefName) \(.headRefOid)"'
  fi
}

# A failed list is a failure. It is never "nothing to do".
if ! PRS=$(list_prs); then
  MARK=$LOOP/qa/FAILED-LIST-$(date -u +%Y%m%dT%H%M%SZ)
  touch "$MARK"
  report error "qa-watch could not list pull requests: $(basename "$MARK")"
  exit 0
fi

NEXT=$(echo "$PRS" | while read -r pr branch sha; do
  [ -n "$pr" ] || continue
  VERDICT=$(cat "$LOOP/qa/$sha/verdict" 2>/dev/null)
  case $VERDICT in
    PASS|SKIP) [ -f "$LOOP/qa/$sha/posted" ] && continue ;;
  esac
  TRIES=$(cat "$SEEN/$sha" 2>/dev/null | wc -l)
  [ "$TRIES" -ge "$MAX_TRIES" ] && continue
  LAST=$(stat -c %Y "$SEEN/pr-$pr" 2>/dev/null || echo 0)
  echo "$LAST $pr $branch $sha"
done | sort -n | head -n 1)

[ -n "$NEXT" ] || exit 0
read -r _ PR BRANCH SHA <<< "$NEXT"

# Seen before run, so a crash cannot turn into a loop.
date -u +%FT%TZ >> "$SEEN/$SHA"
touch "$SEEN/pr-$PR"

report note "qa-watch: PR $PR ${SHA:0:8}, try $(wc -l < "$SEEN/$SHA")"
"$LOOP/bin/qa-shots" "$BRANCH" > /dev/null 2>&1
if "$LOOP/bin/qa-post" "$PR"; then
  touch "$LOOP/qa/$SHA/posted"
else
  report error "qa-watch: PR $PR ${SHA:0:8} tested but not posted"
fi
exit 0
```

Each rule from Book 5 is a few lines here. `sort -n | head -n 1` is "least recently tested first, test one". The `date` line runs before `qa-shots`, so if the run dies, the commit has still been counted.

`MAX_TRIES` is ours, and Book 5 does not document it. The harness keeps coming back to anything without a PASS or SKIP. On Adam's small server, a commit that fails every time would then take a turn forever. Three tries, then it waits for a new commit. Chapter 14 taught you this shape: a loop needs a number outside itself.

A commit with a settled verdict that never reached the page is still picked up, because the filter asks about `posted`. Tested and not posted is not finished.

## The run, and what stood in

::: warn Not run against GitHub
There was no real pull request for this draft. The `gh pr list` branch of `list_prs` above comes from the `gh` manual, and it has not been run. `QA_SOURCE=bare` lists branches named `pr/<number>` from the bare repository in its place, and `qa-post` used the stand-in from Chapter 18. Drafts cannot be filtered in that mode, because a branch has no such thing. The tick's logic is real. Its contact with GitHub is unproven.
:::

We never installed a crontab on this box, and the lab rules forbid it. So we ran ticks by hand in a bounded loop, under `flock -n`, with four "pull requests" open: T7's banner (12), the phone price (21), the blank page (22) and the README change (23).

```term title="Eight ticks, by hand"
$ export GH=fake-gh QA_SOURCE=bare
$ for i in 1 2 3 4 5 6 7 8; do
>   flock -n qa/tick.lock bin/qa-watch
> done
```

```text title="logs/lane.log"
12:24  note    qa-watch: PR 12 460c6e9a, try 1
12:26  note    qa-watch: PR 21 3058c251, try 1
12:27  result  PR 21: PASS, posted for 3058c251
12:27  note    qa-watch: PR 22 ae821a01, try 1
12:33  note    qa-watch: PR 23 4e1749e3, try 1
12:33  result  PR 23: SKIP, no page touched
12:33  note    qa-watch: PR 22 ae821a01, try 2
12:39  result  PR 22: FAIL, posted for ae821a01
12:39  note    qa-watch: PR 22 ae821a01, try 3
```

Read it as a ward round. Each pull request got one turn. Only then did the failing one come back, because the only thing left unsettled was PR 22. After its third try it dropped out, and ticks 7 and 8 did nothing and wrote nothing. A quiet tick is a good tick, and it costs almost nothing, so you can run them often.

Three result lines are missing, and that is `report` keeping Chapter 7's fourth rule. We had posted PR 12 and PR 22 by hand minutes earlier, and the same line within ten minutes is dropped. The statuses and the comment still went out each time. The lane stayed short, which is the trade that rule makes.

That log shows the fixed script. The first run of this loop looked worse: PRs 12, 21 and 22 all came back ERROR, which was the `kill` race from Chapter 17. It shook out two more bugs. `qa-post` stopped with `nothing to commit` when the same pictures were pushed a second time, and the comment went up once per try until we added `--edit-last`. Book 5 calls `fleet-ci` "grown, not designed", with six backups named for six fixes. Small tools really do grow this way.

Now the two failures that matter. First, two ticks at once:

```term title="A slow tick holds the lock"
$ flock -n qa/tick.lock sleep 5 &
$ flock -n qa/tick.lock bin/qa-watch
$ echo $?
1
```

The second tick did not wait and did not run. It left. That is what `-n` means, and it gives you Book 5's rule for free: one heavy run on a box at a time.

Second, a list that fails. We moved the bare repository aside for one tick, so the listing could not reach it.

```term title="A failed list"
$ flock -n qa/tick.lock bin/qa-watch
$ echo $?
0
$ ls qa | grep FAILED
FAILED-LIST-20261101T124551Z
$ tail -n 1 logs/lane.log
12:45  error   qa-watch could not list pull requests:
FAILED-LIST-20261101T124551Z
```

The tick exits 0, because the watcher itself did its job. The marker and the `error` line are how the failure is told. What it must never do is say nothing, and a tick with an empty list and a tick with a broken list look identical unless you make them differ.

## Where it runs

A tick is heavy for a few minutes. So on Adam's server it runs like this. **We did not create this user or install this line here.** Print it, read it, and do it on your own box.

```term title="On your own server, not run for this book"
$ sudo useradd --create-home qa
$ sudo -u qa crontab -e
```

```text title="The crontab line, for the qa user"
*/5 * * * * flock -n /home/qa/loop/qa/tick.lock /home/qa/loop/bin/qa-watch >> /home/qa/loop/logs/qa-watch.log 2>&1
```

Book 1 Chapter 19 has what cron needs: absolute paths and a log. Book 5 Chapter 13 gives the reason for the separate user. CI on the fleet runs as a dedicated CI user, apart from the user that runs agent sessions. And Book 5 keeps tests on their own box, because a full suite can take every core, and that would slow everything else on the machine.

The user is there because a pull request is code that this machine will run. Treat that seriously.

- Private repositories only, with people you trust. Book 2 Chapter 17 said why: on a public repository, a stranger's pull request runs on your server.
- No secrets in the tests. Book 5's `fleet-ci` resolves every secret to empty, so no pull request can read a credential.
- No keys on that user beyond what it needs to fetch and post.

That last rule has a hole in our version, and we should show it. `qa-post` needs a token to post, and `qa-shots` runs the branch's code as the same user, so a hostile branch could read that token. On Ronza's small private repository, with two trusted people, we accept that. For anything larger, split the poster and the tester into two users. We have not built that.

## Why cron and not an Actions runner?

Book 2 Chapter 17 taught self-hosted runners, so why not one of those?

Book 5 Chapter 14 is the answer. When Actions was locked on 4 October, the fleet's self-hosted runners were installed and working, and they sat idle. "The lock is on the account, not on minutes." A runner waits for GitHub to hand it a job, so if GitHub will not start jobs, your own machine has nothing to do. A cron job needs only three things from GitHub: read the list, push, and post a status. That is a smaller thing to depend on, and it fails in a way you can see.

Cron has costs. You get no run history page and no matrix, and nobody else maintains it. For one shop and one server that is a fair trade.

::: try
1. Open three branches and run ticks by hand. Write down who was tested in what order, before you read the log.
2. Break the listing on purpose. Confirm you get a marker and an `error` line.
3. Kill a tick by its PID while `qa-shots` is running. Run another. The commit should not start from zero, and it should stop after three tries.
:::

::: key
`qa-watch` is one tick: list open pull requests, keep the unsettled ones, take the least recently tested, mark it seen, test it, post it, stop. `flock -n` keeps one run on the box. A failed list leaves a marker and is never "nothing to do". Run it from cron as a dedicated user with no secrets in reach of the tests.
:::

::: ahmed
Everything I run today, machines that build and test and deploy while I sleep, grew out of small scripts with these habits. Automation is not about being clever. It is about being the kind of careful that still works when you are not in the room.
:::
