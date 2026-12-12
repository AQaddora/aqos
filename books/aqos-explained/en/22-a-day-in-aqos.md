%% track: all
%% kicker: Scenes from the lane
# A day in AQOS

The earlier chapters took the machine apart. This one puts it back together and lets it run. What follows are eight scenes. Each is drawn from real handoff files and real lines on the lane, with names and projects removed. They did not all happen on the same day, but any of them could.

As you read, try to name the mechanisms. By now you know them all.

## Scene 1: staging, by ear

::: story 4 October, afternoon
Ahmed has three requests for a voice-agent platform, and none of them may touch production. `M-CONTROL` spawns a maestro for the staging lane with a handoff. The rules in it: integration branches only, never the main branch. Before any database migration, **prove** that the staging database is not the production database. Prepare two voice configurations so that Ahmed can judge them "by ear, back to back".

One minute after it starts, the new maestro reports an `error` on the lane: this box is denied permission to push images. It is a policy, not a bug.

`M-CONTROL` does not look for a way around the policy. It writes a deploy sheet and routes it to the control session on the control Mac, which holds those rights. By evening an auto-deploy poller for staging is running, and the lane fills with lines ending "live in 15m, verified on running tasks".
:::

*What you saw:* a handoff with hard rules (chapter 9), the four triggers (chapter 10), routing by ownership applied to **permissions** (chapter 8), and a poller (chapter 15). Notice that the maestro's first act was to report a wall, within a minute, and that this was the right thing to do.

## Scene 2: the day the CI locked

::: story 4 October
Every CI run on the hosting service dies at startup. Ahmed's instruction: take whatever you can to production on the fleet's own CI and deploy, without the hosted one.

A steer file goes to a lead maestro. It names the scope: four repositories, and option A out of four numbered decisions. It names the tool: `fleet-ci pr`, `batch` or `ref`. It names the limits: one heavy run per box, the tool never deploys, and some repositories are not yet proven on it. And it lists what remains Ahmed's alone.

The maestro replies with an uncomfortable fact. Twelve pull requests are green. Two have been reviewed. So the first job is ten reviews.
:::

*What you saw:* a steer file (chapter 9), fleet CI (chapter 14), and a maestro's signed review standing firm (chapter 12). A less disciplined system would have merged twelve green pull requests that afternoon and called it a recovery.

## Scene 3: bring the bridge back

::: story 4 October
Telegram instructions have stopped reaching the lead session. A maestro is spawned with one mission: find out why. Its rules: diagnose from logs first, and report the root cause **before** changing anything. Back up every file you touch. Never kill a `tmux` session. Prove the fix without spamming Ahmed's chats.

It reports three root causes. Then, a little later, it posts another line on the lane: "CORRECTION ... I was wrong, retracting" one of its own claims. Then it lands the fix: four services restarted, with backup files named for the mission.
:::

*What you saw:* the pickup rewrite being born (chapter 7), and the habit of backups as changelog (chapter 21). The retraction is the best part of the scene. A session publicly withdrew its own wrong statement on the shared record. That is what the lane is for.

## Scene 4: promotion night

::: story 5 October, evening
At 17:36 UTC a voice note arrives. Plan tonight's promotion to production for midnight local time. Include two behaviour fixes. And pull in the prompt edits that a colleague made directly on production, so they are not overwritten.

The staging maestro writes a PLAN file with numbered preconditions: P1, P2, and so on. It clears them one by one, each with a line on the lane. Before touching anything it takes a read-only backup of the production prompts. It reports its state as "NOT armed", and it stays that way until the arm time.

A later steer adds test calls on production after the promotion, with one sentence that settles the hardest question in advance: "a failed smoke call = rollback per the plan, without asking".
:::

*What you saw:* the voice path (chapter 6), a plan file with preconditions (chapter 9), "dry-run until armed" (chapter 15), and QA with a rollback decided beforehand (chapter 13).

::: note
This promotion was in progress when the book was researched. Its outcome is not known to the book and is not reported.
:::

## Scene 5: the teleprompter must be ready when the lid opens

::: story 5 October
Ahmed is about to record a four-hour practical video. `M-CONTROL` writes the script and the prompt files and sends him the PDF. Then it hands a sprint a brief for a teleprompter page.

The brief is specific about what matters. Every prompt must be one tap to copy. The page must work offline, because, as the brief says, "the internet drops". The copy path must be tested byte for byte. And the sprint must report the exact one-line command that opens the page on his Mac.

The brief ends with an instruction about channels: "Do not message Ahmed yourself; I send one message."
:::

*What you saw:* a four-part brief that states intent and the form of the answer (chapter 9), a PDF report (chapter 20), and the rule that only one voice speaks to Ahmed (chapters 10 and 20). Notice the phrase "because the internet drops". It is a reason, and it lets the sprint make good decisions about everything the brief did not mention.

## Scene 6: a teammate takes a lane

::: story 24 September
On Ahmed's directive, a maestro is promoted to lead a whole project lane. Its handoff lists what is already merged, and which five of the six open pull requests are the new lead's own. Then comes the section called "Things that will bite you if nobody tells you". It includes the 95-hour dead dispatch. It says no duplicate work happened, and adds: "but verify that yourself before trusting it".
:::

*What you saw:* a handoff used as a real transfer of responsibility (chapter 9). The whole value is in that warning section: the things the previous lead learned by being hurt.

## Scene 7: a decision from the phone

::: story Any day
A maestro reaches a choice only Ahmed can make. It files a decision with three options, one recommended, a cost of delay, and links to evidence. The decision appears at the top of the pinned message, under "Act now".

Ahmed replies in his private chat with the decision's number and a letter. Within two minutes the drain script pastes the resolution into the waiting session and marks the decision DISPATCHED. The session acts and writes the result to its status file.
:::

*What you saw:* the decisions table, the single parser, and the drain (chapter 17). From the question being filed to the work continuing, no person had to be in front of a computer.

## Scene 8: midnight, nobody home

::: story Any night
An account reaches its weekly limit in the middle of a sprint. The session stops, showing a limit message on an idle screen.

Within three minutes, auto-switch notices. It picks an account that this box owns, that has room, and that is not already carrying half the box's sessions. It copies the transcript across and restarts the pane with `--resume`. The sprint continues the same conversation.

At seven minutes past the hour, the sweep notes it in the day's log. In the morning brief, Ahmed reads one line.
:::

*What you saw:* accounts as capacity (chapter 19), a watchdog doing the one safe thing (chapter 18), the hourly sweep and the morning brief (chapter 20). This is the scene the whole system exists for. Something failed at midnight, and the correct amount of human attention it required was one line at breakfast.

## One more: this book

There is a ninth scene, and you are holding it. A session was given a writing mission and a brief. The brief listed the sources to read, the privacy rules, and the delivery format: PDFs, rendered and looked at page by page, not sent anywhere. A research step produced a fact sheet with a confidence mark on every claim and a list titled "could not verify". The chapters were written from that sheet.

The fleet documents itself the same way it ships code: a brief, a file of verified facts, a build, a check with your own eyes, and an honest list of what is not certain.

## The shape of a day

Put the scenes on a clock and a rhythm appears.

```flow dir=v caption="The rhythm behind the scenes"
08:00 UTC | The morning brief arrives, built from live facts.
During the day | Voice notes and messages become dispatches. The lane fills with plans, assigns and results.
Every 2 to 5 minutes | Pollers test and deploy what is green. Watchers gate new pull requests.
Every minute | Watchdogs look for sessions that went quiet.
When needed | A decision card reaches the phone, ordered by cost of delay.
Every hour | A shell snapshot is appended to the day's log.
At night | Queued work runs. Blocked sessions are moved to accounts with room.
```

::: key
A day in AQOS is not one clever act. It is many small mechanisms each doing its single job: a handoff with limits, an honest error within a minute, a refusal to merge unread code, a plan with preconditions, a question shaped as a choice, a quiet rescue at midnight.
:::

::: ahmed
My favourite line on the whole lane is "CORRECTION, I was wrong, retracting". I can work with anyone, human or machine, who writes that sentence without being asked.
:::
