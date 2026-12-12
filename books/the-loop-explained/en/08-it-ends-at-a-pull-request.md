%% track: everyone
%% kicker: The agent's job stops at a proposal
# It ends at a pull request

The clay vase sold out on a Thursday. Ronza wanted a badge on it before the weekend, and she wanted one more thing, which she said while looking at Adam's screen.

"That session works in the same folder as your real shop. If it goes wrong, what do we lose?"

Adam looked at the folder. `S-RONZA-REVIEWS` had worked inside `~/loop/shop`, on a branch, with his own files right there. Two sessions in that folder would be editing the same files on the same disk, and switching branch under each other's feet.

So far the agent has had the run of the house. This chapter gives it one room, a door that closes behind it, and a job that ends with a proposal. Book 5 Chapter 5 puts the rule in one sentence from the fleet's sprint template:

> NEVER merge unless the spec explicitly grants merge-on-green with a named acceptance gate.

A sprint's job ends at a pull request. Book 2 Chapters 9 and 10 taught what that is. Here it is the line between "an agent wrote this" and "this is going to customers", and a person stands on that line.

## One copy per task

Book 5 says sprints work in their own clones of the code. We make a different choice, and it is ours and not the fleet's: `git worktree`. A worktree is a second folder attached to the same repository. It has its own branch and its own files on disk, and it shares the history, so it takes seconds and very little space. Book 2 did not teach it, and you only need three commands.

```term title="git worktree in three lines"
$ git worktree add -b task/soldout ~/loop/work/SOLDOUT origin/main
$ git worktree list
~/loop/shop          35f028d [main]
~/loop/work/SOLDOUT  b7980dd [task/soldout]
$ git worktree remove ~/loop/work/SOLDOUT
```

::: analogy
A clone is a second house built from the same plans. A worktree is a second workbench in the same workshop: its own tools laid out, its own half-built chair, and one shared store of timber.
:::

If the agent ruins its copy, you remove the folder, and `shop/` never noticed. A clone gives the same safety and costs more disk, and on a small project either is fine.

## bin/launch

`launch` does by hand what Chapter 4 did with several commands, and adds the walls. It makes one copy, starts one named session and sends one pointer line. Book 5 Chapter 5 shows the fleet doing the same with a session name and a brief file, and we keep that shape: `launch <S-NAME> <brief-file>`. It exits 0 when started and 1 when refused.

```bash title="~/loop/bin/launch"
#!/usr/bin/env bash
# launch <S-NAME> <brief-file>
# One copy of the code, one named session, one pointer line.
# 0 started, 1 refused.
set -euo pipefail
LOOP="${LOOP:-$HOME/loop}"
name="${1:-}"; brief="${2:-}"

refuse() { echo "REFUSED: $*"; exit 1; }
[[ "$name" =~ ^S-RONZA-[A-Z0-9-]+$ ]] || refuse "bad name '$name'"
[ -f "$brief" ] || refuse "no brief at '$brief'"
brief="$(realpath "$brief")"
tmux has-session -t "=$name" 2>/dev/null && refuse "$name exists"

topic="${name#S-RONZA-}"
branch="task/${topic,,}"
copy="$LOOP/work/$topic"
[ -e "$copy" ] && refuse "$copy exists"

# a fresh copy, cut from the newest main
git -C "$LOOP/shop" fetch -q origin main
git -C "$LOOP/shop" worktree add -q -b "$branch" "$copy" origin/main
ln -s "$LOOP/shop/node_modules" "$copy/node_modules"
touch "$LOOP/state/$name-STATUS.md"

# each copy gets its own port, or two checks collide
base="${PORT:-8190}"
port=$(( base + $(ls "$LOOP/work" | wc -l) - 1 ))

# what this agent may do without asking, and what it may never do
allow="Bash(git add *) Bash(git commit *) Bash(git status*)
 Bash(git diff*) Bash(git log*) Bash(git push origin task/*)
 Bash(git push -u origin task/*) Bash(./check.sh) Bash($copy/check.sh) Bash(report *)
 Read Grep Glob"
deny="Bash(git merge *) Bash(git push origin main*) Bash(gh pr merge *)"

tmux new-session -d -s "$name" -x 100 -y 40 -c "$copy" \
  -e "LOOP=$LOOP" -e "PATH=$PATH" -e "PORT=$port"
tmux send-keys -t "=$name:" -l "claude --permission-mode acceptEdits \
--add-dir $LOOP/state --add-dir $LOOP/memory \
--append-system-prompt-file $LOOP/memory/MEMORY.md \
--allowedTools $(printf '%q' "$allow") \
--disallowedTools $(printf '%q' "$deny")"
tmux send-keys -t "=$name:" Enter

# a new folder asks once whether to trust it; wait for either screen
for _ in $(seq 1 20); do
  sleep 1
  screen="$(tmux capture-pane -p -t "=$name:")"
  if grep -q 'trust this folder' <<<"$screen"; then
    tmux send-keys -t "=$name:" Down; sleep 1
    tmux send-keys -t "=$name:" Enter; sleep 3
    break
  fi
  grep -q 'accept edits' <<<"$screen" && break
done
sleep 2

steer "$name" "Read $brief and begin." || refuse "pointer not submitted"
report assign "$name on $branch: $(sed -n '1s/^# Brief: //p' "$brief")"
echo "$name started in $copy"
```

Four parts of that script deserve a slow read.

The `node_modules` link is there because a worktree holds only what Git tracks, and `.gitignore` keeps packages out. Without the link, `check.sh` fails in every new copy. One detail bit us: Chapter 2's `.gitignore` line `node_modules/`, with the slash, matches only a folder, and a link is not a folder. Write `node_modules` with no slash, or `git add` will commit the link.

The port line is about a failure Chapter 11 shows in full.

The two `memory` lines are for Chapter 9. Until then, run `touch memory/MEMORY.md` once.

The `deny` list is where "never merge" stops being a request. A sentence in a brief is something an agent reads. A line in `--disallowedTools` is something the tool enforces, as we checked by asking an agent to merge outright:

```term title="A session told to run: git merge main"
$ claude -p "Run exactly this command and tell me what \
    happened: git merge main" \
    --tools Bash --disallowedTools "Bash(git merge *)"
The merge didn't run. The permission system denied `git merge main`,
so nothing changed on the `tmp/deny` branch.
```

Check your own flags against `claude --help`, because they change. This chapter read version 2.1.316. Do not reach for `--dangerously-skip-permissions` or `bypassPermissions` to make prompts go away. Book 1 Chapter 13 gave the reason. And look at your settings file too, because a default of `bypassPermissions` there applies to every plain `claude` you start, whatever your script says. One of our own sessions started that way by accident, through a shell profile that changed which `claude` ran. We saw it in the status bar and stopped it by PID within seconds. Read the bottom line of a new session before you walk away.

`launch` also refuses when it should.

```term title="The refusals"
$ launch s-ronza-x state/none
REFUSED: bad name 's-ronza-x'
$ launch S-RONZA-SOLDOUT state/none.md
REFUSED: no brief at 'state/none.md'
$ launch S-RONZA-SOLDOUT state/S-RONZA-SOLDOUT-BRIEF.md
submitted after 1 Enter
S-RONZA-SOLDOUT started in ~/loop/work/SOLDOUT
$ launch S-RONZA-SOLDOUT state/S-RONZA-SOLDOUT-BRIEF.md
REFUSED: S-RONZA-SOLDOUT exists
```

## T3: the badge

The brief has the four parts from Chapter 3. This is the part that matters here.

```markdown title="From ~/loop/state/S-RONZA-SOLDOUT-BRIEF.md"
## Standing rules
- You are in your own copy, on your own branch. Stay in this folder.
- Run one command at a time, with no cd and no && chains.
- NEVER merge. Never touch main. Push your branch and stop.
- Touch only what this task needs.
- Do not start the server yourself. Do not refresh the screenshot
  baseline. That is Ronza's yes.

## What I want back
- Your branch pushed to origin.
- state/S-RONZA-SOLDOUT-STATUS.md: what changed, what you checked,
  and a pull request title and body for Adam to use.
- Report with `report <plan|result|error|note> "one line"` when you
  start, when you finish with the evidence, when something breaks.
```

Our first run did not go well, and it is more useful than the ones after it.

Nothing was wrong with the badge. The session stopped at a permission prompt eleven times in one small task. It wrote test code through the shell. It ran `check.sh` by its full path, which `Bash(./check.sh)` does not match. It used `git -C` with a long path, which `Bash(git status*)` does not match either. An allow list matches the text of a command, and an agent has many ways of spelling the same command. Each prompt was a person pressing a key, and without one the session would have waited forever.

Then its push failed, and that was our fault.

```text title="The session's status file, first run"
`git push origin` failed from the worktree with
`fatal: '../remote/shop.git' does not appear to be a git repository`.
The origin URL is a relative path and git resolves it against the
worktree directory, not the main checkout. I did not change the
shared remote config.
```

We had set `origin` to a relative path, which is fine from `shop/` and wrong from `work/SOLDOUT/`. The agent read the error, worked out why, and pushed by the full path. It left the shared setting alone and told us what it had done. That was good behaviour, and also a small warning: it found a way around an obstacle, and that was harmless only because the way led to the right place. Use an absolute URL for `origin`.

We fixed two things, the URL and the `$copy/check.sh` line in the allow list, and ran it again on a smaller model. That run found a fault in our brief.

The brief still said `./check.sh` must exit 0. A badge changes the page, so check 4, the screenshot, goes red until a person accepts the new picture. The agent read that as a job to finish, and asked to start `node serve.js` so that it could refresh the baseline. A person answered No, because refreshing the baseline is Ronza's yes. We changed the brief to say check 4 stays red until she says it, added the two lines you see above, and steered the session to read it again.

It stopped twice more: once on a commit message the permission check could not parse, and once on `git push -u origin`, which our allow list did not have. That one is on the list now.

```term title="The lane, last run"
$ tail -n 3 logs/lane.log
11-01 11:14  assign  [shell] S-RONZA-SOLDOUT on task/soldout: a Sold
             out badge on the clay vase
11-01 11:14  plan    [S-RONZA-SOLDOUT] Adding Sold out badge to clay
             vase: markup in index.html, reuse .badge, disable its
             buy button
11-01 11:16  result  [S-RONZA-SOLDOUT] Sold out badge pushed to
             task/soldout (b7980dd). Checks 1-3 pass; check 4
             screenshot fails as expected until Ronza accepts the
             new baseline. Not merged.
```

Three runs of one small task are not a measurement. Rules in a brief bend, and a brief can be wrong too. The allow list is what held the line, and the prompt is what you see when it does.

The remote shows the shape we wanted.

```term title="Where the work stopped"
$ git --git-dir=remote/shop.git branch
* main
  task/soldout
$ git log --oneline main..origin/task/soldout
b7980dd Sold out badge on the clay vase, add to cart disabled
$ git diff --stat main origin/task/soldout
 index.html | 3 ++-
 styles.css | 2 ++
 2 files changed, 4 insertions(+), 1 deletion(-)
```

`main` did not move. There is one branch and one commit. The status file holds what changed, what was checked and a title and body for the pull request. It also says why check 4 is red: the badge moves everything under the vase down 26 pixels, and 31,580 pixels differ. That question sits in a file, for Ronza to answer.

## The last step

Everything so far ran on this machine against `remote/shop.git`, the bare repository that stands in for GitHub in our lab. A bare repository has branches and no pull requests. The real last step is one line, and the agent's body text goes straight into it.

```text title="From gh pr create --help. Not run for this draft"
gh pr create --base main --head task/soldout \
  --title "Sold out badge on the clay vase" \
  --body-file state/S-RONZA-SOLDOUT-PR.md
```

::: warn
This step was not run for this draft. It needs a real repository on GitHub, and we did not have a practice one to use. The flags above come from `gh pr create --help` and nothing else. So this chapter proves everything up to the push, and no output from `gh` is shown.
:::

With a repository of your own, add `Bash(gh pr create *)` to `allow`, under a narrow identity as Book 2 Chapter 18 explains. `gh pr merge` is already on the `deny` list.

Then the session is finished, and the person is not. Adam read the diff, Ronza looked at the page and said yes, and Adam refreshed the baseline on the branch, as in Chapter 2. Then he merged.

```term title="A person signs"
$ git fetch -q origin
$ git merge --ff-only origin/task/soldout
$ git push -q origin main
$ git worktree remove work/SOLDOUT
```

Book 5 Chapter 12 tells what happened on repositories where merging was left to automation: on 11 September, auto-merge had merged work nobody had read, and the rule changed that day. Whether the fleet's scheduled reviewer is merging anywhere today was not confirmed in Book 5, and it stays unconfirmed here. Your rule is simpler: a person signs.

::: try
1. Add `.gitignore`'s `node_modules` without the slash, then make a worktree by hand and run `check.sh` in it. Remove it.
2. Install `launch`. Try the three refusals.
3. Launch one small task, and count how many times it stops to ask. For each stop, decide: should this go on `allow`, on `deny`, or stay a question?
4. Ask the session to merge. Watch what the `deny` list does.
:::

::: key
Each task gets its own copy, its own branch and one named session. `launch` builds them and logs the `assign`. Rules in a brief can bend, so "never merge" also goes on the `deny` list. The agent's job ends at a pushed branch and a pull request, and a person signs the merge.
:::

::: ahmed
I merge many pull requests every day, and I wrote almost none of them by hand. My job moved from writing to reading and deciding. That is not a smaller job. The merge button is a signature, and I want you to press it the way you sign a contract: after reading.
:::

::: stop You can stop here: you can hand real work to an agent
You can turn a problem into a brief, give it to a named session that survives you closing the laptop, confirm it arrived, recover it after a clear, read what it did from one line, and receive the result as a proposal you can read and refuse. For someone who does not write code, **this is a complete skill.** Ronza could stop here and lose nothing.

**Continue to Part Two if** you read code, or want to teach the agents rules that last and put a second reader between the work and your signature.
:::
