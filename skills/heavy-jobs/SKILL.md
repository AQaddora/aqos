---
name: heavy-jobs
description: Use before running any build, compile, type-check, test suite, docker build, headless browser (Playwright, Puppeteer) or render from an agent session. Steering boxes never run heavy work; send it through aqos-heavy to a build box, or let the PR's own CI do it.
---

# Heavy jobs go to the build box

Steering boxes run agent sessions and nothing else. Builds, compiles (`tsc`, `go build`,
`xcodebuild`), test suites, `docker build`, headless browsers and video renders go somewhere else.

This rule exists because one build on a small steering box starved everything on it: the operator's
remote connection froze and the box nearly went down. A few hours later every lane moved its builds
to the same build box at once, and that box drowned too. So there is one queue.

## What to do

1. Check whether CI already runs the step. If the repo's GitHub Actions (or other CI) runs the tests
   or the build on a pull request, push and read the checks instead of running it yourself:
   `gh pr checks <pr>`. CI that already runs the step is the cheapest build box you have.
2. Otherwise run it through the queue:
   ```bash
   aqos-heavy -- npm test
   aqos-heavy "npm ci && npm run build"
   aqos-heavy --status          # queue and slots on the build box
   ```
   From a steering box it syncs your work tree to the build box, runs the command there in the global
   queue at idle priority with CPU and memory caps, streams the output back and brings changed files
   home. On the build box itself it runs locally, still through the queue.
3. Wait your turn. The queue runs a small number of jobs at once and starts one only when load, free
   memory and free disk allow it. Exit 75 means the build box stayed busy or unreachable; try later
   or report it. Don't route around the queue.
4. Renders and platform-specific jobs (iOS, Windows) go to the machine or CI that has that platform:
   iOS through macOS CI (see the `ios-ship` skill), Windows jobs to a Windows box with its own tools.

## Never

- Never run heavy work directly on a steering box, "just this once".
- Never kill someone's process to make room, and never kill by pattern (`pkill node`). If something
  heavy is running where it shouldn't, renice it to idle (`renice -n 19 -p <pid>`, `ionice -c3 -p <pid>`),
  tell the lane that owns it to move it, and report.
- Never leave a box overloaded and walk away. Lower the priority, move the job, report what you did.
