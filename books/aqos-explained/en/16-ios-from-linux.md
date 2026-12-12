%% track: dev
%% kicker: Why "send a TestFlight build" is not a small sentence
# Shipping an iOS build from a Linux fleet

In the voice note of chapter 2, Ahmed ended with "send a TestFlight build". Five words. On the web side, shipping is a poller and a server. On the iOS side there is an obstacle the fleet cannot code around: Apple requires that an app be **signed** before it can be uploaded, and signing can only happen on a Mac.

This short chapter explains how a fleet that mostly runs on Linux ships an iPhone app anyway, and how it borrows a very sensitive key without ever leaving it lying around.

## Two places, two kinds of work

The iOS sprint, `S-SHOP-SWIFT` in our example, runs on a Linux runner like every other sprint. There it edits Swift code, reads the project, and runs whatever can run on Linux. That is the thinking part of the job.

Building the real app, signing it and uploading it must happen on **the signing Mac**. That is the only machine holding the Apple signing identity, because such identities are tied to a Mac's keychain.

And there is a complication. The signing Mac is a personal machine. It is used for other things. It sleeps. It may be offline. Other people can physically be near it. Every design choice below follows from those facts.

```flow caption="Where each part of an iOS release happens"
Linux runner | The sprint edits the code and opens a pull request.
Two ssh hops | A wrapper command reaches the Mac through a relay on its private network.
The signing Mac | Build, sign with a temporary keychain, upload.
The store | TestFlight first. Public submission only with a separate permission.
```

## Reaching the Mac

A runner cannot connect to the Mac directly. A small wrapper command runs one shell command on the Mac through two ssh hops: from the runner to a relay host on the Mac's private network, and from there to the Mac.

Two details in that wrapper are worth knowing.

It encodes the command in base64 before sending it. A command passed through two shells, one after the other, has its quotes and special characters interpreted twice, and complex commands arrive mangled. Encoding it first means it arrives exactly as written.

It checks a state file first. If that file says the Mac is offline, the wrapper refuses to run unless forced. No point queueing ten attempts against a sleeping laptop.

## Lending a key for one command

To upload a build, a tool needs an App Store Connect API key. That key can publish software under Ahmed's name. The rule written in the code is that it "must NEVER live at rest" on a machine other people can physically touch.

So the key is not stored on the Mac. It is **lent**, by a tool called `asc-lease`, "for the length of ONE command".

```flow dir=v caption="How asc-lease lends the key"
Pipe it | The key travels over standard input through both ssh hops. It is never a command-line argument.
Write it privately | On the Mac it is written to a file only the owner can read, inside a temporary folder made for this one run.
Run one command | The upload command runs and uses the key.
Shred it | The file is destroyed on every way out: success, failure, Ctrl+C, or a dropped connection.
```

Why does it matter that the key is piped and not passed as an argument? Book 1 showed that `ps` lists running processes **with their arguments**, and that the shell keeps a history of typed commands. A key passed as an argument would be visible to anyone who ran `ps` at the right second, and might be saved in a history file. A key sent through standard input appears in neither.

There is also a rehearsal mode:

```term title="a runner"
$ asc-lease --check
```

It proves the whole path end to end (both hops, the temporary file, the cleanup) and uploads nothing.

::: analogy
A hotel does not give a locksmith a copy of the master key to keep. A manager walks him to the door, unlocks it, waits while he works, and locks it again when he leaves, whether he finished the job or was called away in the middle. The key was used. It was never handed over.
:::

## A keychain that exists for one run

Signing needs the signing identity, which lives in a keychain. The obvious choice is the Mac's normal login keychain. The ship script does not use it. It creates a **dedicated, temporary keychain**, unlocks it, signs from it, and destroys it at the end of the run.

And if the dedicated identity is missing, the script does not quietly fall back to the login keychain. Its comment is blunt:

> If the dedicated identity is missing, FAIL LOUD ... A silent fallback to the login keychain would defeat the entire point.

The same script contains a second line in the same spirit: "Do not report success on an upload we did not see accepted." By now you recognise the pattern.

## Waiting for a sleeping Mac

What if a build is ready and the Mac is asleep? A scheduled job, called the **arm** job, checks every ten minutes. Its logic has three branches:

- The Mac is asleep: do nothing.
- The Mac has just woken up: install whatever is needed and ship the staged upload.
- The upload already succeeded: stop checking.

The third branch is a courtesy to a personal machine. The comment says a personal computer should not receive six pointless ssh visits an hour forever.

After every build on that Mac, the fleet also shuts down the simulators and background build services it started. A memory note records the reason plainly: Ahmed uses that machine himself, so always clean up after.

## The release ritual

On the evening of the voice note, Ahmed typed a standing rule for this app. It is now a memory file, and every session that touches the app reads it. On every update, without being asked:

```flow caption="The release ritual for the iOS app"
Screenshots | To Telegram first, so he sees the change before anything is uploaded.
TestFlight | Build, sign and upload a test build.
Submit | Send it for store review.
Confirm languages | Check that the full list of store languages is present on the signed build.
```

The fourth step has a sharp detail. The check must be made on the **signed** package, not on the archive produced before signing, because "signing rewrites the bundle". Something correct before signing can be different after it.

Two past incidents made this ritual necessary. A release once shipped with some languages silently dropped. Another shipped with a map that did not work, because a token it needed was empty at build time.

## A real chain of events

The control log of 24 September records a small saga that shows why the fleet is strict about build numbers.

::: story 24 September: build 222, not 219
A build was archived with 206 tests and 0 failures. It was never uploaded: the Mac holding the signing key was offline. Two later builds were uploaded. The version finally went public under a different build number than several sessions believed. So the box's control sent one message to every lane working on that app: "IT SHIPPED AS BUILD 222, NOT 219. Update any state you hold that still says otherwise."
:::

Three sessions each held a slightly out-of-date belief. One broadcast corrected all of them. Without it, the next bug report mentioning "build 219" would have sent someone looking at the wrong code.

::: key
An iOS release is written on Linux and signed on one Mac. The fleet reaches that Mac through two ssh hops, lends the upload key for a single command and shreds it on every exit, signs from a keychain that exists for one run, and waits politely when the Mac sleeps. The release ritual is screenshots first, then TestFlight, then submit, then confirm the languages on the signed build.
:::

::: ahmed
That Mac is also where I rest. So the rule for my agents is the rule for any guest: do what you came to do, do not leave your keys on my table, and close the door behind you.
:::
