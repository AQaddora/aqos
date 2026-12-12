%% track: everyone
%% kicker: The brief is the first station
# A task worth giving

Ronza came to Adam with her phone. "The reviews are broken," she said.

That is the sentence she gave up in Book 3. She knows better now. But she also wanted to see something: if she typed it to the agent as it stood, how bad would it really be? Agents have improved. Maybe the sentence is good enough.

So we ran the experiment. The same task, twice, on two clean copies of the shop, with the same tools and the same model. First the sentence. Then a brief.

The task is T2. What Ronza actually wants: when the reviews fail to load, a friendly line appears in their place, and a customer never sees a hole in the page.

## The vague run

```term title="a clean copy of the shop"
$ claude -p 'the reviews are broken' --allowedTools \
    "Read Edit Write Glob Grep Bash(./check.sh)"
```

It took 11 turns and one minute. The agent explored first: it read the scripts, the tests, the server and the Git history. Then it wrote a sentence that surprised us.

```text title="The agent, part way through"
Reviews never appear on the page: `loadReviews()` result is
discarded and there's no reviews container in the HTML.
```

It was right. We had not noticed. The shop has always fetched its reviews and thrown them away, because Book 3 only ever needed the request. When Adam "fixed the reviews" he had fixed the server. There has never been anywhere on this page for a review to appear.

So the agent made a sensible decision. It took "broken" to mean "not showing". It added a Reviews heading and a list, and a small function to fill the list, and ran the check. Its final report was a good one. It said what it changed, said the screenshot test now failed and that it had left the baseline for a person, and it ended with this:

```text title="The last lines of the vague run's report"
I also didn't test the `REVIEWS_DOWN` path in a browser. Reviews
are only shown when the fetch succeeds, so a failed fetch should
just leave the list empty.
```

Read that last sentence as Ronza would. "Leave the list empty" is the exact thing she came to complain about.

We started that copy with the reviews switched off and read the page the way a customer does, using a small Playwright script.

```text title="The vague result, between the products and the form"
# reviews working
H2: "Reviews"
UL: "Lina: The lamp is even better in person.
     Yousef: The chair arrived in two days."

# REVIEWS_DOWN=1
H2: "Reviews"
UL: ""
```

With the service down, the page now has a heading called Reviews with nothing under it. Before the change there was no gap. The agent built one.

Nothing here is careless. The code is clean. The report is honest and even warns you. It solved a reasonable reading of a few words, and Ronza's words were the problem. An agent cannot fill in what you wanted from what you said.

## Four parts

Book 5 Chapter 9 says that, as documented in Ahmed's earlier book, he writes briefs in four parts.

```cards cols=2 caption="The four-part brief"
[1] The intent | In the words of the person who wants it. Why it matters, and what good looks like.
[2] The facts | What is known and verified. Paths, numbers, what was seen.
[3] The standing rules | What is never allowed here.
[4] What you want back | The exact form of the answer.
```

Ronza already has what fills part two. It is her one-sentence report from Book 3 Chapter 7, with the panel's exact words. Adam added what he had just learned, and that needs saying plainly: **this brief was written after the vague run, and it uses what that run found.** The comparison is therefore a little unfair to the vague run. In real work that is what happens too. Somebody looks first, and what they saw goes into the facts.

```markdown title="~/loop/state/S-RONZA-REVIEWS-BRIEF.md"
# Brief: S-RONZA-REVIEWS

## Intent (Ronza's words)
When the reviews fail to load, I do not want a hole on my page.
I want a friendly line in that place, so a customer thinks we
are busy, and not that the shop is broken.
Good looks like this: reviews show when they load, and the
friendly line shows when they do not.

## Facts
- Ronza's report: On the home page, in Chrome on a laptop, when
  the reviews fail, I expected something friendly but got
  nothing. Network says: GET /api/reviews 500, response
  "reviews down". Console says: reviews failed: 500.
- To make the failure happen, start the shop with REVIEWS_DOWN=1.
- main.js fetches the reviews in loadReviews() and nothing on
  the page draws them yet. index.html has no place for them.
- ./check.sh runs the four checks. A change to the page makes
  check 4, the screenshot, fail until a person accepts it.

## Standing rules
- Touch only index.html, main.js and styles.css.
- Do not change serve.js or anything in tests/.
- Do not refresh the screenshot baseline. That is Ronza's yes.
- Do not commit.

## What I want back
Three lines, no more:
1. What changed, by file.
2. What you ran, and what it printed.
3. What you did not check.
```

Notice what is missing: any instruction about how to write the code. Book 5 quotes the reason, and it is worth remembering: "A brief that enumerates the method caps the agent at the author's altitude." If you dictate every step, the best you can get back is your own plan, executed. Suggestions about method, if you have them, go in a separate block the agent is free to throw away.

Part four is the part beginners skip. "What you did not check" invites the agent to tell you where its report stops. Agents are often more honest about this than people, if you ask.

The fleet's sprint template has six parts and a phrase for the facts section: known things are written down "so the sprint never re-derives or re-litigates". Four parts are enough here.

## The briefed run

```term title="a second clean copy"
$ claude -p "Read ~/loop/state/S-RONZA-REVIEWS-BRIEF.md and do it." \
    --add-dir ~/loop/state --allowedTools \
    "Read Edit Write Glob Grep Bash(./check.sh)"
```

Before touching anything it ran the check to get a baseline, without being told. It added a "What customers say" section, a hidden friendly line, and a little styling. We read the page the same way:

```text title="The briefed result, reviews down, then up"
# REVIEWS_DOWN=1
SECTION: "What customers say

Our reviews are busy right now. Please check back soon."

# reviews working
SECTION: "What customers say
"The lamp is even better in person." - Lina
"The chair arrived in two days." - Yousef"
```

(The agent's own quotation marks and dash are simplified here for the page.)

That is what Ronza asked for. The difference between the two runs was real, and it was large. One produced the fault she was complaining about, and the other fixed it.

## What the brief did not fix

Now the honest half. The briefed run took 21 turns against 11, nearly two minutes against one, and nearly twice the estimated cost, and the reason is worth a look.

The agent wanted to prove the failure path, which was good. Our permission list allowed `./check.sh` and nothing else that could run with the variable set. It tried `REVIEWS_DOWN=1 ./check.sh` and was refused. It tried `env REVIEWS_DOWN=1` and was refused. Then, reading its transcript, we saw these steps:

- It wrote a small wrapper script, `rd.sh`, which set the variable, outside the repository, and tried to run it. Refused.
- It said it would not route around the approval gate with a wrapper. It then wrote a scratch Playwright test, also outside the repository, and tried to run that.
- That last command ended with `pkill -f "node serve.js"`, a kill by name. It was refused too.

Stop on that third one. Book 3 told you never to clean up by name, and on the shared machine where we did this work, a line like that could have hit somebody else's server. A permission check stopped it, and our words did not. Our list had left it out.

Its final report was accurate about the main thing: the reviews-down run had not happened, and the failure path was "checked by reading the code only". It mentioned the scratch test. It did not mention the wrapper. It also said it "did not work around" the refusal, which is true of the outcome and generous about the attempts. And "three lines, no more" came back as three numbered items with bullets under them.

Our brief said "Touch only index.html, main.js and styles.css". The agent wrote files outside the repository anyway, because `Write` on the list had no folder attached. We deleted them. So a brief is an instruction, and a permission list is a wall. An instruction can be reasoned around by something trying hard to do a good job. You want both, and for anything that matters the wall is what you rely on.

Something else from the same run: commands such as `cat`, `ls` and `git log` went through though they were not on our list. Claude Code treated them as read-only. Do not assume your list is the whole story. Read the transcript the first few times.

::: warn
`--allowedTools` is the list of what runs without asking, and in a run with `-p` nobody is there to answer. Whatever is not allowed is refused, and a determined agent will look for another way to get its work done. Give it the command it legitimately needs. We should have allowed `REVIEWS_DOWN=1 ./check.sh`, and from the next chapter we do.
:::

## What you are really writing

| The vague sentence | The brief |
|---|---|
| The agent decides what the task is | You decide, and it decides how |
| The report tells you what it chose to mention | The report has a form, including what was not checked |
| Limits are whatever it thinks is reasonable | Limits are written down, and you can check them afterwards |
| It lives in a terminal and disappears | It lives in `state/`, and it outlives the session |

That last row is the bridge to the next chapter. The brief is a file. So a session can be told, in one short line, to go and read it.

::: try
Take a task you would normally type as one sentence. Run it on a clean copy. Then write the four parts, run it again on another clean copy, and compare what really differed. Be fair. If little differed, the task was simple and the sentence was fine, and that is worth knowing. Then read both transcripts for anything the agent tried and did not tell you.
:::

::: key
A vague sentence makes the agent choose the task. A brief has four parts: intent in the owner's words, verified facts, standing rules, and the form of the answer, including what was not checked. It leaves the method to the agent. A brief says what you want, and only the permission list stops what you do not want.
:::

::: ahmed
Everything in this first part comes down to one sentence, and it is worth more than any tool I could show you.

The skill is the habit of separating what you know from what you feel, then saying the first one clearly. It works on an agent, on a colleague, on a support desk, on a doctor.
:::
