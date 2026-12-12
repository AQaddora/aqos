%% part: Quality and shipping | How a change is read, tested and delivered to users without waiting for a person at each step, and what still needs one.
%% partkicker: PART THREE
%% track: all
%% kicker: Green is not the same as read
# Reviews: who reads the work

A sprint ends at a pull request. Book 2 explained what that is: a proposal to merge a branch, with a page where people can read the change, comment and approve. In AQOS a pull request is also the natural checkpoint between "an agent wrote this" and "this is going to users". This chapter is about who reads it.

There are several layers of reading. None of them replaces the others.

```flow caption="The layers a change passes before it ships"
Inside the sprint | Test first, then two review passes, then an acceptance test.
The PR sweeper | A scheduled reviewer that reads open pull requests and comments as Digital Ahmed.
The maestro | A lead session that holds signed reviews for its project.
A person | For the things that are reserved for Ahmed or a teammate.
```

## Layer 1: gates inside the sprint

The sprint template from chapter 5 has a section called quality gates. Before a sprint may open its pull request, three things are expected:

1. **Test first.** Write the test that describes the behaviour, see it fail, then make it pass.
2. **Two code-review passes.** One for correctness: does it do what was asked without breaking something else? One for scope and quality: did it change only what it needed to, and is the result clean?
3. **An acceptance test** for the behaviour a user would actually see.

These reviews are done by the sprint itself, using the code-review skill. They catch a lot. They are also the weakest layer, for an obvious reason: the author is reviewing their own work.

## Layer 2: the PR sweeper

The **PR sweeper** is a scheduled script that runs twice an hour for each repository registered for sweeping. On each run it does four things.

- It reviews open pull requests and leaves review comments, speaking as **Digital Ahmed**. Comments on GitHub are written in English.
- It reads the repository's issues, read-only, keeping a cursor so it can tell what opened, closed or went stale since last time.
- It posts **one** announcement to the project's Telegram group summarising what it found.
- If nothing is notable, it stays quiet.

That last behaviour is a design choice you will keep meeting. A reviewer that posts every thirty minutes whether or not anything changed trains people to ignore it.

An illustration of what that looks like on a pull request (the content is invented for this example):

```gh kind=pr state=open title="Keep the country findable by search after moving it" meta="#214 · opened from branch aqos/country-list · 3 commits"
+ fleet-ci / test (212s)
+ fleet-ci / build (96s)
~ review: changes requested
> digital-ahmed: The list change is correct. The search index still uses the old name on line 88, so a search for the new name returns nothing. Please update the index and add a test that searches by the new name.
```

### The end-to-end loop

For projects that have an end-to-end test suite registered, the sweeper does more than read. It runs that suite against the head of the pull request. If the suite fails, the same agent diagnoses the failure, fixes it, pushes the fix to the same branch and runs the suite again.

That loop is bounded. It may go around **two** times. If the suite is still red after the second pass, the agent stops and escalates to the owner with its diagnosis. Results are remembered per commit, so an unchanged pull request is not tested again.

The bound is the important part. An agent allowed to "keep trying until it passes" will eventually make the test pass, sometimes by changing the test. Two honest attempts and then a written diagnosis is more useful than twenty attempts.

### Does the sweeper merge?

Here the book has to be careful, because the honest answer is "it depends on the repository, and the answer has changed over time".

As the script is written, the sweeper **may** merge a pull request that is clearly safe: green, free of conflicts, not a draft, following the repository's own flow. One repository runs with a setting that turns merging off entirely.

The policy around that ability has moved twice:

| When | The rule |
|---|---|
| Before 11 September | Auto-merge was allowed on some repositories. |
| 11 September | On repositories without branch protection, auto-merge had merged work nobody had read. New rule: review and report, never merge autonomously. |
| 4 October | For one family of repositories, a change that is reviewed, green and validated may be merged and deployed without waiting for Ahmed (chapter 15). |

::: note
Whether the sweeper is currently merging on the repositories it sweeps was not confirmed for this book. Treat merging as a per-repository policy that is still being tuned, not as a fixed feature.
:::

## Layer 3: the maestro's signed review

The strongest reading comes from the maestro that leads a project. It holds the project's context: it knows what was decided last week, which files are fragile, and what the change is supposed to achieve.

One exchange from 4 October shows what that looks like. CI had just been restored after an outage (the next chapters tell that story), and a list of twelve green pull requests was put in front of a lead maestro with the suggestion that they be merged. The maestro's progress file answered with this line:

> "green" is not reviewed ... I am not merging code I have not read.

Of the twelve, it held a review on two. So the real job was not "merge twelve". It was "ten reviews, then a merge". Five of those ten were security fixes, which made reading them more important, not less.

::: analogy
A newspaper's spell-checker can pass an article that is completely false. The spell-checker is necessary; nobody wants typos. But the editor's signature means something different: a person read this and stands behind it. CI is the spell-checker. Review is the signature.
:::

## The model rule

As documented in handoffs and in the earlier book, one rule appears in nearly every handoff as a hard rule: work that ships is built and reviewed on the strongest models only, never on the small fast one. The small model is fine for cheap chores. It is not allowed to approve something that goes to users.

## What review looks like from Ahmed's side

Put the layers together and look at them from the phone. Ahmed does not receive "PR opened" notifications. What reaches him is one of three things:

- A line on the lane saying a change landed, with the pull request number as evidence.
- One announcement from the sweeper in the project group, only when something is notable.
- A decision card (chapter 17), when a review found something only he can settle.

The reading happens without him. The judgement calls come to him already shaped as a choice.

::: key
A change is checked inside the sprint, read by a scheduled reviewer speaking as Digital Ahmed, and signed by the maestro that owns the project. The end-to-end loop gets two attempts and then escalates. Whether anything merges automatically is a per-repository policy that has moved over time.
:::

::: ahmed
One of my own maestros refused to merge twelve green pull requests because it had only read two. I did not teach it that sentence. I only wrote the rule that made it possible to say no.
:::
