%% track: everyone
%% kicker: The name is the address
# A session with a name

Adam started the task on his laptop, then remembered he had a train to catch. He looked at the terminal, which was halfway through a job, and at the lid of the laptop.

`claude -p` asks once and ends. That was enough for one line of text. A bigger job needs an agent you can talk to again, that keeps going when you walk away, and that a script can find.

Book 1 Chapter 18 gave you the tool. `tmux` keeps a terminal alive after you leave it. This chapter adds what the fleet learned about using it for agents, and most of that fits in three small habits: an exact name, literal text, and Enter as a separate key.

## Why a name

Book 5 Chapter 5 describes every agent in the fleet as the same thing underneath: a Claude Code process in a named `tmux` session. A script can type into a session by name with `tmux send-keys`, and read its screen by name with `tmux capture-pane`. Book 5 calls these the two verbs that dispatch, watchdogs and decision buttons are built from.

The names follow a strict pattern, so a name tells you what you are looking at. We keep two of them.

| Name | Kind | What it means here |
|---|---|---|
| `S-RONZA-<TOPIC>` | Sprint | One task. Born with a brief, ends at a pull request |
| `M-RONZA` | Lead | Arrives in Chapter 11 |

So `S-RONZA-REVIEWS` is a sprint, for Ronza, on the reviews.

::: analogy
Book 5 pictures a building where the lights in each room stay on after you leave. Every room has a name on the door. You can slip a note under any door without going in, and you can look through the window to see what is on the desk. `send-keys` is the note. `capture-pane` is the window.
:::

## The trap in the name

Before we start anything that matters, look at how `tmux` finds a session, because it does not work the way you would guess.

Say you have an old session lying around, called `S-RONZA-OLD`, with a plain shell in it. You mean to address a session called `S-RONZA`, which does not exist. Here is what happened when we tried.

```term title="Only S-RONZA-OLD exists"
$ tmux ls
S-RONZA-OLD: 1 windows (created Sun Nov  1 10:10:53 2026)
$ tmux has-session -t S-RONZA
$ echo $?
0
$ tmux send-keys -t S-RONZA 'echo this was meant for S-RONZA' Enter
$ echo $?
0
$ tmux capture-pane -p -t =S-RONZA-OLD:
$ echo this was meant for S-RONZA
this was meant for S-RONZA
```

The session you asked for does not exist, and `tmux` reported success twice. It matched the start of the name, found a cousin, and delivered your message into the wrong room.

Book 5 Chapter 7 tells how this bit the fleet: if `M-CONTROL` was gone, `tmux` would find a similarly named archived session and type into that. The fix is one character. An `=` in front of the name asks for an exact match, this one or nothing.

```term title="The same address, exactly"
$ tmux has-session -t =S-RONZA
can't find session: S-RONZA
$ echo $?
1
```

Exit code 1. That is what you want from a script: a failure that says it failed.

Two details we found by running it. On `tmux` 3.4, the `=` form works alone for `has-session`, but `send-keys` needs a colon after the name, and without it you get an error that does not explain itself.

```term title="send-keys wants the colon"
$ tmux send-keys -t =S-RONZA-OLD 'echo a' Enter
can't find pane: =S-RONZA-OLD
$ tmux send-keys -t =S-RONZA-OLD: 'echo b' Enter
$ echo $?
0
```

The colon says that the name is a session and you mean its current window. And the prefix match is not even consistent: once a second matching session existed, `-t S-RONZA` stopped working and printed `can't find session`, because two sessions now started that way. So the same line can succeed on Monday and fail on Tuesday, depending on what else is running. Always use `=name:`.

## Text is text

The second habit concerns what `send-keys` does with the words you give it. It takes each argument and asks: is this the name of a key? So these two lines do different things.

```term title="A word as its own argument is a key"
$ tmux send-keys -t =S-RONZA-OLD: 'echo press' Enter ' now' Enter
```

On screen that ran `echo press`, then tried to run a command called `now`. The first `Enter` pressed the key.

```text title="What the pane showed"
$ echo press
press
$  now
bash: now: command not found
```

Book 5 records instructions being cut in the middle this way, in a defect fixed on 24 September. On our `tmux` 3.4, the word inside a longer quoted argument was safe: `'echo press Enter now'` printed the whole sentence. The danger we could reproduce is a message that is exactly a key name, or one that gets split into separate arguments by a shell.

The `-l` flag ends the question. It means literal: these are characters, and none of them is a key.

```term title="With -l, Enter is five letters"
$ tmux send-keys -t =S-RONZA-OLD: -l 'Enter'
```

The screen showed the word `Enter`, typed and not pressed. So: send the text with `-l`, and press Enter in a separate command. Book 5 Chapter 24 gives the same two lines for the same reason.

## Starting the session

Now the real thing. T2 is the reviews task, and the brief is in `state/`. We add the one command the last chapter showed we should have allowed, and one standing rule to the brief: when the page change is done, stop and wait, because Ronza looks at it before anything else happens.

```term title="Start the room"
$ cd ~/loop/shop
$ tmux new-session -d -s S-RONZA-REVIEWS -x 100 -y 30
$ tmux send-keys -t =S-RONZA-REVIEWS: -l "claude \
    --permission-mode manual --add-dir ~/loop/state \
    --allowedTools 'Read Edit Write Glob Grep \
    Bash(./check.sh) Bash(REVIEWS_DOWN=1 ./check.sh)'"
$ tmux send-keys -t =S-RONZA-REVIEWS: Enter
```

`-d` starts it without attaching. `-x` and `-y` fix the size of the screen, so what scripts read later is predictable. Run it as one line; it is wrapped here for the page.

Look before you send anything. We did not, the first time, and we were lucky.

### Two things on the first screen

The first time Claude Code opens in a folder, it asks whether you trust that folder. It shows two options with the cursor on the first, and the first is `No, exit`. A script that starts a session and presses Enter will quit the agent. A script that does not press anything will leave it sitting at the question forever, looking perfectly calm. We pressed <kbd>Down</kbd> then <kbd>Enter</kbd>, as a person, once, for a folder we had made ourselves.

The second thing is worse, and it is our own failure from this book's lab.

```text title="The bottom line of our first attempt"
  bypass permissions on (shift+tab to cycle)
```

We had typed `claude` into the session, and on that screen sat a session with every permission check switched off. Two things had combined. A new `tmux` pane starts a fresh login shell, so it did not have the `PATH` we had set up, and `claude` found the plain program and not our safe wrapper. And that machine's user settings made bypass the default.

We had sent it nothing. We stopped it by its process number and started again through the wrapper's full path. On the next try the line read `auto mode on`, which was also not what we wanted to teach, so we stopped that one too and named the mode ourselves.

```text title="The bottom line we wanted"
  manual mode on
```

Your machine will differ. The rule will not: **read the mode line before you send the first message**. It is the bottom line of the screen, it costs a second, and it tells you what the agent may do. Do not trust your environment to carry into a pane. Name the mode on the command line, and give the full path if you use a wrapper.

## One line that points at the brief

Book 5 Chapter 9 has the rule: the instruction lives in a file, and the session is sent one line that points at the file. The session is the worker. The file is the job.

```term title="The whole first instruction"
$ B=~/loop/state/S-RONZA-REVIEWS-BRIEF.md
$ tmux send-keys -t =S-RONZA-REVIEWS: -l "Read $B and begin."
$ tmux send-keys -t =S-RONZA-REVIEWS: Enter
```

Then we left it. No client was attached to the session at any point in this run.

```term title="Is anyone watching?"
$ tmux list-clients | wc -l
0
```

To look in, you do not need to attach. Use the window:

```text title="tmux capture-pane -p -t =S-RONZA-REVIEWS: (trimmed)"
❯ Read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md and begin.

  Inspecting reviews data, tests, and config
  ⎿  $ cat api/reviews.json; echo; find tests -type f; ...

✻ Transfiguring… (12s · ↓ 713 tokens · thinking)
─────────────────────────────────────
❯
─────────────────────────────────────
  manual mode on · esc to interrupt
```

The word beside the spinner is decoration and changes constantly. To read it yourself in comfort, `tmux attach -t =S-RONZA-REVIEWS` and leave with <kbd>Ctrl</kbd>+<kbd>B</kbd> then <kbd>D</kbd>, as Book 1 showed.

About a minute later, with nobody attached, the session had added the section, run `./check.sh`, and stopped where the brief told it to, waiting for Ronza. It reported in the brief's three parts and said plainly what it had left out.

```text title="Part of its report"
I did not run the REVIEWS_DOWN=1 case, so the failure path is
checked by reading the code only.
```

We had allowed that command specially, and it still did not run it. Allowing a thing does not get it done. The agent told the truth, and the brief now has a gap we will close in Chapter 6.

## When a session is finished

You will now have sessions that stay around. Book 5 records one rule about them, marked absolute in the fleet's doctrine: never `tmux kill-session`. A session may hold work that exists nowhere else. Our session has an uncommitted change in the working tree and a conversation about it, so that applies right now.

Do not clean up to feel tidy. Check first: is the work committed and pushed? Then let the session end by asking it to, or by typing `/exit`. When something must be stopped, ask for its process number with `tmux display-message -p -t =NAME: '#{pane_pid}'` and stop that number, and only that. Book 3 said why. That number is the pane's shell, and an interactive shell ignores a plain `kill`, as we found out, so send it `kill -HUP`.

::: try
Make two throwaway `tmux` sessions, `TEST-ONE-OLD` and `TEST-TWO`. Run `tmux has-session -t TEST-ONE` and read the exit code. Then add `=` and run it again. Then start your agent in a session on a small project, and before you send anything, read aloud the bottom line of its screen. If it does not say what you expected, find out why before you go on.
:::

::: key
A session is an agent in a named `tmux` room. Address it as `=NAME:`, because a plain name matches by prefix and can reach the wrong room. Send text with `-l`, and Enter as a separate key. Read the mode line before the first message. Send one line that points at the brief, and walk away.
:::

::: ahmed
I broke this rule once, and a session with work in flight paid for it. Since then it is written in capital letters in three places. If you are not sure a session is finished, it is not finished.
:::
