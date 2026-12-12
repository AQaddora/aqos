%% track: dev
%% kicker: A weekend version
# Build a small one

You do not need six machines to use the ideas in this book. You need one computer, the terminal skills from Book 1, the Git habits from Book 2, and an AI coding tool that runs in a terminal. This chapter builds a miniature in five steps. Each step is one idea from the book, reduced to its smallest working form.

The commands below are ordinary shell and `tmux`. They are not AQOS's own scripts, which you do not have and do not need. They work on Linux and macOS. On Windows, use WSL as described in Book 1.

::: warn
Everything here gives an AI session the ability to act on your machine while you are not watching. Start in a folder that contains nothing precious, on a project that is under Git, with everything pushed. Read what the session did before you trust it.
:::

## Step 1: one session with a name

The foundation is a session that survives you closing the window, and that has a name other tools can use as an address.

```term title="your machine"
$ mkdir -p ~/mini/state ~/mini/logs
$ cd ~/projects/my-site
$ tmux new-session -d -s S-SITE
$ tmux send-keys -t =S-SITE: "claude" Enter
$ tmux ls
S-SITE: 1 windows (created Mon Oct  5 20:14:02 2026)
```

`-d` starts the session without attaching to it. `-s S-SITE` gives it a name. The `=` in front of the name asks for an exact match, the lesson from chapter 7. The colon after it tells `tmux` that the name is a session and that you mean its current window.

To look in on it, attach with `tmux attach -t =S-SITE`, and leave again with <kbd>Ctrl</kbd>+<kbd>B</kbd> then <kbd>D</kbd>. The session keeps running.

**The idea:** the name is the address (chapter 5).

## Step 2: one brief in a file

Do not type your instruction into the session. Write it in a file, and send the session one line pointing at the file.

```markdown title="~/mini/state/S-SITE-BRIEF.md"
# Brief: S-SITE

## What I want (my words)
The contact page looks broken on phones. I want it to look
right on a narrow screen without changing how it looks on a
laptop.

## What is already known
- The page is src/pages/contact.html
- The stylesheet is src/styles/site.css
- The site has no tests yet

## Hard rules
- Work on a new branch. Never commit to main.
- Do not touch any other page.
- If you need me: write ONE question in your status file
  and keep going on everything else.

## What I want back
- A branch pushed, and a pull request opened.
- ~/mini/state/S-SITE-STATUS.md kept up to date.
- One report line when you start and one when you finish
  (see below).
```

Then send the pointer:

```term title="your machine"
$ B=~/mini/state/S-SITE-BRIEF.md
$ tmux send-keys -t =S-SITE: -l "Read $B and begin."
$ tmux send-keys -t =S-SITE: Enter
```

Two details came straight from the fleet's scars. The `-l` sends the text literally, so no word in it is mistaken for a key. And Enter is sent as a **separate** command.

**The idea:** files over memory (chapter 9). If the session dies, the brief does not. A new session can be pointed at the same file.

## Step 3: one line of report

Give the session a way to say one sentence that lands in a shared log. This is the bus, in a few lines.

```bash title="~/mini/report"
#!/usr/bin/env bash
# usage: report <kind> "<one line>"
# never fails the caller, never blocks
kind="${1:-note}"; shift || true
who="shell"; [ -n "$TMUX" ] && who="$(tmux display-message -p '#S')"
printf '%s  %-6s  [%s] %s\n' "$(date -u +%m-%d\ %H:%M)" \
  "$kind" "$who" "$*" >> "$HOME/mini/logs/lane.log" 2>/dev/null
exit 0
```

```term title="your machine"
$ chmod +x ~/mini/report
$ ~/mini/report plan "starting on the contact page"
$ tail -n 3 ~/mini/logs/lane.log
10-05 20:31  plan    [shell] starting on the contact page
```

Notice what the script does not do. It never exits with an error, even if the log cannot be written. It stamps the session name itself, by asking `tmux`. Those are two of the four NEVERs from chapter 10.

Add one line to your brief so the session knows the tool exists: "Report with `~/mini/report <plan|result|error|note> "one line"` when you start, when you finish, and when something breaks."

Your lane reader is `tail`:

```term title="your machine"
$ tail -n 20 ~/mini/logs/lane.log
```

**The idea:** every session says one line; one place holds them all (chapter 10).

## Step 4: one check after sending

In step 2 you sent a message and assumed it was submitted. Now verify, the way `aqos-steer` does, in its simplest form: look at the screen.

```bash title="~/mini/steer"
#!/usr/bin/env bash
# usage: steer <session> "<message>"
# exit 0 = the screen moved after Enter, exit 3 = nothing happened
s="$1"; msg="$2"
tmux has-session -t "=$s" 2>/dev/null || {
  echo "SEND FAILED: no tmux session '$s'"; tmux ls; exit 1; }
tmux send-keys -t "=$s:" -l "$msg" || exit 1
sleep 1
before="$(tmux capture-pane -p -t "=$s:")"
tmux send-keys -t "=$s:" Enter
sleep 3
after="$(tmux capture-pane -p -t "=$s:")"
if [ "$before" = "$after" ]; then
  echo "still pending: Enter changed nothing"; exit 3
fi
echo "submitted"; exit 0
```

This is deliberately crude: it takes a picture of the screen before pressing Enter and another three seconds after, and if the two are identical, nothing happened. The real tool recognises the prompt, strips dim suggestion text, knows about the non-breaking space, and retries with different keys. But even this version catches the commonest failure: you typed, and it is still sitting there.

**The idea:** "sent" is not "received" (chapter 8).

## Step 5: one watcher on a timer

Finally, a night guard with a single item on his checklist: is the session idle for a long time?

```bash title="~/mini/watch"
#!/usr/bin/env bash
# flags sessions with no activity for more than 2 hours
now=$(date +%s)
tmux list-sessions -F '#{session_name} #{session_activity}' \
  2>/dev/null | while read -r name last; do
  idle=$(( (now - last) / 60 ))
  if [ "$idle" -gt 120 ]; then
    "$HOME/mini/report" note "$name idle for ${idle}m: look"
  fi
done
```

Schedule it with `cron`, as Book 1 showed, with a lock so that two runs never overlap:

```text title="crontab -e"
*/10 * * * * flock -n /tmp/mini-watch.lock $HOME/mini/watch
```

::: os
`flock` is standard on Linux. macOS does not ship it; install it with `brew install flock`, or drop the lock for a script this small.
:::

The watcher does not fix anything. It only writes a line in the lane. That is the right first version. A watchdog that presses keys is a serious tool, and chapter 18 showed how the early ones went wrong.

**The idea:** quiet failure needs a watcher (chapter 18).

## What you have now

```flow dir=v caption="The miniature"
A named session | `tmux new-session -d -s S-SITE`
A brief in a file | `~/mini/state/S-SITE-BRIEF.md`
A verified send | `~/mini/steer S-SITE "..."`
A lane | `~/mini/report` writes, `tail` reads
A watcher | `~/mini/watch` on cron, with a lock
```

It is about forty lines of shell. It has the same skeleton as the system in this book.

## Step 6 is not a tool

Use the miniature for a week. Something will go wrong. A session will do the wrong thing, or go quiet, or tell you it finished when it did not.

When that happens, do not just fix it. Open a file, and write three lines:

```markdown title="~/mini/RULES.md"
## 2026-10-12: the session said "done" but never pushed
Rule: a result line must include the PR link.
Why: "done" is a claim. A link is evidence.
```

Then add the rule to your brief template, so every future session reads it.

That is step 6, and it is the one that turns forty lines of shell into a system. Everything else in this book was built by repeating it.

## What to add next, and what not to copy

If the miniature earns its place, here is a sensible order for growing it.

| When this happens | Add this |
|---|---|
| You run two sessions on one project | A lead session whose brief is "you do not do the work; you split it and track it" |
| You repeat an instruction for the third time | A memory file with the rule and its Why |
| A session waits on you for a day | A file of open questions, each with options and one recommendation |
| You are tired of deploying by hand | A poller that deploys a green commit and checks the live site |
| You have a second machine | A box name file, and a report that stamps it |

And three things **not** to copy.

**Do not copy the size.** AQOS has around sixty scheduled jobs because it had around sixty problems. You have five. Tools written for problems you do not have become problems.

**Do not start with autonomy.** Every permission the fleet's agents have, such as deploying without approval, was granted after a period of doing it with approval, and written down with its limits. Start with a session that opens pull requests you read.

**Do not copy the tools without the rule.** A watchdog is only safe because of the sentence at its top: it never invents an instruction. The sentence is the valuable part.

::: key
A named session, a brief in a file, a verified send, a one-line report and a watcher on a timer: forty lines of shell give you the skeleton of AQOS. The sixth step is a habit: when something breaks, write the date, the rule and the reason where the next session will read it.
:::

::: ahmed
Do not build my system. Build yours, one scar at a time. Start with one session and one file. The day it fails you, write down why. Then you have started.
:::
