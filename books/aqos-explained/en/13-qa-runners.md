%% track: all
%% kicker: Show me the empty plate
# QA runners: testing with evidence

Review asks "is this change right?" by reading it. QA asks "does the product still work?" by running it. In AQOS, QA has its own machines and one strong idea: **a verdict without evidence is not a verdict**.

## The QA machine

`qa-box` is a 4-core Linux box whose job is to execute tests. It plays two roles.

First, it is where heavy CI jobs run. The fleet's CI tool (next chapter) sends a copy of the code to this box over ssh and runs the test jobs there as a dedicated CI user, separate from the user that runs agent sessions. Only one heavy run happens on a box at a time. As documented in a steer file, a small helper allows two heavy steps side by side on this box's four cores, and no more.

Second, it runs QA suites: the slower, broader tests that open the application the way a user would.

Why a separate box? Tests are greedy. A full suite can use every core for ten minutes. If that happened on box-1, the lead session, the Telegram service and the deploy jobs would all slow down together. Giving tests their own machine keeps the brain responsive.

## A QA harness with a clean contract

For one client's application there is a dedicated QA harness that runs on that client's private QA box. Its design document was read for this book, and it is worth walking through because the contract is unusually clear.

::: note
The design below was read on box-1. The box it runs on is on a separate private network and could not be observed, so its live behaviour is "as documented".
:::

### Test where the change is

A file named `routing.json` maps patterns of changed files to the screens and routes they affect. If a pull request touches the checkout component, the harness opens the checkout pages and takes those screenshots. It does not re-test the whole application for a one-line change in one corner.

### Round-robin attention

With many open pull requests and one box, something has to decide what to test next. The harness uses a simple, fair loop:

```flow dir=v caption="One tick of the QA harness"
List | All open pull requests.
Filter | Keep those whose latest commit changed, or whose last verdict was not PASS or SKIP.
Order | Least recently tested first.
Test one | Run QA on the first one. Stop.
```

One pull request per tick. The design note explains the benefit: "Attention cycles across all PRs instead of re-burning the box on unchanged ones."

### Four verdicts, each tied to evidence

This is the heart of the contract. There are exactly four possible verdicts, and each is defined by what was actually observed.

```cards cols=2 caption="The four QA verdicts"
[SKIP] Nothing to look at | The change touched no user interface. The harness stays quiet.
[PASS] Seen and green | At least one route was selected, every expected screenshot was captured, and the test specs passed.
[FAIL] Something is wrong | Screenshots are missing, or a spec failed.
[ERROR] The test itself broke | Checkout, build, the app, or the runner crashed. This says nothing about the change.
```

Read the definition of PASS again. It requires that screenshots exist. The design document says it in one sentence:

> There is no path to a green PASS backed by zero or short screenshots, or by a crashed run.

Two smaller rules close the remaining loopholes.

**"A blank shot is worse than none."** A screenshot of an empty white page would count as "captured" if nobody checked. So each route is first asserted to have actually rendered, and only then does its screenshot count.

**A failed fetch is never "clean".** If the harness cannot reach GitHub's API to list pull requests, it does not record "nothing to do". It records a unique failure marker with the time in its name. A silent "all clear" caused by a network error is exactly the kind of false calm the fleet has been bitten by.

Finally, the harness **never merges**. On that project, merging belongs to the client's own reviewer.

::: analogy
A royal food taster cannot simply say "I tasted it, it is fine". He has to bring back the empty plate. No plate, no verdict. And if he dropped the plate on the stairs, the honest report is not "the food is bad" and not "the food is good". It is "I dropped the plate".
:::

That last distinction, between FAIL and ERROR, is easy to skip and important to keep. A steer file elsewhere in the fleet states the same rule for CI:

> If a job fails for a box reason rather than a code reason, fix the box or the tool, say so on the PR, and do not call it red.

Blaming the code for a broken test machine sends an author hunting for a bug that does not exist.

### Screenshots in three languages

As documented in the earlier book, QA on that lane posts a before-and-after grid of screenshots on the pull request in three languages: English, Arabic and Spanish. Arabic matters especially, because it reads right to left, and layouts that look fine in English can fall apart when mirrored.

## QA after a deploy: test calls on production

QA does not stop at the pull request. For the most sensitive product, a voice application, a promotion to production is followed by real test calls. A steer written on 5 October spells out the procedure:

- One dedicated test user. Never a real customer.
- Five short scripted calls: a smoke test, two checks of specific behaviour, a check that the language stays stable through the call, and one call that triggers a tool.
- Evidence from each call saved to a dated folder.
- And one line that removes all hesitation: "a failed smoke call = rollback per the plan, without asking".

That last instruction is a decision made in advance. At midnight, with production freshly changed and a test call failing, there is no time to find Ahmed and discuss it. The plan already says what to do.

::: note
That steer was read as an instruction. The promotion it describes was still in progress when this book was researched, so its outcome is not reported here.
:::

## Why evidence, and not trust

It can seem excessive to demand screenshots from a machine. The reason is that agents, like people, are very good at reporting what they intended to happen. A session that ran a test command and saw no error will say "tests pass". Whether the tests ran at all is a separate question.

Evidence closes that gap. A screenshot either exists or it does not. A recording is either in the folder or it is not. The verdict is computed from the evidence, not from the session's opinion of its own work.

```flow caption="From claim to evidence"
A claim | "It works."
A check | "The tests ran and exited 0."
Evidence | "Here are 6 screenshots of the 6 routes, each verified as rendered."
A verdict | PASS, computed from the evidence.
```

::: key
QA has its own box so tests never slow the brain. A verdict is tied to evidence: no screenshots, no PASS. A blank screenshot does not count. A crashed test run is an ERROR, never a FAIL and never a pass. After a sensitive deploy, scripted test calls decide between "keep" and "roll back" without asking.
:::

::: ahmed
I do not want an agent to tell me it works. I want the picture. If there is no picture, the answer is "I do not know yet", and that is a perfectly good answer.
:::
