%% track: dev
%% kicker: When the inspector goes on strike
# Fleet CI: replacing GitHub Actions in a day

Book 2 explained continuous integration: every time code is pushed, a robot runs the tests and puts a green tick or a red cross on the commit. On GitHub that robot is called Actions, and the instructions it follows live in a workflow file inside the repository.

On 4 October 2026 that robot stopped working for every repository on Ahmed's account. This chapter is about what replaced it, in about fifteen hours, and how the replacement works.

## The day everything went red

::: story 4 October: the lock
GitHub locked Actions for the whole account over a failed payment. Every run died immediately with the status `startup_failure` and zero jobs. Nothing could go green, so nothing could merge. Ahmed's words that day: "we need all to work without GitHub as it is not accepting my payment method."
:::

There was a tempting half-fix. The fleet already had its own machines registered as self-hosted runners (Book 2, chapter 17). Surely jobs could just run there? They could not. In the words written at the top of the new tool: "the lock is on the account, not on minutes". The lock stopped runs from **starting**, wherever they were meant to execute. The self-hosted runner services are still installed on box-1. They sat idle.

So the question became: what does a CI system actually need from GitHub? The answer is surprisingly little.

1. The **steps to run**. Those are in the workflow file, which is just a text file in the repository.
2. **Machines** to run them on. The fleet has those.
3. A way to **show the result** on the commit and the pull request. GitHub has a plain API for that, called commit statuses, which is separate from Actions and was not locked.

The tool's opening comment says it in one sentence: "Commit statuses are a plain API and the boxes are ours: this runs the SAME steps the workflow file declares and reports them where the Actions check used to be."

::: analogy
Imagine the town's official building inspector goes on strike. You cannot get a certificate. But you already own a copy of the inspector's checklist, you have your own tools, and the town hall still accepts stamped forms at the front desk. So your own foreman walks the same checklist, item by item, and files the same form. He refuses to do anything that is not on the checklist. And he is not given the keys to the building.
:::

## The tool

`fleet-ci` is a single Python script of about 27 KB at `/opt/aqos/bin/fleet-ci`. It has three ways of being called.

```term title="box-1"
$ fleet-ci pr    <owner/repo> 107
$ fleet-ci ref   <owner/repo> main
$ fleet-ci batch <owner/repo> 101,104,107
# options: --workflow FILE  --job J  --box HOST
```

```cards cols=3
[pr] One pull request | Takes the main branch with that pull request merged in, tests it, and puts the status on the pull request's latest commit.
[ref] A branch or commit | Tests a branch such as `main` exactly as it is.
[batch] Several at once | Merges several pull requests onto main locally and tests them as ONE tree. Each of them gets the status.
```

## How one run works

```flow dir=v caption="fleet-ci pr, step by step"
Check out | Build the exact tree to test in a separate working folder, from a local mirror of the repository.
Announce | Post a `pending` status named `fleet-ci` on the pull request: "running on the fleet".
Choose workflows | Pick the workflow files that would have been triggered by this event: a pull request or a push.
Choose the box | A `runs-on` label maps to a box. For a remote box, copy the tree and the script over ssh and run there as the CI user.
Run the jobs | Interpret each job's steps. Each job runs in its own fresh copy of the code.
Report | One status per job, plus one roll-up status. Logs are kept on the fleet.
```

The fifth step is where the work is. The script contains what its author calls "a small interpreter for the subset of workflow syntax these repos use". It understands `run:` steps, environment variables at job and step level, `if:` conditions, working directories, the files Actions uses to pass values between steps, and `services:` such as a test database, which it starts as containers. It can evaluate the expressions inside `${{ }}`: comparisons, and/or/not, and functions like `always()`, `failure()`, `startsWith` and `contains`.

It does not try to be all of GitHub Actions. It covers what these repositories actually use.

## Three refusals that make it trustworthy

A home-made CI could easily become a way to fool yourself. Three deliberate limits prevent that.

### It skips only what is safe to skip

Workflow files contain `uses:` steps that call ready-made actions. Many of those only set up tools: check out the code, install Node, restore a cache, upload an artifact. On the fleet's boxes the tools are already installed, so those steps are skipped.

**Any other `uses:` step fails the job, loudly.** The script does not pretend an unknown step succeeded. In particular, it will never run a deploy action. CI on the fleet tests; it does not ship.

### Secrets are empty

On GitHub, a workflow can read stored secrets such as passwords and API keys. In `fleet-ci`, every secret resolves to an empty value. A test that needs a production password cannot get one. This is a strong safety property: no pull request, however cleverly written, can use the CI run to read a credential.

### Unknown values fail loudly

When the interpreter meets a value it does not know, it treats it as empty and prints a warning. The warning exists because of a specific bad afternoon: a value silently became an empty string, a checkout command received `""` as its target, and the result looked like an ordinary failing lint job. Someone could have spent hours "fixing" code that was fine.

## What you see on the pull request

From the outside, a pull request tested by the fleet looks almost the same as one tested by Actions. The checks section shows a line per job and one overall line.

```gh kind=check state=success title="Checks for commit a24ceb41" meta="reported as commit statuses by the fleet"
+ fleet-ci / test (473s)
+ fleet-ci / image-smoke (156s)
+ fleet-ci
```

A failing job says where it stopped. This second card is an illustration of the format:

```gh kind=check state=failure title="Checks for commit 9c1d22e0" meta="reported as commit statuses by the fleet"
+ fleet-ci / lint (41s)
- fleet-ci / test: failed at "Run unit tests"
- fleet-ci
```

The full logs are kept on the fleet under `/opt/aqos/state/fleet-ci/`, in a folder per repository and commit. The command's exit code is 0 for green, so other scripts, such as the deploy pollers in the next chapter, can use it directly as a gate.

The numbers in the first card are real. They are the first proof run from 4 October: 473 seconds for the main test job and 156 seconds for a job that builds the image and smoke-tests the database migrations.

## The watcher

Someone still has to notice that a pull request needs testing. That is a second small script, `fleet-ci-watch`, run from cron every two minutes for a repository. Each time, it:

- lists open pull requests that are not drafts;
- skips any whose latest commit has already been tested;
- marks a commit as seen **before** running it, "so a crash cannot turn into a loop";
- for a pull request that conflicts with the base branch, posts a failure status with a clear instruction: rebase, then it is gated automatically;
- runs `fleet-ci pr` on the rest, one at a time.

Its log is as plain as a log can be:

```term title="fleet-ci-watch log"
[2026-10-05T18:08:02Z] PR #107 a24ceb41: gating
[2026-10-05T18:13:03Z] PR #107 a24ceb41: GREEN
```

On the day of research one repository was wired to the watcher. For the others, maestros ran `fleet-ci pr` or `fleet-ci batch` by hand as part of their review work.

## Batches

The `batch` form deserves a second look, because it solves a problem Actions does not solve by default. Ten pull requests can each be green on their own and still break when merged together. A batch merges several onto main locally and tests the combined tree once.

The recommended use is batches of five to eight, with fixes and security changes first. If one pull request conflicts, the tool names it; that one is taken out, its author is asked to rebase, and the rest proceed.

## Grown, not designed

Look in the directory next to the script and you find six backup copies made within about fifteen hours, each named for the fix that followed it: one for the path to the GitHub tool, one for a Python environment, one for the job tree, one for the event payload, one for the run directory, one for the base reference.

Each backup is one real failure, found by running the tool on a real repository and fixed within the hour. Nobody sat down and designed `fleet-ci`. It was grown against reality, and the directory listing is its changelog.

## The longer story, and one warning

As documented in the earlier book, this was the last step of a longer move. Before the lock, CI had already left GitHub's paid hosted machines for self-hosted runners on the QA box, to stop paying per minute. That book also records that green CI had "lied three separate ways" in one quarter: a billing halt in which nothing was actually tested, a startup failure that showed up as "no checks", and an end-to-end suite quietly running against live production. Its conclusion applies to any CI, home-made or not:

> A green tick is a claim and not evidence.

::: note
Whether the billing lock still holds after 5 October 2026 is not known to this book. A memory file tells every session to check before assuming either way. Because `fleet-ci` reports under its own status name, it does not collide with the hosted checks.
:::

::: key
`fleet-ci` runs a repository's own workflow file on the fleet's machines and reports through plain commit statuses. It skips only harmless setup steps, fails loudly on anything it does not understand, gives tests no secrets, and never deploys. A watcher gates open pull requests every two minutes.
:::

::: ahmed
A payment failed and my whole delivery line stopped. Then I realised the checklist was mine, the machines were mine, and the only thing I had been renting was the stamp.
:::
