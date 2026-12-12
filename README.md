# AQOS

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

A small operating system for running a fleet of AI coding agents with one human in charge.

AQOS came out of a real fleet: a few Linux servers running dozens of Claude Code and Codex threads for several
organisations at once, steered by one person from a phone. Most of what it does is boring on purpose. A queue so
builds don't take down the box you steer from. One progress line per agent instead of a flood. Decisions that
arrive as one card with a recommendation. A shared knowledge base so agents stop relearning the same lesson.

## What's here

| folder | what it is |
|---|---|
| [bin/](bin/) | The tools: `aqos-heavy`, `aqos-guard`, `aqos-priority`, `aqos-report`, `aqos-decide`, `aqos-kb`, `aqos-hygiene`, `aqos-notes-relay`. Python 3.10+ stdlib and bash, no dependencies. |
| [config/](config/) | `aqos.example.env` (every setting, with its default) and example JSON for priorities, accounts, boxes, places and pages. |
| [skills/](skills/) | Claude Code skills any developer can use: usage limits, shipping iOS to TestFlight, writing that doesn't read as AI, image and model gateways, heavy jobs, reporting and decisions. Plus credits and links to the skill sets we use from others. |
| [doctrine/](doctrine/PRINCIPLES.md) | The fleet's rules as principles, each with the reason it exists. |
| [docs/](docs/architecture.md) | How the pieces fit. |
| [books/](books/) | Two books in English and Arabic: *AQOS Explained* and *The Loop Explained* (CC BY 4.0). |
| [tests/](tests/) | Unit tests for every tool. |

## Quick start

```bash
git clone https://github.com/AQaddora/aqos && cd aqos
export PATH="$PWD/bin:$PATH" AQOS_HOME="$HOME/.aqos"

aqos-report post ops "hello from the fleet" --key demo-progress   # file backend: ~/.aqos/reports/ops.md
aqos-kb put "Builds run on build-1" --category DOCTRINE <<< "Steering boxes never build."
aqos-kb now
aqos-decide ask first-card "Ship on Friday?" "Yes" "Wait for Monday" --rec B
aqos-heavy --status
```

To send reports to Telegram, set `AQOS_REPORT_BACKEND=telegram`, `AQOS_TELEGRAM_TOKEN_FILE` and
`AQOS_TELEGRAM_CHAT_ID` (see `config/aqos.example.env`). To run heavy jobs on another machine, set
`AQOS_BUILD_HOST` to an ssh host that has AQOS installed.

Install the skills:

```bash
mkdir -p ~/.claude/skills && cp -r skills/*/ ~/.claude/skills/
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Run them on a build box (or through `aqos-heavy`), not on the machine your agents steer from.

## Principles in one breath

One owner per thing. Steering boxes never build. Never kill, renice. Ask before anything irreversible, decide
everything else. Every question comes with a recommendation. The knowledge base is the memory. Report in one place,
once. Secrets stay in the vault. The full list, with reasons: [doctrine/PRINCIPLES.md](doctrine/PRINCIPLES.md).

## Licence

AQOS is licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution. Code files
carry an `SPDX-License-Identifier: Apache-2.0` header.

Third-party material keeps its own licence:

| path | origin | licence | compatible with Apache-2.0 |
|---|---|---|---|
| `books/` | written for this project | CC BY 4.0 (book text; see [books/LICENSE](books/LICENSE)) | yes, separate content licence |
| `skills/humanize-writing/` | derived from [haidrrrry/humanize-ai-writing](https://github.com/haidrrrry/humanize-ai-writing); upstream notice in [its NOTICE.md](skills/humanize-writing/NOTICE.md) | MIT (upstream part) | yes |

Skill sets listed in [skills/README.md](skills/README.md) (superpowers, Matt Pocock's skills, HyperFrames,
Anthropic's skills) are linked, not included.
