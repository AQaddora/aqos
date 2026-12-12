%% track: everyone
%% kicker: What it said, and what happened
# One prompt

"It says it's done," Ronza said. "So it's done?"

Adam looked at the screen, then at her. It was the right question, and for the rest of this book it is the only question.

This chapter does one real task with one agent. It went well, as it happens. We will still do what Ronza did next, in order: read what the agent said, run the check, and read the change. The three do not say the same thing.

## Build the folder

Everything from here on lives in `~/loop`. Start from the shop as Book 3 Chapter 20 left it, with its three faults fixed and `check.sh` passing. Keep all four checks, including the screenshot.

```term title="Making ~/loop"
$ mkdir -p ~/loop/state ~/loop/logs ~/loop/bin
$ cp -r ~/shop ~/loop/shop
$ cd ~/loop/shop
$ git init -b main
$ git add -A
$ git commit -m "Ronza's shop, end of Book 3"
```

`~/shop` stands for wherever your copy from Book 3 is. Book 1's habit applies: `.gitignore` should list `node_modules/`, `test-results/` and `server.log` before you run `git add`. The bare repository that stands in for GitHub comes in Chapter 8.

One small addition to Book 3's `serve.js`, for the next chapter. The reviews route now answers from a small file, `api/reviews.json`, and a variable switches it off, so we can see that failure whenever we want. Wrapped to fit:

```javascript title="serve.js, the reviews route"
if (url === "/api/reviews") {
  if (process.env.REVIEWS_DOWN) {
    res.writeHead(500); return res.end("reviews down");
  }
  res.writeHead(200, { "Content-Type": "application/json" });
  return res.end(fs.readFileSync(
    path.join(__dirname, "api/reviews.json")));
}
```

Run the check once before you touch anything. You need to know that it was green before the agent arrived, or a red result later tells you nothing.

```text title="./check.sh, before the task"
Running 4 tests using 1 worker

  ✓  1 tests/shop.spec.js:3:1 › the page loads with no errors (1.2s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (1.2s)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (1.6s)
  ✓  4 tests/shop.spec.js:27:1 › the page looks the same as last time (3.8s)

  4 passed (11.1s)
check finished with exit code 0
```

::: note
Our runs used Claude Code 2.1.316 with its smallest model, Haiku 5.5, to keep the cost down. A larger model may work differently, so your transcript will not match ours word for word. We pinned Playwright to the version that matched the browser already on our machine, 1.64.0. Yours can be whatever Book 3 installed.
:::

## One prompt

Ronza's request is the first task in the book, T1. She wants one line, "Free delivery over 500 ILS", under the This week heading.

You met `claude -p` in Book 1: ask once, print the answer, exit. We add one thing, a list of the tools the agent may use without asking.

```anatomy caption="One prompt, with a short list of permissions"
claude -p | ask once, print the answer, exit
"Add a line..." | the task, in Ronza's words
--allowedTools | what it may do without stopping to ask
"Read Edit Glob Grep" | read and edit files, and search. No general shell
```

We ran it from inside the shop, and it was done in about nine seconds.

```term title="~/loop/shop"
$ claude -p 'Add a line under "This week" that says: Free delivery
    over 500 ILS' --allowedTools "Read Edit Glob Grep"
I added the line "Free delivery over 500 ILS" directly under the
"This week" heading in `index.html` (line 14), as a `<p>` element
above the product grid. I didn't change anything else or commit
it.
```

That took four turns and three tools: it searched for the words "This week", read `index.html`, and made one edit. The command is wrapped here to fit the page. The run was one line. The CLI estimated its cost at about a third of a US cent.

Read the answer again as Ronza did. It is clear, specific and modest. It names a file and a line. It even says what it did not do. If a colleague sent you that, you would say thank you and move on.

Now take the other two steps.

## Step two: the check

```text title="./check.sh, after the task"
  ✓  1 tests/shop.spec.js:3:1 › the page loads with no errors (1.1s)
  ✓  2 tests/shop.spec.js:13:1 › the price stays on a phone screen (848ms)
  ✓  3 tests/shop.spec.js:20:1 › the contact button works (1.0s)
  ✘  4 tests/shop.spec.js:27:1 › the page looks the same as last time (3.9s)

  Error: expect(page).toHaveScreenshot(expected) failed

  Expected an image 1280px by 1068px, received 1280px by 1102px.
  121278 pixels (ratio 0.09 of all image pixels) are different.

  1 failed
  3 passed (17.2s)
check finished with exit code 1
```

Red. The check exits with 1, and everything that runs without you, from cron to CI, looks at that number.

Ronza's stomach dropped a little. The agent had said it was finished. Nothing in its answer mentioned a failing check. Was it lying?

It was not. Read its answer once more. It never said the check passed. It never mentioned the check at all, because it never ran it. We had not given it a shell, and we had not told it the check existed. It did what we asked, then described what it had done, accurately. The gap was in what nobody had asked about.

The red line is also doing its job. The page got 34 pixels taller, which is exactly what adding a line should do. Book 3 told you what comes next: a person looks and says "yes, that change was meant". The check cannot know that. The agent had no way of knowing it either.

So a person looks. `test-results/` holds `shop-actual.png`, `shop-expected.png` and `shop-diff.png`.

## Step three: the change

Ronza opened `shop-actual.png`. The line was there under the heading, in the body font, with the cards below it, nothing out of place. Adam read the diff, which is the true record of what happened.

```term title="~/loop/shop"
$ git status --short
 M index.html
$ git diff
--- a/index.html
+++ b/index.html
@@ -11,6 +11,7 @@
   <img class="hero" src="/img/hero.jpg" alt="The workshop">
   <main>
     <h2>This week</h2>
+    <p>Free delivery over 500 ILS</p>
     <div class="products">
```

One file, one added line, nothing else. This time the claim, the diff and the picture all agree. Only now is it reasonable to say it is done, and Ronza is the one who gets to say it. Adam refreshed the baseline, as Book 3 showed, and ran the check again.

```term title="~/loop/shop"
$ node serve.js > server.log 2>&1 &
$ SERVER=$!
$ npx playwright test --update-snapshots
$ kill "$SERVER"
$ ./check.sh
  4 passed (9.6s)
check finished with exit code 0
$ git add -A
$ git commit -m "T1: free delivery line under This week"
```

The commit holds two files: `index.html`, and the new baseline picture. The picture is part of the change. It records what Ronza approved.

## The three kinds of truth

We could have picked a task that went wrong, and you will see several soon enough. This one is better for a first lesson, because the agent told the truth and the claim still was not enough.

```cards cols=3 caption="Three things you can read after any agent run"
[claim] What it said | Its intent, and its memory of what it did. Useful, and easy to read. It covers what it thought to mention.
[check] What a program measured | An exit code from something the agent did not write. It knows only what its tests cover.
[diff] What actually changed | The whole truth about the files. It says nothing about how the page behaves.
```

Each covers what the others miss. The claim missed the red check. The check could not tell a wanted change from a broken page. The diff could not show how the page looked. Together they were enough for Ronza to say yes.

Book 5 Chapter 13 has the sentence behind this, about why the fleet demands evidence: agents are very good at reporting what they intended to happen. Keep "intended" in mind. It says something narrower than "lying". The agent sits inside its own task, and it reports the task as it saw it.

::: warn
The next time you run this, the agent may have a shell, and may run the check, and may tell you it passed. That is better. It is still a claim until you have seen the exit code yourself. From Chapter 7 on you will collect these things automatically. For now, do it by hand, because you will not know what the automation is worth until you have felt the difference.
:::

Notice too what `--allowedTools` did for us. The agent could not run anything, so it could not break anything outside those files. Start narrow. Book 1's rule about blanket approvals applies double to a run that nobody is watching, and the next chapter shows what a wider list allows.

::: try
Give your own agent one small, visible change on a project under Git. Run your check before it starts. Then, in this order, read its answer, run the check, and read `git diff`. Write down one thing that each of the three told you and the others did not. If you have no check, that is what you found out.
:::

::: key
An agent's "done" is a report of what it intended and remembers. Run a check it did not write, and read the diff. When the claim, the check and the diff agree, a person can decide. A red check on a wanted change is not a failure of the agent. It is the check asking you a question.
:::

::: ahmed
I build with a whole fleet of these agents now, and people sometimes ask me whether they made the basics unnecessary. It is the opposite. The agents made me faster only because I could read what they were doing.
:::
