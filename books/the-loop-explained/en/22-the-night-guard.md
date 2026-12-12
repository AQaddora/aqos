%% track: devops
%% kicker: One watcher, one safe action
# The night guard

Adam looked at his phone on Tuesday morning and the lane had stopped at 23:40 the night before. Nothing red. No error. Just nothing.

He opened the session. There, in the input box, sat the line his own script had typed at 23:40, complete and correct and never submitted. The agent had been waiting nine hours for an Enter that was never pressed.

Chapter 5 built `steer` to catch this at send time. But a script can die between the typing and the check, a person can walk away mid-sentence, and a session can go quiet for reasons no sender saw. Book 5 says it plainly: from the outside, stuck and idle are the same picture.

So the loop needs someone walking the building at night.

::: analogy
A night guard walks with a checklist. Is every door answering? Is anyone standing at a door holding a note nobody took? Is the storeroom full? He may relight a lamp that went out. He may not throw away anything he is not sure is rubbish. And he may never demolish a room. That is Book 5's picture, and our guard has the same job description at a smaller size.
:::

## Facts are free

The first design choice is what the guard is made of. Book 5 tells of an earlier design that woke agents every hour to look around. On 3 August it drained tokens for nothing, and the rule that came out of it is worth keeping:

> Facts are free; agents are spent only when there is something to decide.

So `bin/guard` is shell. It makes no model calls. You can run it all night on an account with no allowance left.

The second choice is how much power it has. A watchdog that can press keys can do real harm, and Book 5 has two scars to prove it.

::: story The suggestion that almost shipped
When its input box is empty, Claude Code shows a dim, grey suggestion for what you might type next. An early fleet watchdog treated any text after the prompt symbol as pending and pressed Enter on it. A suggestion can be anything, for example "merge ... then deploy prod". Another early version matched the echo of a message already sent, concluded it was still pending, and typed `/clear` into the control session again, every eight minutes. It was wiping the lead session's memory on a timer.
:::

The watchdog's header now carries its limit: "It only ever re-sends text the pane already held. It never invents an instruction." If the pending text has several lines, it leaves it for a human, because a person may have been in the middle of writing it.

Those are our limits too. So first we looked at what a real pane holds.

## Reading the box

We started real Claude Code sessions on version 2.1.316 in a private `tmux` server and looked at the raw bytes with `capture-pane -e`, which keeps the colour codes, piped through `cat -v` so the invisible parts show. Here is an empty box, as a person would read it and then as it really is.

```term title="An empty box, nothing typed, trimmed to the one line"
$ tmux capture-pane -p -t =S-RONZA-QUIET:
> Try "fix lint errors"
$ tmux capture-pane -e -p -t =S-RONZA-QUIET: | cat -v
^[[39mM-bM-^]M-/M-BM- ^[[2mTry "fix lint errors"^[[0m
```

Nobody typed "fix lint errors". The first line is exactly the trap from Book 5: plain text after the prompt sign. (Our listing shows the prompt sign as `>` to stay inside this book's character set. It is really a heavy chevron, U+276F.) The second line tells the truth in three small pieces.

`M-bM-^]M-/` is the prompt sign. `M-BM-` plus the space after it is a non-breaking space, the same detail Chapter 5 met. `^[[2m` means dim. Text that is dim is the program talking, and nobody meant it. Now the same box with real text waiting, and then the echo of a message that was already sent:

```term title="Text waiting, then an old message on the screen"
# text waiting in the box
^[[39mM-bM-^]M-/M-BM- Reply with the one word: received
# the same words later, as history above the box
^[[38;5;246m^[[48;5;237mM-bM-^]M-/ ^[[38;5;231mReply with the one wo
```

No dim code on the first, so it is real. The second looks like the same line to your eye, but it has an ordinary space where the box has a non-breaking one. Matching the prompt sign followed by that exact space rules out both of Book 5's scars at once.

One more thing turned up here, the hard way. Our first three sessions opened on the folder trust question, where the marker sits on `No, exit`. We pressed Enter, and all three sessions quit. A guard that presses Enter on anything with the prompt sign in front of it would have done the same at three in the morning.

All of this is what version 2.1.316 printed. The next version may draw its box differently, and the guard will then see nothing pending and press nothing. That is the failure you want: it goes quiet and does no harm. Check your own version with the same two commands.

## The guard

```bash title="bin/guard"
#!/usr/bin/env bash
# guard: one sweep of the sessions. Shell only, no model calls.
# It may repeat what a pane already held. It never invents an
# instruction, and it never kills a session.
set -u
LOOP="${LOOP:-$HOME/loop}"
MARKS="$LOOP/state/guard"; mkdir -p "$MARKS"
IDLE_MIN="${IDLE_MIN:-120}"; DISK_MAX="${DISK_MAX:-85}"
BOX=$'\xe2\x9d\xaf\xc2\xa0'   # the prompt sign, a non-breaking space

# What sits in the real input box, with dim text removed first.
held() {
  tmux capture-pane -e -p -t "=$1:" |
    sed -E 's/\x1b\[2m[^\x1b]*//g; s/\x1b\[[0-9;]*m//g' |
    LC_ALL=C awk -v box="$BOX" '
      index($0, box) == 1 { on = 1
        print substr($0, length(box) + 1); next }
      /^\xe2\x94\x80/ { on = 0 }
      on { print }'
}

# One note per event, until the event clears.
once() {
  [ -e "$MARKS/$1" ] && return
  : > "$MARKS/$1"
  report note "$2"
}

now=$(date +%s)
tmux list-sessions -F '#{session_name} #{session_activity}' \
  2>/dev/null | while read -r s last; do
  case "$s" in S-*|M-*) ;; *) continue ;; esac

  idle=$(( (now - last) / 60 ))
  if [ "$idle" -ge "$IDLE_MIN" ]; then
    once "$s.idle" "$s idle for ${idle}m: look"
  else
    rm -f "$MARKS/$s.idle"
  fi

  tmux capture-pane -p -t "=$s:" | grep -q 'esc to interrupt' &&
    continue                       # busy, leave it alone
  text="$(held "$s")"
  if [ -z "$text" ]; then
    rm -f "$MARKS/$s.held" "$MARKS/$s.draft"
    continue
  fi
  if [ "$(printf '%s\n' "$text" | wc -l)" -gt 1 ]; then
    once "$s.draft" "$s holds a draft of several lines: left alone"
    continue
  fi
  if [ "$(cat "$MARKS/$s.held" 2>/dev/null)" != "$text" ]; then
    printf '%s' "$text" > "$MARKS/$s.held"
    report note "$s holds unsent text, watching one more tick"
    continue
  fi
  tmux send-keys -t "=$s:" Enter
  sleep 3
  rm -f "$MARKS/$s.held"
  if [ "$(held "$s")" = "$text" ]; then
    report error "$s: Enter changed nothing, needs a person"
  else
    report note "$s: pressed Enter on text it already held"
  fi
done

use=$(df --output=pcent "$LOOP" | tr -dc 0-9)
if [ "$use" -ge "$DISK_MAX" ]; then
  once disk "disk ${use}% full: look before the next run"
else
  rm -f "$MARKS/disk"
fi
exit 0
```

`held` removes dim text first, then accepts only a line that starts with the exact box marker. The rule line under the box ends the input, so a second line of text counts as a second line.

Text is acted on only when two ticks in a row see the same words. On the first sight it writes a note and waits. A person typing right now would change the text between ticks, or finish and press Enter, and either way the guard does nothing. The two ticks are our addition. The fleet's watchdog re-sends the text and then presses Enter. Ours is still in the box, so Enter alone is enough.

Several lines means hands off. A long single line that wraps in the pane also looks like several lines, and the guard leaves that alone as well.

After pressing Enter it looks again. If the words are still there it says so as an `error`, since a fix it cannot confirm is not a fix.

`once` keeps a mark file per event, and the mark goes away when the event clears. Book 5 Chapter 20 has the story behind this: a warning sent to Ahmed's chat every six hours, after the problem it described was fixed. The rule that came out of it was to re-check that a warning is still true before sending it. Our guard works out each fact fresh on every tick, and says it once.

## Three sessions and a disk

We set up three real sessions in the lab. `S-RONZA-QUIET` had an empty box with its dim suggestion. `S-RONZA-PENDING` held one typed line. `S-RONZA-DRAFT` held two. We ran the idle limit at one minute, so we did not have to wait two hours.

```term title="Tick 1"
$ IDLE_MIN=1 flock -n logs/guard.lock guard
$ tail -n 5 logs/lane.log
10:11 note [shell] S-RONZA-DRAFT idle for 1m: look
10:11 note [shell] S-RONZA-DRAFT holds a draft of several lines:
      left alone
10:11 note [shell] S-RONZA-PENDING idle for 1m: look
10:11 note [shell] S-RONZA-PENDING holds unsent text, watching
      one more tick
10:11 note [shell] S-RONZA-QUIET idle for 1m: look
```

```term title="Tick 2, a little later"
$ IDLE_MIN=1 flock -n logs/guard.lock guard
$ tail -n 1 logs/lane.log
10:11 note [shell] S-RONZA-PENDING: pressed Enter on text it
      already held
```

The dates are trimmed from these lines to fit. The pending line said "Reply with the one word: received", and the pane answered `received`, so it was a real submission and a real model call, made by the agent and not by the guard. The draft stayed where it was. `S-RONZA-QUIET`, with `Try "fix lint errors"` sitting in its box, got an idle note and no keypress. A third tick added nothing, because nothing new had happened.

Disk was not staged. The lab's machine really was over 85% that morning, and the guard said so, once:

```term title="An earlier tick"
10:09 note [shell] disk 87% full: look before the next run
```

Book 5 uses 85% for its janitor, and the same number here is only a sensible default. We did not build a janitor. Book 5's rule for one is strict: a copy is deleted only when it is provably safe, because "a sprint clone can hold the only copy of work that was never pushed". For a loop this size, a line on the lane is the right first version, and a person cleans up `work/`.

## Putting it on a timer

This is the line the reader installs. We did not install it, because the lab rules forbid cron on this box. By hand, in a shell with an environment as bare as cron's, three ticks ran clean, and a second copy started while the lock was held exited at once with code 1.

```text title="crontab -e, on your own server"
PATH=/home/adam/loop/bin:/usr/local/bin:/usr/bin:/bin
*/8 * * * * flock -n /tmp/g.lock $HOME/loop/bin/guard >> $HOME/loop/logs/guard.log 2>&1
```

The `PATH` line matters. `guard` calls `report` and `tmux` by name, and cron's own `PATH` holds neither your `bin` nor, on some systems, `/usr/local/bin`. Book 1 Chapter 19 warned you about both that and cron's silence, which is why the output goes to a log. Eight minutes is what the fleet's pane watchdog uses.

## What a usage limit does to your loop

There is one more quiet failure, and this part rests on Book 5 alone. We could not provoke a real usage limit here, and you should not try to.

Your agents run on an account with a rolling allowance. When it runs out, every session on it stops, and the screen simply shows a message on an idle prompt. `guard` will report those sessions as idle once the time passes. It will not fix them, and it should not. Book 5's account policy says it plainly: "Blocked means blocked." While a limit is in force, nobody works around it.

What you do is plan for the stop. Keep your state in files, as Part One taught, so that nothing depends on a session surviving. When the reset comes, a new session reads the same brief and the same status file. Book 5 records that a limit error includes the real reset time, and that the fleet waits for that time and never guesses.

Book 5 Chapters 18 and 19 also describe much more: a pool of accounts, a prober that makes real calls, a picker with an 85% ceiling, and automatic moves with the conversation attached. Book 5 does not print how many accounts are in that pool. Do not build any of it. It exists because ten sessions once died together on a fleet that size. One person with one loop has one reset to wait for.

::: try
Start one session in a throwaway folder and type a line without pressing Enter. Run the two `capture-pane` commands from this chapter and find the marker on your version. Then run `guard` twice and watch it act, and type two lines to see it leave them. Stop the session with `kill -HUP` on its `#{pane_pid}`, never with `kill-session`.
:::

::: key
The guard is a shell sweep with no model calls. It finds idle sessions, unsubmitted text and a full disk, and writes one line per event. It presses Enter only on one line of real text that held still for two ticks, then checks that it worked. Dim text, drafts and busy sessions are left alone. It never kills a session, and a usage limit is waited out.
:::

::: ahmed
An early watchdog of mine could have pressed Enter on a suggestion to deploy production. Since then my rule for any automatic fixer is simple: it may repeat what I said. It may never say something new.
:::
