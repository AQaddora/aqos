%% track: all
%% kicker: The example Ahmed uses to explain it
# One voice note, followed end to end

On the evening of 27 September 2026, at 19:47 UTC, Ahmed recorded one voice note in Arabic and sent it to a Telegram bot. This chapter follows that note from his phone to the machines, hop by hop. Later chapters open each hop and show the code behind it. Here you only need the shape.

## What he said

The note concerned one product that exists twice: as a web application and as an iOS app. In a single breath he asked for four things.

1. On **both** the web app and the iOS app, rename one country in the list and move it out of the "recommended countries" section. It should still be findable by search.
2. In a pop-up, an expand button was being covered by a check mark. Fix it so he can go full screen.
3. Check that some earlier requests on the admin dashboard had really been done.
4. "When you finish, send screenshots, send a TestFlight build, and promote to production."

Notice what kind of message this is. It is not a ticket. It has no headings. It mixes two platforms, a bug, a verification and a release instruction. A person on a development team would have to split it into pieces and hand each piece to whoever owns it. That splitting is called **dispatch**, and it is the heart of AQOS.

## The hops

```flow dir=v caption="The path of the 27 September voice note, part 1: from the phone to the lead session"
The phone | A voice note in Ahmed's private chat with the bot the team knows as Digital Ahmed.
The front door | A service on box-1 checks the sender, replies "transcribing your voice note...", and turns the audio into text.
The echo | The bot answers "heard:" followed by the start of the transcript, so he can see what it understood.
The queue | The transcript is written to a small queue: one row in a database, one line in a pickup file.
The pickup | A second small service types the line into the tmux session named `M-CONTROL`.
```

That is the way in. Up to this point nothing intelligent has happened: a sender was checked, audio became text, and text was carried to one particular session. The second half is where the request turns into work.

```flow dir=v caption="Part 2: from the lead session to the work, and back"
The split | M-CONTROL reads it and decides which session owns each part.
The dispatches | The iOS sprint gets the iOS half and the release steps. The web sprint gets the web half. The admin check goes to the session that owns the admin side.
The lane | Each dispatch is logged as one line of kind `assign` before work starts.
The work | Each session works on its own branch, opens a pull request, and reports a result.
The return | Screenshots reach Telegram first. Then the TestFlight build. Then the production step.
```

Two things happen at once in the middle of that picture, and they are what Ahmed means when he says "from one voice note". A session whose whole world is Swift and Xcode starts changing the iOS app. At the same moment a different session, whose world is a Next.js web project, starts changing the website. Neither knows the other exists. Both were given the same sentence about the country list, each in the form that fits its own code.

```cards cols=3 caption="One note, three owners"
[S-SHOP-SWIFT] The iOS sprint | Rename and move the country in the app. Fix the button under the check mark. Then the release ritual: screenshots, TestFlight, submit.
[S-SHOP-WEB] The web sprint | Rename and move the country on the website. Keep it findable by search. Open a pull request.
[M-SHOP] The owning maestro | Verify the earlier admin dashboard requests and report what is and is not done.
```

::: note
The voice note itself and the fact that it became work for an iOS sprint, a web sprint and an admin check are recorded in the system's command table. The exact wording M-CONTROL sent to each session that evening was not recovered for this book. The session names above are neutral placeholders.
:::

## Who did the splitting

This is the part people get wrong when they imagine the system. There is no clever routing algorithm that parses the sentence and matches keywords to sessions. The split is done by `M-CONTROL`, which is itself a Claude Code session with a written mission. The mission file tells it, in plain language:

- You are the single place Ahmed talks to.
- You do not do the work. You dispatch it, track it and report back.
- Answer in two or three lines, because he is usually on a phone.
- Keep a running picture in a status file.

So the intelligence of the split is a model following a job description. The reliability of the split is ordinary code: the tools M-CONTROL uses to send text to another session check that the text really arrived and was really submitted. Chapter 8 is about those tools.

## What came back, and the rule it left behind

The order of the return matters. Screenshots came to Telegram **before** any build was uploaded. That was not an accident, and later the same evening Ahmed typed it as a standing rule for that app: whenever there are updates, screenshots to Telegram first, then TestFlight, then submit, and confirm that every store language is still present on the signed build.

That rule now lives in a memory file that every session working on that app reads at start. Nobody has to be told again. You will see this pattern in every chapter: something is said once, in a hurry, by voice. The system turns it into a file. The file outlives the session that heard it.

## Why this is hard without a system

Try to imagine doing the same thing by hand. You would open a terminal on one machine and find the iOS session. You would type the iOS part. You would open another terminal, perhaps on another machine, find the web session and type the web part, slightly reworded. You would hope neither was in the middle of something. You would have to remember, tomorrow, that both were asked. And if one of them had silently hit a usage limit an hour earlier, you would not find out until you went looking.

Each of those small worries became a mechanism:

| The worry | The mechanism | Chapter |
|---|---|---|
| "Did it hear me correctly?" | The "heard:" echo | 6 |
| "Did my message reach the lead session?" | The pickup with a spool and a read-back | 7 |
| "Did the right session get the right part?" | Dispatch by ownership, with verified sending | 8 |
| "Will anyone remember what was asked?" | Handoff and steer files, the daily log | 9 |
| "What is each one doing now?" | The bus and the lane | 10 |
| "Is one of them stuck?" | Watchdogs, auto-switch, revive | 18 |

::: analogy
A newsroom works the same way. A reporter phones the desk from the street with a messy burst of information. The desk editor does not write the stories. She splits the call: one line to the photo desk, one paragraph to the sports writer, one question to legal. She writes each on the board so the next shift knows. The value of the desk is that nothing the reporter said falls on the floor.
:::

::: key
One voice note became two parallel pieces of engineering work plus a verification, and came back as screenshots, a test build and a release. The split was a judgement made by a lead session. Everything around the split is plain, checkable plumbing.
:::

::: ahmed
I talk the way I think: everything at once. I stopped trying to speak in tickets. The system's job is to turn my mess into clean work orders, and to tell me what it understood before it starts.
:::
