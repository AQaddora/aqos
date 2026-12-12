%% part: The pieces | The machines, the sessions that live on them, the way an instruction travels down, and the files and logs that hold the memory.
%% partkicker: PART TWO
%% track: all
%% kicker: Machines with one job each
# The fleet: boxes and their roles

"The fleet" sounds large. It is five or six computers. What makes it a fleet is that each machine has one job, written down, and that the rest of the system knows which machine is which.

Inside AQOS a machine is called a **box**. Linux boxes that run working sessions are called **runners**.

## The roles

```cards cols=2 caption="The boxes, by role"
[control] The control Mac | Ahmed's own laptop. It dispatches and records and does almost no work. Often closed or offline, so the fleet must keep working without it.
[brain] box-1 | A Linux box in the cloud with 4 CPU cores and 15 GB of memory. Hosts `M-CONTROL`, the Telegram service, the bus, the decisions bridge, and most scheduled jobs and build pipelines.
[runner] box-2 | A smaller Linux box. Content and course work, and overflow sprints.
[qa] qa-box | A 4-core Linux box. Runs CI jobs sent to it over ssh, and QA suites.
[sign] The signing Mac | The only machine that can sign and upload iOS builds. It is a personal machine, so the fleet cleans up after every build.
[apps] App hosts | Servers that host the running applications. They never run working sessions.
```

One more box exists for a single client: a **private QA box** on a separate private network. It reviews that client's pull requests and takes screenshots. It uses its own two accounts, never the shared pool, and it is operated from a different session than `M-CONTROL`. This book describes its design in chapter 13 but could not look at it running.

::: analogy
A restaurant kitchen has stations. One station calls the orders and plates the dishes. Others cook. One tastes. And there is one special oven, the only one licensed for a certain dish, which also happens to be the chef's own oven at home, so you leave it clean. Nobody cooks at the pass, and nobody plates at the stove.
:::

## Why roles matter

Roles look like bureaucracy until you see what happens without them.

The rule for app hosts is written in the fleet doctrine in one line: "droplets host apps; they never run sprints". The reason is a real night. On 15 September a burst of concurrent team deploys drove one app host to a load in the thousands and took production dark. A server that is serving customers should not also be compiling code for an experiment. Since then, background jobs that touch an app host first probe the live site and refuse to run unless it answers correctly in under three seconds.

The rule for the signing Mac is the opposite kind. That Mac is the only machine with the Apple signing identity, because signing identities are bound to a Mac's keychain. It is also a personal machine that is used for other things. So the fleet never points a permanent background job at it, visits it only when there is something to ship, and shuts down simulators and background build services afterwards. Chapter 16 tells that story.

The rule for the control Mac is the most important for the design of everything else: **the fleet must work when the Mac is closed**. A laptop goes into a bag. If the lead session, the Telegram service or the deploy jobs lived on it, the whole system would stop every time Ahmed got on a bus. That is why the "brain" is a cloud box.

## How a box knows its own name

Every report in AQOS begins with a stamp like `[box-1 | M-CONTROL]`: which box, which session. The box half comes from a file. On each machine there is a one-word file, at `/opt/aqos/box` or `~/.aqos/box`, that contains the box's role name. Scripts read it; nothing is guessed from network names.

```term title="box-1"
$ cat /opt/aqos/box
box-1
```

It is a tiny detail, and it is typical. When several machines run identical scripts, the difference between them has to live somewhere explicit.

## How the boxes talk

As documented in the runner handbook, the boxes reach each other over a private mesh network and ssh keys. From the point of view of a script, another box is simply an ssh host alias. This is why several tools in later chapters have the same shape: try the local machine first, and if the thing is not here, run the same command over ssh on the box where it is.

The handbook also records that the runners were moved from one cloud provider to another on 15 September 2026, and that the `/opt/aqos` folder survived the move intact. That is a quiet benefit of building from plain files and scripts: moving house means copying a folder.

## Where does a new job go? The placement rule

On 20 September Ahmed noticed something and said it out loud: "we have a fleet, why are the other controls not working". Every sprint launched over the previous two days had landed on box-1, out of habit, while box-2 sat with a load of 0.00. One box was crowded and one was asleep.

The fix is a small script, `aqos-place`. It prints the name of the box where a new session should start. The rule is simple enough to do in your head:

```anatomy caption="The placement score. Lowest score wins."
(sessions + load) | how busy the box is: working sessions plus system load
/ CPUs | divided by how many cores it has
+ 2 for box-1 | a penalty, because control and builds already live there
```

The script counts only sessions whose names begin with `S-` or `M-`, the working ones. It also checks that the box has a usable account to run a session on. The penalty for box-1 is the interesting part. It encodes a judgement: the brain should be the last place you put heavy work, because if it slows down, everything that depends on it slows down too.

::: story 20 September
Nothing had failed. No alarm fired. One box was simply doing all the work while another idled. The symptom was a feeling that things were slower than they should be. Many AQOS rules come from loud failures. This one came from Ahmed looking at a list of sessions and asking a plain question.
:::

## What the fleet looked like on one day

To give a sense of scale, here is box-1 on 5 October 2026, the day this book was researched:

| Measure | Value that day |
|---|---|
| Lines of scheduled jobs (cron), across two tables | about 60 |
| AQOS system services running | 9 |
| tmux sessions reported by M-CONTROL | 17 |
| Language of nearly all tooling | `bash` and stdlib-only Python |

Sixty scheduled jobs sounds like a lot until you learn that nearly every line starts with the same guard, `flock -n`. It means: if the previous run of this job is still going, skip this turn. Jobs never pile up on top of themselves.

::: key
A fleet is a few machines with clear roles. The brain is in the cloud so the laptop can sleep. App hosts never run experiments. The signing Mac is visited, not occupied. A new job goes to the least busy box, and the brain is penalised on purpose.
:::

::: ahmed
For two days I had a second server doing nothing while I waited on the first. The lesson was not "buy more machines". It was "write down where things go, because habit will always pick the same box".
:::
