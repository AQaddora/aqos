%% track: everyone
%% kicker: Say who you are, say one sentence, keep working
# One line on the lane

"Is it finished?" Ronza asked.

Adam did not know. To find out he had to attach to `S-RONZA-REVIEWS`, scroll back through a screen of tool calls, and work out which of them mattered. That took him four minutes, for one session on one small task.

"And if there were three?" she said.

He would open three screens, one after another, and by the third the first would be out of date. Chapter 6 left T2 parked with a question open, and the session had said nothing since, because nobody had given it a way to speak. A session reports nothing unless you ask. Everything so far has flowed down: briefs, pointers, steers. This chapter builds the wire that runs back up.

## The site radio

Book 5 Chapter 10 tells how the fleet solves this. Every session can post one line. All lines land in one place. One command reads them. The fleet calls the plumbing the bus, and the view that the leads read the lane.

Book 5 compares it to a site radio. You press the button, say who you are and one short sentence, and release. You do not wait for a reply, you do not stop pouring concrete to chat, and if the radio is dead you keep working.

Each line carries one of six kinds, and we keep all six.

```cards cols=3 caption="The six kinds of report, from Book 5"
[plan] I am about to | What the session intends, before it starts.
[assign] I gave work to | Who was given what.
[result] It landed | Finished work, with the evidence.
[error] It broke | A failure, with what was seen.
[deploy] It is live | A deploy outcome.
[note] Worth knowing | Everything else. The default.
```

On 5 October 2026, the day Book 5 was researched, the fleet's table held 16,461 rows, of which 13,383 were notes and 68 were errors. That count is a photograph of one day. The shape is the useful part: most lines are small, and the careful kinds are rare.

## Four rules before any code

The fleet's posting script has four rules written at its top, and Book 5 says they are the reason the bus can be trusted.

| Rule | What it means |
|---|---|
| NEVER block the caller | A session never waits on the bus. |
| NEVER fail the caller | It always exits with success, even if the bus is down. |
| NEVER leak the secret | Any shared secret is read from a file and never printed. |
| NEVER spam | An identical line within 10 minutes is dropped. |

Think about the alternative. If reporting could fail, a careful author would wrap every report in error handling, or stop reporting to be safe. If it could hang, one bad moment would freeze a session at the very point it tried to say "done".

Book 5 Chapter 24 prints a small `report` of about six lines under `~/mini`. It is a good start, and we tried to break it. It took two tries.

## Breaking the small version

The small script ends its write like this:

```bash title="From ~/mini/report, Book 5 Chapter 24"
printf '...' >> "$HOME/mini/logs/lane.log" 2>/dev/null
exit 0
```

It looks silent. It is not quite. A shell works through redirections from left to right, so `>>` tries to open the log before `2>/dev/null` takes effect. When we took away write permission, the shell printed its complaint to the caller's screen. The script still exited 0, so the promise held, but an agent reading that output sees an error from a tool that swore it had none.

The second try was worse. We replaced the log with a named pipe that nobody reads, using `mkfifo`. A pipe with no reader makes the writer wait, for as long as it takes. A stuck log file on a network disk behaves the same way. That breaks the first NEVER, and nothing in the small script guards against it.

So the write goes in a child shell with a two-second limit, and the error goes with it.

```bash title="~/loop/bin/report"
#!/usr/bin/env bash
# report <kind> "<one line>"
# Never blocks. Never fails the caller. Holds no secret. Drops repeats.
LOOP="${LOOP:-$HOME/loop}"
kind="${1:-note}"; shift 2>/dev/null
case "$kind" in
  plan|assign|result|error|deploy|note) ;;
  *) kind=note ;;
esac

text="$*"; text="${text//$'\n'/ }"
[ -n "$text" ] || exit 0

[ -n "${TMUX:-}" ] && who="$(timeout 2 tmux display-message -p '#S' 2>/dev/null)"
who="${who:-shell}"

# the same line from the same session within 10 minutes is dropped
seen="$LOOP/logs/.seen/$(printf '%s' "$who $kind $text" | cksum | cut -d' ' -f1)"
[ -n "$(find "$seen" -mmin -10 2>/dev/null)" ] && exit 0
{ mkdir -p "${seen%/*}" && touch "$seen"; } 2>/dev/null

line="$(printf '%s  %-6s  [%s] %s' "$(date -u '+%m-%d %H:%M')" "$kind" "$who" "$text")"
timeout 2 sh -c 'printf "%s\n" "$1" >> "$2"' _ "$line" "$LOOP/logs/lane.log" 2>/dev/null
exit 0
```

Read it for what it refuses to do. An unknown kind becomes a `note`, because a typo must not cost you the line. Newlines are flattened, because one report is one line. The writer never names itself: the script asks `tmux` for the session's name, so an agent cannot get it wrong. Our first version forgot the fallback, and lines came out stamped `[]` when `tmux` had no answer. Hence `who="${who:-shell}"`.

There is no secret in this version, so the third NEVER is kept by having nothing to leak.

The second box in that table now holds, too. Here is the unwritable log, with a strict script calling `report`. Book 1 Chapter 21 taught `set -euo pipefail`, which stops a script at its first failure. If reporting could fail, this script would die on its first line.

```term title="The log taken away from a strict script"
$ chmod 000 logs/lane.log
$ report error "nobody can write this"
$ echo $?
0
$ bash caller.sh
step 1 done
step 2 done
$ echo $?
0
$ chmod 644 logs/lane.log
```

Nothing printed, nothing stopped, and the two lines from `caller.sh` were lost. That is the trade. A lost line is a small cost, and a stalled session is a large one. With the named pipe in place of the log, `report` returned after 2.1 seconds with exit 0.

## Telling the agent

`report` is one more tool the session has never heard of, so it goes in the brief.

```markdown title="Added to ~/loop/state/S-RONZA-REVIEWS-BRIEF.md"
## Reporting
Report with `report <plan|result|error|note> "one line"`.
Report when you start, when you finish with the evidence, and when
something breaks.
```

Those three moments come from Book 5's four triggers, cut down for a sprint. The doctrine asks a control or maestro to report when the owner gives a directive, when it spawns something, when work lands or breaks, and when it is blocked on the owner.

Ronza had answered by then. She looked at the page, and then at the question Chapter 6 left open, and the answer was one only she could give.

```text title="~/loop/state/S-RONZA-REVIEWS-steer-2.md, her words"
"The page is good, yes. And if my reviews are down I want the check
to go red. Leave it as it is."
```

So check 1 stays as it is. A customer sees the friendly line, and the owner sees red. Adam refreshed the baseline, as in Chapter 2, because she had said yes. The steer lifted "do not commit" for one step: run the check, put the work on a branch called `task/reviews`, report.

The old session had ended by then. Adam started a new one in the same way as Chapter 4, with `Bash(report *)` and `Bash(git *)` added to its list, and sent one line pointing at the brief, the status file and the steer. Then he watched the place where the answer would appear, with no screen open.

```term title="Your lane reader is tail"
$ tail -n 20 logs/lane.log
11-01 11:12  plan    [S-RONZA-REVIEWS] S-RONZA-REVIEWS steer 2:
             run ./check.sh, branch task/reviews, commit the page
             change and the Adam-refreshed baseline, report the
             result.
11-01 11:13  result  [S-RONZA-REVIEWS] ./check.sh: 4 passed, exit 0
             (no errors, phone price, contact button, screenshot).
             Committed 35f028d on task/reviews: index.html, main.js,
             styles.css, shop-linux.png baseline. Not pushed, main
             untouched.
```

Lines are wrapped here to fit the page. Those are the agent's own words, stamped by the script. The name in brackets came from `tmux`.

Ronza read that over Adam's shoulder and asked the right question. "Do you believe it?"

Read the `result` line again. It says `./check.sh: 4 passed, exit 0`, and that is still a claim, as Chapter 2 showed. So Adam ran the check himself.

```text title="./check.sh, run by Adam on the same commit"
  ✓  1 tests/shop.spec.js:3:1 › the page loads with no errors (1.2s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (774ms)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (1.1s)
  ✓  4 tests/shop.spec.js:27:1 › the page looks the same as last time (1.8s)

  4 passed (8.5s)
check finished with exit code 0
```

The lane tells you where to look. It does not replace looking. A `result` with evidence in it can be checked in a minute, and a line that said only "done" could not be.

T2 had no `error` line, because nothing broke in the code. With that commit T2 is finished: the page, the baseline and Ronza's answer are all on a branch. So we still owe you an honest look at how the lines got out.

## The line that needed a person

The `plan` line went out at once. The check did not. The agent asked to run `./check.sh 2>&1; echo "EXIT=$?"`. Our allow list named `Bash(./check.sh)`, and that is not the same text, so the session stopped and asked permission, with a menu on its screen and nothing on the lane.

A real person had to read the pane and press a key. On an earlier run of this chapter the same thing caught a report line itself: the agent wrote one long shell command that moved up a folder, called `report` by a relative path, then listed some files and searched others. `Bash(report *)` did not match that chain. In a loop nobody is watching, either session would have sat there all night, and from the outside it would have looked exactly like a quiet colleague.

Keep that in mind, because Chapter 8 meets it again at a larger size and Chapter 22's night guard exists partly for it. A report line tells you what a session said. Silence tells you nothing at all, and that includes "everything is fine".

::: note AQ Builder
I use this to post one line when a half lands, with the pull request number as the evidence, so the lead never has to open my screen.
:::

## What the lane does not do

The fleet's bus does more than ours, and it is worth knowing what we left out. Its lines go through a local service into one table, a ticker gathers them into a single digest for a phone, and each event gets a fingerprint so that three sessions reporting one decision produce one message. Book 5 Chapter 10 has all of it, including the night a digest grew too large and wedged the bus for 1,827 ticks.

You need none of that yet. A flat file and `tail` are enough for one person with a few sessions, and a flat file cannot wedge.

::: try
1. Install `report` and post a line from a plain shell and from inside a `tmux` session. Compare the name in the brackets.
2. Send the same line twice, then look at the log. Change one word and send it again.
3. Run `mkfifo /tmp/testlog`, point a copy of the script at it, and time the call with `time`. Then delete the pipe.
4. Add the reporting section to your brief, and read a whole task from `tail` without attaching. Then check one claim it made.
:::

::: key
Every session gets one line with one of six kinds, stamped by the script and never by the writer. Reporting never blocks and never fails its caller, so nobody has a reason to skip it. `tail` is the lane reader. A `result` line is a pointer to evidence you still check, and silence on the lane proves nothing.
:::

::: ahmed
Before the lane I had ten tabs. Each one knew something true. Nothing knew all of it. I did not need smarter agents. I needed one place where each of them says one sentence.
:::
