%% track: dev
%% kicker: A lead who picks up a hammer stops answering the phone
# A lead who does not do the work

Ronza's message arrived at the worst possible hour for it, in one breath.

```text title="state/ronza-message.txt"
the chair isnt moving. can we do 15 percent off till the end of the
month? show it on the page, old price crossed out maybe and a line
saying when it ends. adam says the prices come from the server?? not
sure. dont touch the lamp
```

Adam read it twice. That message is one sale and at least two jobs. The data has to change, and the page has to show it. If one session did both, its context would fill up with both. If two did it, each would have to guess what the other was building.

Book 5 has a person for this moment, and she does not treat anyone. It compares the lead session to a triage nurse: she listens to a confused description, decides who owns which part, and writes the referral clearly enough that the specialist does not have to start again.

This chapter puts a lead above two sprints, and gives them one file to agree on.

## A mission, not an algorithm

The fleet's lead is `M-CONTROL`. Book 5 Chapter 8 says what makes it the lead: a file, read when it starts, that tells it to dispatch, track and report, and never to do the work. The split is a judgement made by a model following one principle, **routing by ownership**: every part of a request goes to whoever owns that piece of the product.

Book 5 also records a second mechanism, a coded fan-out that parses fixed headers into assignments. It exists and has tests. No evidence was found that the daily dispatches go through it. We build the daily path, which is a session and a file.

The doctrine has the sentence, dated 24 September 2026:

> CONTROL steers. It does not execute. When CONTROL finds itself doing the work, it has already failed.

A session writing code fills its context with code. A session that only reads reports and writes instructions keeps a clear head. Our lead has no copy of the shop at all, which makes the rule easy to keep.

```markdown title="From ~/loop/state/M-RONZA-MISSION.md"
# Mission: M-RONZA

You are the lead for Ronza's shop. You do not do the work.

- You never edit the shop. You have no copy of it. You read, split,
  write briefs, launch, and track.
- Split every request by ownership:
  PAGE owns index.html, main.js, styles.css.
  API owns serve.js and everything under api/.
  Tests: each sprint adds its own file under tests/.
- When a request has two halves, write one contract file first.
  Exact URLs, exact fields, exact example values, what each side does
  when the other fails. Both briefs point at it. Neither sprint
  changes it. A sprint that finds a fault in it writes the fault in
  its status file and reports a note, and you decide.
- Start each sprint with: launch S-RONZA-<TOPIC> <brief-file>
- Keep state/M-RONZA-STATUS.md current: who has what, what landed.
- Answer in three lines at most.
```

The lead runs in `state/`, with a short allow list: `launch`, `report`, `steer`, `tail`, reading and writing. It has no `git` at all, so "does not do the work" is enforced by the tool list as well as by the words.

## One thing to fix first: ports

`launch` gives each copy its own port, and you saw that line in Chapter 8. Here is why it is there. Before it existed we ran `check.sh` in two copies at once, both on port 8191. Copy B was broken on purpose: we had changed the label the contact test looks for.

```term title="Two copies, one port"
$ # in work/B, while work/A is checking
$ ./check.sh | tail -2
  5 passed (18.6s)
check finished with exit code 0
$ cat server.log | head -1
node:events:497
```

A broken copy passed five tests from five, with exit 0. Its own server had died on the busy port, and `check.sh` carried on against the server from copy A. So it tested the wrong code, and the exit code was perfect. This is the worst kind of failure in a loop, and it is why "green" needs a question after it: green for which commit? Part Three builds the answer. For now, one port per copy.

## The contract

We sent the lead one line pointing at its mission and Ronza's message. It went looking for `launch` in `~/bin` and `/usr/local/bin`, outside the project. We answered No at the prompt and steered it: the tools are on your `PATH`, stay under `~/loop`.

Then it did not split. It launched one sprint, `S-RONZA-SALE`, for the page only, and said it would decide about the server later. The sprint wrote the sale price straight into `index.html`, worked out by hand: `<s>1,890.00 ILS</s>` and `1,606.50 ILS`. We stopped it before it pushed.

The mission said to split by ownership, and a model reading a mission can still decide that a request has one owner. That is the price of a judgement over an algorithm. So the mission gained a line, and we started a new lead from the files.

```markdown title="Added to ~/loop/state/M-RONZA-MISSION.md"
- A price is data, and API owns it. The page never computes a price.
  So a sale always has two halves.
```

Before it launched anything this time it wrote the contract. The file is long, so here is the core of it.

```markdown title="From ~/loop/state/SALE-CONTRACT.md, written by M-RONZA"
# Contract: SALE (15 percent off the chair until 30 November)

Owner of this file: the lead (M-RONZA). Neither sprint changes it.

## The one endpoint
GET /api/sale. Always answers 200 with JSON.

Sale running:
{ "sale": { "ends_on": "2026-11-30",
            "ends_text": "Sale ends 30 November",
            "items": { "chair": { "was_text": "£120.00",
                                  "now_text": "£102.00" } } } }
No sale: { "sale": null }

## Rules for the fields
- items holds only products on sale. The lamp is never a key.
- was_text and now_text are display strings. The page shows them as
  they are and never does arithmetic on them.
- now_text is always 85 percent of the normal price.
- The sale is off once today is after ends_on.

## What each side does when the other fails
- Page, when /api/sale is slow, not 200, bad JSON or the network
  fails: normal price, no sale line, no error for the customer.
- API, when the sale data cannot be read: { "sale": null } with
  status 200. It never answers 500 for this.
```

Look at what that file settles. Each side knows the exact field names without ever speaking to the other. Each side knows what to do when the other is missing, and that matters because they will finish at different times. The sentence about arithmetic is a decision that would otherwise have been made twice, perhaps differently.

The lead also picked up three things without being told. Its "Customer words" section said "no exclamation marks", so the memory from Chapter 9 reached the lead and through it both briefs. It sent the time zone to the API sprint as a question: the contract asks that sprint to write down the zone it uses, and the sprint chose `Asia/Jerusalem` and said in its status file that this was its own choice. And it made an assumption. "The end of the month" became 30 November, and it did not ask. That one was easy, and it was correct for the date we ran it. It is still a decision, so it belongs in the file where Ronza can see it, and it is.

Read the example values again, though. The contract says pounds, in a shop that sells in shekels. The mission says the price is data and the API owns it, so no sprint was misled, and the page shows `1,606.50 ILS`. Nobody caught that line. In a looser contract it would have been a bug.

Book 5 Chapter 9 has the real version of this: on 5 October one contract file kept a web half and a Swift half aligned across two machines, and when the Swift sprint found a fault in one line it sent the finding back through the lead and did not quietly build something else.

## Three sessions

Then the lead wrote two briefs and launched two sprints.

```term title="The lane, one request becoming two tasks"
$ cat logs/lane.log
11:20 note   [shell] Ronza's sale message handed to M-RONZA
11:21 assign [M-RONZA] S-RONZA-SALE on task/sale: 15 percent off
             the chair until end of month
11:26 note   [shell] Adam: one sprint was wrong, the sale has two
             owners. Started the lead again
11:27 assign [M-RONZA] S-RONZA-SALE-API on task/sale-api: the
             server side of 15 percent off the chair until 30
             November
11:28 plan   [S-RONZA-SALE-API] Starting SALE API: reading
             contract, serve.js, api/ and checks
11:28 assign [M-RONZA] S-RONZA-SALE-PAGE on task/sale-page: show
             the 15 percent off the chair on the page
11:28 plan   [S-RONZA-SALE-PAGE] Sale on the chair card:
             data-product hook, /api/sale fetch with fallback,
             strike-through price, end line, own tests under
             tests/sale-page.*
11:30 result [S-RONZA-SALE-API] SALE API pushed to task/sale-api
             (0330187); check.sh exit 0, 11 passed; no server-side
             chair quote or charge found, noted; status file
             written
11:32 result [S-RONZA-SALE-PAGE] Sale shown on chair card, pushed
             task/sale-page (c5a2e68). Check 1 red: 404 /api/sale
             until task/sale-api lands. Status:
             state/S-RONZA-SALE-PAGE-STATUS.md
11:32 error  [S-RONZA-SALE-PAGE] check 1 (shop.spec 'page loads
             with no errors') fails: 404 /api/sale, server route
             is on task/sale-api not merged; decision needed
```

The `assign` lines are stamped `[M-RONZA]` because `launch` ran inside that session and `report` asked `tmux` where it was. Dates are trimmed to fit.

It took more than one try to get a lane you could believe. On an earlier run of this chapter our own lab wrapper stripped a `tmux` variable, and two `assign` lines came out stamped with the wrong session's name. That was our fault and not the script's, but a lane that lies about who spoke is worse than none, so we stopped all three sessions by PID and started again.

Look at what survived that. The contract and both briefs were on disk. The new lead read its mission and status files, and launched from them. Chapter 6's lesson did the work: the session is the worker, the file is the job. We lost a few minutes and no thinking.

And this was not unattended. In the run above the lead stopped at a prompt six times and the sprints six times between them, mostly for chained commands that no allow line matched. A small script of ours stood in for Adam at the prompts: it said Yes to anything that stayed inside the lab, stopped on anything else, and logged each answer. The fleet runs its work unattended, and that is earned one allow line at a time. Ours is not there yet, and we would rather show the count.

## Where the halves met

Each sprint's result covers only its own half. The API sprint was green on a server nobody had shown to the page. The page sprint's sale tests used a made-up `/api/sale`, and the real page failed check 1 with a 404, because the route it needed was on the other branch. It said so as an `error`, which was honest and exactly right. So far nobody had shown the page the real server. This is the question that decides whether the split worked, and neither sprint could answer it.

Adam merged both branches into a throwaway copy, with no agent involved.

```term title="The two halves in one copy"
$ git merge --no-edit origin/task/sale-api
$ git merge --no-edit origin/task/sale-page
$ ./check.sh > check.txt
```

```text title="The end of check.txt"
  1 failed
    tests/shop.spec.js:35:1 › the page looks the same as last time
  21 passed (56.7s)
check finished with exit code 1
```

Two merges, no conflicts. The ownership split in the mission is why: no file was touched by both, and each sprint had its own test file. The 404 had gone, and check 1 passed. The one red line is the screenshot, asking the question it always asks. A check is real, and it still does not prove the point, so we started the real server and read the cards with Playwright at phone width.

```text title="Each card, read from the running page at 360 pixels"
Oak reading chair | 1,890.00 ILS 1,606.50 ILS | Sale ends 30 November | Add to cart
Brass desk lamp | 1,250.00 ILS | Add to cart
Clay vase | Sold out | 340.00 ILS | Add to cart
sale line right edge 312
```

They met at the first attempt. `1,606.50 ILS` came from the server as a string, the lamp was untouched, and the sale line stayed on the screen. Ronza looked at the page and said yes, Adam refreshed the baseline, and the check passed all 22. Neither sprint found a fault in the contract that stopped the work, so nothing went back to the lead.

One clean run on a small contract shows the method can work. It does not show that it always will, and a contract with one address has few places to go wrong. Keep Book 5's 5 October story in mind, where the contract itself had a bad line.

## The lead's last message

A sprint's `result` goes to the lane and not to the lead, so the lead does not know anything has landed until someone tells it. We steered it to read the lane, and it ran past its three-line limit, with what was on branches and what was left for Ronza.

```text title="From M-RONZA, ending"
The sale is built on two branches, neither merged.
Ronza needs to decide three things:
1. Is 15% off the chair (1,890.00 ILS to 1,606.50 ILS, ending 30
   November, Asia/Jerusalem time) right, and is the sale go-live?
2. There is no cart or checkout on the server, so the sale price is
   shown but would not be charged. Does she want that built as
   separate work?
3. Should task/sale-api merge first so check 1 goes green? That
   merge is Adam's call, not hers.
```

The second question is the one nobody had thought of, raised by the sprint that hit it and carried up by the lead. And the third one knows whose it is. The merge stayed Adam's, and he made it.

::: try
1. Take a change that crosses two files with different owners. Write the contract yourself first, and include what each side does when the other is missing.
2. Start a lead with a mission file and no copy of the code. Give it no `git` tools.
3. Launch two sprints from it, and read the whole job from `tail`.
4. Merge both into a throwaway copy, and test against the real server and not the mocks. Write down where they met or did not.
:::

::: key
A lead reads, splits by ownership, writes briefs and tracks. It has no copy of the code. When a request has two halves, one contract file comes first, and each side works from it alone. Each `assign` goes on the lane. Each half's green tick proves only that half, so the real test is the two together, against the real server, run by someone who wrote neither.
:::
