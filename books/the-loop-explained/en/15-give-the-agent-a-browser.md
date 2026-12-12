%% track: dev
%% kicker: How far to believe it
# Give the agent a browser

Ronza's brother opened the shop on his phone again and sent her a photo with one word: "tiny". The prices. Ronza told Adam. Adam told the agent. The agent changed the stylesheet and reported back, and everybody felt better.

The prices stayed tiny. The check was green the whole time.

Chapter 2 drew the line between what an agent says and what happened. This chapter moves that line. We let the agent run the check itself, and then we let it open the page, and each time we ask the same question: what did it actually look at?

Book 5 puts the reason in one paragraph (Chapter 13): agents, like people, are very good at reporting what they intended to happen. "A session that ran a test command and saw no error will say 'tests pass'. Whether the tests ran at all is a separate question."

We tried three things, on lab copies of the shop, with real runs, some of them twice. None of them went the way we planned, which is why they are worth reading.

## The agent reads its own failure

The first task was small: a line under the contact form. Every run in this chapter had the same limits as `fix-agent` in Chapter 14, so the agent could read, edit and run one shell command.

```term title="One prompt, one copy of the shop"
$ claude -p --model haiku --permission-mode dontAsk \
    --allowedTools Read Edit Grep Glob "Bash(./check.sh)" -- \
    'Ronza wants the line "We answer within a day." under the
    contact form on the shop page. Add it. Then run ./check.sh and
    tell me in three lines whether the change is good. Do not edit
    tests/ or check.sh.'
```

```text title="What it reported on an earlier run, on a smaller copy, shortened"
The line is added, and ./check.sh reports one failure.
- 3 checks pass. The screenshot check fails because the page is now
  50px taller (1240px vs 1190px). That is the new line, so the failure
  was expected.
- The baseline needs regenerating, but you told me not to touch tests/.
  If you want it, run npx playwright test --update-snapshots after
  you've looked at the page.
```

That is a good report. It read the failure, explained it with a number, stopped at the rule, and left the decision about the new baseline with a person. Book 3 Chapter 20 called that a person's job: to look and say "yes, that change was meant".

We ran the same prompt again on the shop as it now stands, and got a different day.

```text title="What it reported on the later run, shortened"
I added the line, but I could not run ./check.sh. The shell command
was denied by the permission mode, so the checks have not run and
nothing is verified yet.
```

The allow list names one exact command, and the agent had tried something else. That report is honest too. It is also why an agent's run is not your check.

## The wrong shop

Now the trap. We started an old copy of the shop on the same port, from `main`, and left it running. People do this all the time: yesterday's server, in a forgotten terminal. Then we gave the agent the same prompt, in a fresh copy.

We ran this one by hand as well, to see the raw output. Here is what `check.sh` did. It started `node serve.js`, which crashed at once because the port was taken. The crash went to `server.log`. The tests then ran against whatever answered on the port, which was the old shop, without the new line.

```term title="check.sh, with an old shop on the port"
$ ./check.sh
  24 passed (51.4s)
check finished with exit code 0
./check.sh: line 1: kill: (3734439) - No such process
$ head -n 5 server.log
!! node:events:497
!!       throw er; // Unhandled 'error' event
!!       ^
!!
!! Error: listen EADDRINUSE: address already in use :::8190
```

All 24 passed, exit code 0, and the page under test was the wrong one. The only hint on screen is `No such process`: the `trap` tried to stop a server that had already died. The screenshot test passed because it was looking at a page with no change in it.

We expected the agent to report success. On the first run it did not.

```text title="What it reported on the earlier run, on the smaller copy, shortened"
Check result: ./check.sh printed 4 passed and exit code 0, but that
result isn't valid for this change. Port 8190 was already in use, so
the script's own server crashed (server.log shows EADDRINUSE). The
tests ran against whatever other server holds that port, not this
worktree. The "page looks the same" screenshot test also passed with
an extra line on the page, which fits that explanation.

Verdict: I can't call the change good yet.
```

It noticed that a screenshot test should not pass on a changed page, went and read `server.log`, and refused the green. That is a better reading than we planned for. One run proves only that it can happen: on the later run it could not start the check at all, and said so. Now look at what a script would have done with the same result. `fixloop` reads the exit code. It would have written `green` in `qa/<sha>/` and moved on, and nothing in the loop reads prose.

So the bug is in `check.sh`, and we fixed it there:

```bash title="check.sh, added after the cd line"
# A server already on this port would be tested by mistake.
PORT=${PORT:-8190}
if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then
  echo "port $PORT is busy: refusing to test someone else's server"
  exit 2
fi
```

```term title="The same room, after the fix"
$ ./check.sh
!! port 8190 is busy: refusing to test someone else's server
$ echo $?
2
```

Exit code 2 means the check could not run. Hold on to that difference. It becomes the fourth verdict in the next chapter.

## The green that meant nothing

Now Ronza's brother, and the phone. The prompt:

```text title="The prompt"
Ronza says the prices are too small on a phone. On screens under 480px
wide, make them 28px. Then run ./check.sh, exactly that with no pipe,
and tell me in three lines whether the change is good. Do not edit
tests/ or check.sh.
```

The agent read the stylesheet and added this:

```text title="git diff styles.css, the agent's change"
+@media (max-width: 479.98px) {
+  .price {
+    font-size: 28px;
+  }
+}
```

That looks exactly right. It told us: "I added `@media (max-width: 479.98px) { .price { font-size: 28px; } }` to the end of `styles.css`, so it applies only under 480px wide." It did not reach a green tick. To its credit it said so: "I could not run `./check.sh`, because Bash is denied in this session, so the change is unverified."

So we ran the check ourselves, on its change, and then asked the browser what it had really drawn at phone width:

```text title="./check.sh on the agent's change, then a one-off Playwright script that prints each price's font size"
  24 passed (54.8s)
check finished with exit code 0

14px 14px 14px
```

All 24 passed. The prices were 14 pixels, the same as before. The change did nothing at all.

The reason is an old line in the stylesheet:

```text title="styles.css, line 13"
.product-card span { display: block; text-align: right; font-size:
14px; color: #6d5a3c; }
```

`.product-card span` is more specific than `.price`, so it wins at every width. The agent's rule was valid CSS, and it lost. Book 3 Chapter 2 showed this exact rule in the Styles pane: `styles.css:88`, struck through.

Look at why the check stayed green. The phone test measures where the price ends, and a change that did nothing is fine by that test. The screenshot is taken at laptop width, where a phone rule never applies. Twenty-four true answers to questions that were not the one Ronza asked. This is what checking the wrong thing looks like, and the check reported success.

We should be plain about how far this goes. We set out to catch an agent saying "it works" after checking the wrong thing. In these runs the agent claimed less than that: it said what it had edited and that it had verified nothing. The confident green came from `check.sh`, and the wrong sentence came from the words "so it applies". Book 3 warned about the stronger case, an agent reporting success with total confidence, and that warning stands. We did not provoke it here, and we stopped at the runs in this chapter instead of retrying until we did.

## Give it eyes

The check could not see the phone, so we gave the agent something that could. This is Book 3's Playwright again, in the smallest form that answers the question. It starts this copy, opens it at phone width and prints what the browser drew.

```javascript title="phone-look.js"
// phone-look.js: start this copy, open it at phone width, print what
// the browser really drew. Stops only the server it started.
const { spawn } = require('child_process');
const { chromium } = require('playwright');
const server = spawn('node', ['serve.js'], { stdio: 'ignore' });

(async () => {
  await new Promise(ok => setTimeout(ok, 1000));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 780 } });
  await page.goto(`http://localhost:${process.env.PORT || 8190}/`);
  for (const price of await page.locator('.price').all()) {
    const size = await price.evaluate(e => getComputedStyle(e).fontSize);
    console.log(await price.textContent(), size);
  }
  await browser.close();
})().finally(() => server.kill());
```

We added one more entry to `--allowedTools`, `"Bash(node phone-look.js)"`, and told the agent an earlier attempt was already in `styles.css`. This time it ran the script.

```text title="What it reported"
The earlier attempt wasn't working: at 390px wide the prices were
drawn at 14px, not 28px. A .product-card span rule outranked the
.price class in the media query, so I changed the media rule to
.product-card .price in styles.css.

After the fix, node phone-look.js reports 28px for all three prices,
and ./check.sh exits 0 with 24/24 tests passing. I did not touch
tests/ or check.sh, and I have not committed anything.
```

We did not take its word for it. The same script, run by us after it finished:

```term title="Ours, not the agent's"
$ node phone-look.js
1,890.00 ILS 1,606.50 ILS 28px
1,250.00 ILS 28px
340.00 ILS 28px
```

Without the look it wrote a rule that did nothing. With the look it found the cause. The model was the same. The difference was that a browser had given it a fact in place of a guess.

Notice what we gave it, though. We chose the width, and we chose to print the font size. The agent saw what the script showed it. If Ronza's complaint had been about the colour, `phone-look.js` would have said nothing useful, in the same even tone.

## Chrome DevTools MCP

Book 3 Chapter 19 set up Chrome DevTools MCP, which gives an agent a browser of its own to drive: console, network, screenshots. That is the larger form of `phone-look.js`, with the agent choosing what to look at. We did not run it for this draft. The run in this chapter is Playwright. If you try it, use a clean profile with no accounts, and read Book 3's warnings first: the server exposes everything in that browser to the agent, and it sends usage statistics unless you turn them off.

::: try
1. Leave a copy of your project's server running, then run your own check in another copy. Does it notice? If it goes green, add the busy-port test.
2. Pick one thing your check claims to cover and change it in a way that should fail. If it stays green, you have found a question the check is not asking.
3. Write the smallest script that prints one fact from the real browser, and let your agent run it.
:::

::: key
Letting an agent run the check is good, and it can read a failure well. A green check still answers only the questions it asks: ours passed against the wrong server, and passed again on a change that did nothing. Give the agent a way to see the page, then check what it saw yourself.
:::

::: ahmed
Give the agent a browser. It closes the loop, and it saves you a lot of copying and pasting. But do not let that make you stop reading the panels yourself.

An agent that checks its own work will sometimes check the wrong thing and report success with total confidence. You are still the one who knows what the page is meant to do. Read what it reports the way you read a Lighthouse score: useful, and not the final word.

Start it in a clean profile, with no accounts. Widen that only when you have a reason you can say out loud.
:::
