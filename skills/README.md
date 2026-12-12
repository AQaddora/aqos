# Skills

Claude Code skills that come with AQOS. Each folder is one skill: a `SKILL.md` with `name` and
`description` front matter, then the instructions. Claude loads a skill when its description
matches the task.

| Skill | What it is for |
|---|---|
| [`hit-a-limit`](hit-a-limit/SKILL.md) | Work out which Claude usage limit you hit (per-model, 5-hour, weekly), how long to wait, and how to carry on |
| [`ios-ship`](ios-ship/SKILL.md) | Ship an iOS app (xcodegen Swift or Expo) to TestFlight from GitHub Actions macOS runners; the traps that each cost a run. Example workflow in `ios-ship/examples/` |
| [`humanize-writing`](humanize-writing/SKILL.md) | Write prose, in English and Arabic, that doesn't read as machine-written |
| [`image-gateway`](image-gateway/SKILL.md) | Generate images through a self-hosted OpenAI-compatible gateway, with a fallback provider |
| [`browser-session-gateway`](browser-session-gateway/SKILL.md) | Integration guide for a private, keyed gateway with an official API first and an optional web-session fallback. Guide only; read its terms-of-service note first |
| [`heavy-jobs`](heavy-jobs/SKILL.md) | Keep builds, tests, browsers and renders off steering boxes; send them through `aqos-heavy` |
| [`report-and-decide`](report-and-decide/SKILL.md) | Report progress, hand over deliverables and ask for decisions without flooding the operator; uses `aqos-report` and `aqos-decide` |

## Install

Copy or symlink the folders you want into `~/.claude/skills/` (all projects) or a project's
`.claude/skills/` (one project):

```bash
# everything, as symlinks, so a git pull updates them
mkdir -p ~/.claude/skills
for d in /path/to/aqos/skills/*/; do ln -sfn "$d" ~/.claude/skills/"$(basename "$d")"; done

# or copy one
cp -r /path/to/aqos/skills/hit-a-limit ~/.claude/skills/
```

`heavy-jobs` and `report-and-decide` refer to tools in this repo's `bin/`. Put `bin/` on your `PATH`
before using them.

## Skills we use from others

We use these alongside our own. They are linked, not copied; install them from their sources.

| Repository | What it is | Licence |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | Process skills: brainstorming, planning, TDD, debugging, code review, parallel agents | MIT |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Engineering skills: TDD, interface design, domain modelling, QA, refactor plans | MIT |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Make and render video from HTML compositions | Apache-2.0 |
| [anthropics/skills](https://github.com/anthropics/skills) | Anthropic's example and document skills, published as the `anthropic-agent-skills` plugin marketplace | No repo-wide licence; licensed per skill (see each skill's `LICENSE.txt`; many are Apache-2.0) |

Thanks to their authors.

## Licence

The skills written for AQOS are under this repository's licence, Apache-2.0. `humanize-writing` adapts
[haidrrrry/humanize-ai-writing](https://github.com/haidrrrry/humanize-ai-writing) and keeps its
upstream MIT notice in [`humanize-writing/NOTICE.md`](humanize-writing/NOTICE.md).
