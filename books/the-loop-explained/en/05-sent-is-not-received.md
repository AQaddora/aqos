%% track: everyone
%% kicker: A quiet colleague, or a message nobody read
# "Sent" is not "received"

Ronza changed her mind about the wording. "Tell it the line should say our reviews are resting," she said. Adam typed it into the session with the two lines from the last chapter. `tmux` returned 0. He told her it was done and they went to lunch.

Would it have been? In Adam's case, yes. But the fleet has a story about this exact moment.

::: story 24 September: 95 hours
Book 5 Chapter 8 tells it. Text had been pasted into six sessions and never submitted. It sat in each input box, one keypress away from being an instruction. One of those sessions waited like that for 95 hours. The script's header puts the problem exactly: "A dispatch that is pasted but not submitted looks identical to a session that is simply idle."
:::

The trouble is that `send-keys` tells you the keys left. It cannot tell you what happened to them. This chapter builds `bin/steer`, a send that looks at the receiving screen before it says anything, and it breaks three versions of the check on purpose.

## Start from the crude version

Book 5 Chapter 24 prints a small `steer`. It takes a picture of the screen before Enter and another three seconds after. If the two are identical, nothing happened. Book 5 calls it deliberately crude, and says it catches the commonest failure. Let's find something it does not catch.

There is one kind of message where Enter does not submit. In Claude Code's input box, a backslash at the end of a line followed by Enter makes a new line. So a message that ends in a backslash stays in the box. A Windows path does that naturally. We sent one to our session through the crude script.

```term title="The crude steer, with a message ending in a backslash"
$ ~/mini/steer S-RONZA-REVIEWS 'Stop and read the file at C:\shop\'
submitted
$ echo $?
0
```

And the session's screen:

```text title="The bottom of the pane, seconds later"
✻ Churned for 8s · done 10:15 AM
─────────────────────────────────────
❯ Stop and read the file at C:\shop
─────────────────────────────────────
  manual mode on
```

`submitted`, exit 0, and the text is sitting in the box with nobody working on it. Enter did change the screen: it swallowed the backslash and moved the cursor. So the before and after differed, and the crude check believed it. That is the 95-hour bug, reproduced in one line on the day we wrote this.

So "the screen moved" is too weak. We have to ask a better question: **is the input box empty, and is my message on the screen above it?** That needs reading the box.

## Reading the box is harder than it looks

We looked at the box on the current CLI, byte by byte, because Book 5 warns about what is in there.

```text title="An empty input box, version 2.1.316"
$ LINE=$(tmux capture-pane -p -t =S-RONZA-REVIEWS: | grep '^❯' | tail -1)
$ printf '%s' "$LINE" | xxd
00000000: e29d afc2 a0                             .....
```

`e2 9d af` is the prompt glyph `❯`. `c2 a0` is a non-breaking space, a character that looks like a space and is not one. Book 5 tells how this made every empty box read as stuck in the fleet's tool, and on 2.1.316 it is still there. A pattern with an ordinary space does not match:

```text title="An empty box that does not look empty"
$ printf '%s\n' "$LINE" | grep -c '^❯ $'
0
```

One note of caution, because we tested it: GNU `grep`'s `[[:space:]]` did match the same line on our machine, though Book 5 reports that the usual whitespace match failed in the fleet's script. Different tools treat this character differently, so test yours. Our script names the two bytes outright.

The second problem is that an empty box is often not blank. When idle, Claude Code shows a grey suggestion after the prompt. Ours offered `Try "fix typecheck errors"`, and later `show me the main.js diff`. To a plain `capture-pane`, that is text in the box.

```text title="Empty box, then typed text, read with -e and cat -v"
^[[39m❯ ^[[2mTry "fix typecheck errors"^[[0m
^[[39m❯ this text is not sent yet
```

`-e` keeps the colour codes. `^[[2m` means dim. So a suggestion is dim text, and real typing is not. Book 5 Chapter 18 has the frightening version: an early watchdog treated suggestion text as pending input and pressed Enter on it. A suggestion can be anything, and its example was "merge ... then deploy prod". Remove the dim text before you decide anything.

## The script

```bash title="~/loop/bin/steer"
#!/usr/bin/env bash
# usage: steer <session> "<message>"
# exit 0 = submitted, 3 = still pending, 1 = no such session
s="${1:?session}"; msg="${2:?message}"
NBSP=$'\xc2\xa0'; ESC=$'\x1b'

box() {   # the input box now, dim suggestion removed. NO-BOX if none
  tmux capture-pane -e -p -t "=$s:" \
    | sed -E "s/${ESC}\[2m[^${ESC}]*//g; s/${ESC}\[[0-9;]*m//g" \
    | awk 'p ~ /^─/ && /^❯/ { l = $0; n = 1 } { p = $0 }
           END { print n ? l : "NO-BOX" }' \
    | sed -E "s/^❯[ ${NBSP}]*//; s/[ ${NBSP}]+$//"
}

tmux has-session -t "=$s" 2>/dev/null || {
  echo "SEND FAILED: no tmux session '$s'"; tmux ls; exit 1; }

if [ "$(tmux display-message -p -t "=$s:" '#{pane_in_mode}')" = 1 ]; then
  echo "still pending: pane is in copy mode, nothing typed"; exit 3
fi
held="$(box)"
if [ "$held" = NO-BOX ]; then
  echo "still pending: no input box, a dialog is open"; exit 3
elif [ -n "$held" ]; then
  echo "still pending: box already holds: $held"; exit 3
fi

tmux send-keys -t "=$s:" -l "$msg" || exit 1
sleep 1
tries=0
for nudge in "" "" " "; do
  tries=$((tries + 1))
  [ -n "$nudge" ] && tmux send-keys -t "=$s:" -l "$nudge"
  tmux send-keys -t "=$s:" Enter
  sleep 2
  [ -n "$(box)" ] && continue
  # the box is empty: is the message on the screen above it?
  if tmux capture-pane -p -S -200 -t "=$s:" | grep -qF -- "${msg:0:30}"; then
    echo "submitted after $tries Enter"; exit 0
  fi
  echo "still pending: box empty, message not on screen"; exit 3
done
echo "still pending: $(box)"; exit 3
```

The script is short, and each line has a reason. Most came from the runs below.

`box` finds the real input box: a line starting with `❯` directly under a horizontal rule. The refusals at the top come before anything is typed. In Book 5's list of four defects, one tool typed over whatever was in the box, mixing a person's half-written line with a dispatch, and the fix was to refuse a busy box. The nudges after that are a much shorter version of what `aqos-steer` does in the fleet: Book 5 lists Enter, then space and Enter, then a different key code, then a dot and Enter. In our runs a second Enter was all we ever needed, and the third nudge never fired.

The exit codes are the contract. Every later script in this book calls `steer` and looks at them.

| Exit | Meaning | What the caller does |
|---|---|---|
| 0 | The box is empty and the message is on the screen | Carry on |
| 3 | Still pending, for the reason printed | Look at the session. Do not resend blindly |
| 1 | No such session | Fix the name |

## Breaking it on purpose

**The same backslash message.** A second Enter gets it through, and the script says how many it took.

```term title="The failure that fooled the crude version"
$ steer S-RONZA-REVIEWS 'Reply with one word, ok, again. C:\shop\'
submitted after 2 Enter
$ echo $?
0
```

**Text left unsubmitted.** This is the 95-hour shape. We typed into the box and pressed nothing, then sent a second message.

```term title="A half-written thought in the box"
$ tmux send-keys -t =S-RONZA-REVIEWS: -l 'half a thought from Ronza'
$ steer S-RONZA-REVIEWS 'Read the status file.'
still pending: box already holds: half a thought from Ronza
$ echo $?
3
```

It typed nothing. Ronza's half thought is safe, and you have an exit code that a script can act on.

**A wrong name.** It lists what does exist, which is the kindest thing a script can do at that moment.

```term title="One letter short"
$ steer S-RONZA-REVIEW 'hello'
SEND FAILED: no tmux session 'S-RONZA-REVIEW'
S-RONZA-OLD: 1 windows (created Sun Nov  1 10:10:53 2026)
S-RONZA-REVIEWS: 1 windows (created Sun Nov  1 10:11:03 2026)
$ echo $?
1
```

Remember from the last chapter that a plain `-t S-RONZA-REVIEW` would have matched by prefix.

**A permission dialog.** The session stopped to ask about a command, and while that question was open we sent another steer. Think what could happen without a guard: your text arrives at a menu of numbered choices, and a stray key could answer it for you.

```text title="The session, asking"
 Do you want to proceed?
 ❯ 1. Yes
   2. Yes, allow reading from /mnt/c, /c, and /mnt ...
   3. Yes, and switch to auto mode
   4. No
```

Our first version of `box` got this wrong, and it is worth seeing how. It took the last line starting with `❯`. In a dialog, the only such line was the echo of an old message higher up the screen, so it refused, saying the box held that old text. Right answer, wrong reason. With that echo scrolled away it would have read an empty box and typed straight into the dialog. Book 5's scar is the same shape: a watchdog matched the echo of a message already sent, and kept typing `/clear` into the lead session every eight minutes. That is why `box` now wants a rule directly above the line.

```term title="After the fix"
$ steer S-RONZA-REVIEWS 'Ronza says keep going'
still pending: no input box, a dialog is open
$ echo $?
3
```

**And one failure of ours, in the other direction.** The check at the end originally compared 40 characters. Our 39-character backslash message reached the agent, but Claude Code had removed the backslash from the screen, so the comparison failed and the script reported `still pending: box empty, message not on screen`. It was wrong, and it failed the safe way. We shortened the comparison to 30 characters. It is still not perfect: if you resend a message that is already on the screen, the comparison proves nothing. It is a check, not a proof.

## What exit 0 does not mean

We sent Ronza's new wording while the agent was busy.

```text title="A message sent to a working session"
❯ Ronza says the friendly line must read exactly: Our reviews
  are resting. Please come back soon.
  ctrl+enter to send now
```

`steer` said `submitted after 1 Enter`, and it was right, in that the text was queued and the box was empty. The agent read it when its turn ended, and changed the line.

So keep these apart, as Book 5 Chapter 7 does. Its pickup script reads the screen back about thirty seconds later, because in the words of its header: "A typed message is not an answered one." Sent, submitted, read and done are four different events. `steer` proves the second. Chapter 7 starts on the last two.

::: warn
Do not build a loop that resends on exit 3. The message may be half-submitted, or the session may be waiting for a person. In the fleet a watchdog does re-send, under a strict limit: only text the pane already held, never a new instruction. Chapter 22 builds the small version. Until then, exit 3 means a person looks.
:::

::: try
Copy the script, then repeat the three runs that matter on your own version of Claude Code: a message ending in a backslash, text left in the box, and a steer during a permission question. Then run `tmux capture-pane -e -p` on an idle session and look at the bytes after the prompt. If the CLI has changed since this book, you want to find out here, and not from a session that has waited for four days.
:::

::: key
`send-keys` proves the keys left. It does not prove they arrived. A real send reads the box first, refuses a box that holds text or a dialog, presses Enter, and then looks: the box must be empty and the message must be on the screen. Empty boxes hide a non-breaking space and a dim suggestion. Exit 0 means submitted. It does not mean read.
:::

::: ahmed
"Sent" is the most dangerous word in automation. A message that is pasted and not submitted looks exactly like a quiet colleague. Check that the door actually opened.
:::
