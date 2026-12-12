%% track: devops
%% kicker: Ask the running copy
# Deploy on green

Ronza said yes to the banner. Adam merged it. His deploy script printed `switched to b4ad5f09` and exited 0, and he closed the laptop.

Ronza opened the staging shop on her phone. No banner.

She refreshed. She tried her laptop. Then she sent Adam the sentence he had taught her in Book 3, and it was a good one: "On staging, the sale banner is not there, on phone and laptop, since your merge."

"But it deployed," Adam said. "It said so."

This chapter is about that sentence. Everything before it has been about whether a change is good. Now the change is good, and the question is simpler and harder: is it actually running?

## Pollers, and the best warning in the fleet

Book 5 calls the tool a **poller** (Chapter 15): a small scheduled script that wakes up every few minutes, asks one question, "is there a new commit on the deploy branch?", and if so carries it all the way to a running application. Here is the cleanest example in the fleet, as it stood on the day Book 5 was researched.

```flow dir=v caption="One tick of a fleet poller, from Book 5"
New commit? | Compare the newest commit on main with the one recorded as live.
Is it green? | Run the repository's own test job.
Build | Build the image, with the commit id baked inside it.
Push | Push it to the registry and note its digest.
Deploy | On the app host, deploy from that image, by digest.
Prove it | Ask the live site's health address which commit it serves.
Remember | Record the commit as live. Post a `deploy` line.
```

If any step fails, the commit is not live and the lane says so. If the same commit fails twice, it is parked: no more tries until a newer commit arrives. A broken commit is not rebuilt every two minutes all night.

Another poller carries the sentence this chapter is built on:

> Never trust [the build script's] exit code. The [platform] once went green for weeks while prod served old code; this is exactly the check that catches it.

For weeks, every deploy reported success, and users were looking at old code. The only reliable test of a deploy is to ask the running application what it is.

## Ours is smaller, on purpose

The fleet deploys images by digest, a fingerprint of the exact bytes, so that what was tested is what runs. We use a folder named by commit under `releases/<sha>/`. That is **our simplification** and not how the fleet does it. A folder can be edited after it is built, and a digest cannot. For one small shop on one server it is a fair trade, and when you outgrow it, Book 5 Chapter 15 shows where to go.

One poller's comment is worth copying as a habit: "There is NO staging hop, because [the workflow] has none ... I did not invent one." The script mirrors what the repository actually does. Our staging copy exists because Ronza's shop needs somewhere safe to learn this, on its own port. Nothing in this book deploys to production. Chapter 21 covers who decides that.

The one thing we cannot simplify is the proof. The application has to know its own commit. So the build writes a file, and the server reads it once when it starts:

```javascript title="serve.js, the two additions"
// The build writes this file. Read once, at start, and never again.
const COMMIT = fs.existsSync(path.join(__dirname, "COMMIT"))
  ? fs.readFileSync(path.join(__dirname, "COMMIT"), "utf8").trim() : "unknown";

  if (url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ commit: COMMIT }));
  }
```

"Read once" matters. If the server read `COMMIT` on each request, it would report whatever the folder says now, and that may not be what the process is running. Book 5 quotes a comment about the same trap, on why that script checks this field and not the host's own idea of the current revision: checking the other field "would pass on the wrong thing".

## The poller

```bash title="bin/deploy-poll"
#!/bin/bash
# deploy-poll: one tick. New commit, green, build, switch, prove.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
STATE=$LOOP/state
STAGING=http://127.0.0.1:${STAGING_PORT:-8290}

git -C "$SHOP" fetch -q origin \
  || { report error "deploy-poll: cannot reach the remote"; exit 0; }
SHA=$(git -C "$SHOP" rev-parse origin/main)
LIVE=$(cat "$STATE/deployed-sha" 2>/dev/null)
SHORT=${SHA:0:8}

[ "$SHA" = "$LIVE" ] && exit 0
[ -f "$STATE/parked-$SHA" ] && exit 0

not_deployed() {  # not_deployed <why>: count it, park it on the second
  COUNT=$(( $(cat "$STATE/tries-$SHA" 2>/dev/null || echo 0) + 1 ))
  echo "$COUNT" > "$STATE/tries-$SHA"
  report error "shop@$SHORT NOT deployed (attempt $COUNT/2): $1"
  [ "$COUNT" -ge 2 ] && touch "$STATE/parked-$SHA"
  exit 0
}

# Green? The same check.sh, on this exact commit.
Q=$LOOP/qa/$SHA
mkdir -p "$Q"
[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || "$LOOP/bin/qa-specs" "$SHA" "$Q/specs"
[ "$(cat "$Q/specs")" = 0 ] || not_deployed "check failed"

# Build: one folder per commit, with the commit written inside it.
R=$LOOP/releases/$SHA
if [ ! -d "$R" ]; then
  mkdir -p "$R"
  git -C "$SHOP" archive "$SHA" | tar -x -C "$R"
  echo "$SHA" > "$R/COMMIT"
fi

# Switch. Its exit code is recorded and not believed.
"$LOOP/bin/deploy-step" "$SHA" || not_deployed "deploy step failed"
sleep 1

# Prove it: ask the running copy which commit it is serving.
SERVED=$(curl -s --max-time 5 "$STAGING/health" | jq -r .commit 2>/dev/null)
[ "$SERVED" = "$SHA" ] || not_deployed "health reports ${SERVED:0:8}"

echo "$SHA" > "$STATE/deployed-sha"
report deploy "[staging] shop@$SHORT live, health reports this commit"
```

Read the end of it. `deployed-sha` is written last, and only after the running copy has named this exact commit. A success from `deploy-step` gets a commit nothing at all. The memory of what is live is a record of proof, not a record of attempts.

The script keeps Book 5's failure line in the same shape, `NOT deployed (attempt 1/2)`, with a reason.

## T8: a deploy that lied

Here is Adam's first `deploy-step`. It looks fine. A release is a folder, `current` is a link to a folder, so move the link.

```bash title="bin/deploy-step, first version"
#!/bin/bash
# deploy-step <sha>: first version. Point staging at the new release.
LOOP=${LOOP:-$HOME/loop}
ln -sfn "$LOOP/releases/$1" "$LOOP/releases/current"
echo "switched to ${1:0:8}"
```

We started the staging copy by hand from `releases/current` and ran one tick on the commit it already held. That proved the happy path.

```term title="The first tick, and the proof"
$ curl -s localhost:8290/health
{"commit":"9fbece0dd150b829a3117d985a4a27ef9de0850a"}
$ deploy-poll
switched to 9fbece0d
$ tail -n 1 logs/lane.log
12:46  deploy  [staging] shop@9fbece0d live, health reports
this commit
```

Then Adam merged T7 and pushed. A person merged that, as a person always does in this book. Next tick:

```term title="T8, three ticks"
$ deploy-poll
switched to b4ad5f09
$ echo $?
0
$ deploy-poll
switched to b4ad5f09
$ deploy-poll
$ tail -n 2 logs/lane.log
12:47  error   shop@b4ad5f09 NOT deployed (attempt 1/2): health
reports 9fbece0d
12:47  error   shop@b4ad5f09 NOT deployed (attempt 2/2): health
reports 9fbece0d
```

The step printed `switched to b4ad5f09`, twice, and exited 0, twice. The health address said `9fbece0d` both times. The third tick said nothing, because the commit was parked.

Adam went and looked at the evidence:

```term title="What the link said, and what the shop said"
$ readlink releases/current | tail -c 41
b4ad5f0980c60e5d10da323cab71c4feba685bc3
$ curl -s localhost:8290/health
{"commit":"9fbece0dd150b829a3117d985a4a27ef9de0850a"}
$ curl -s localhost:8290/ | grep -c sale-banner
0
```

The link was right. The file system said the new commit was in place. If anyone had checked the deploy by looking at the link, they would have gone home happy. The last line is Ronza's complaint, as a number: zero banners on the running shop.

The reason is a small one. When Node starts `serve.js`, it resolves the link to a real folder, and `__dirname` stays that real folder for the life of the process. Moving the link does nothing to a server that is already running. That running process was the old release, and it stayed the old release.

This is Book 5's weeks of green in miniature. We planted the omission, on purpose, and the check caught it in one tick. The exit code would never have told us. Without the health line, Adam's poller would have written `deployed-sha` and shown a green line for as long as anyone cared to look.

## The fix

The running process has to be replaced. The new `deploy-step` stops the old server by the number it saved, waits until it has really gone (Chapter 17's lesson), and starts the new one.

```bash title="bin/deploy-step"
#!/bin/bash
# deploy-step <sha>: start the new release, stop the old one by its PID.
LOOP=${LOOP:-$HOME/loop}
PIDFILE=$LOOP/state/staging.pid
PORT=${STAGING_PORT:-8290}

OLD=$(cat "$PIDFILE" 2>/dev/null)
if [ -n "$OLD" ] && [ -d "/proc/$OLD" ]; then
  kill "$OLD"
  while [ -d "/proc/$OLD" ]; do sleep 0.2; done
fi

ln -sfn "$LOOP/releases/$1" "$LOOP/releases/current"
cd "$LOOP/releases/current" || exit 1
PORT=$PORT nohup node serve.js >> "$LOOP/logs/staging.log" 2>&1 &
echo $! > "$PIDFILE"
echo "switched to ${1:0:8}, pid $!"
```

Stop by PID. Never `pkill node`. On a shared machine a kill by name reaches other people's work, which is what Book 3 Chapter 20 said.

A parked commit stays parked until something changes. Book 5's poller waits for a newer commit. Here the commit was fine and the tool was wrong, so Adam lifted the park by hand, deliberately, by deleting the two marker files. That is a person's decision, and it should feel like one.

```term title="T8, proved"
$ rm state/parked-b4ad5f09* state/tries-b4ad5f09*
$ deploy-poll
switched to b4ad5f09, pid 4023807
$ tail -n 1 logs/lane.log
12:50  deploy  [staging] shop@b4ad5f09 live, health reports
this commit
$ curl -s localhost:8290/health
{"commit":"b4ad5f0980c60e5d10da323cab71c4feba685bc3"}
$ curl -s localhost:8290/ | grep -c sale-banner
1
$ deploy-poll
$ echo $?
0
```

One banner. The last tick did nothing and wrote nothing, because the live commit and the newest commit now match.

That was our second try at this fix, and the first one is worth a line. `deploy-step` printed a new PID and exited 0, and the health address still named the old commit. When we had started the staging copy by hand we had saved the number of a small wrapper shell and not of Node, so the step stopped nothing, and the new server died on the busy port. The health line caught our own mistake, in the same tick, the same way. We read the real number from `ss -ltnp`, stopped that process, and ran it again.

Ronza refreshed her phone. There it was.

## Leaving it running

The crontab line has the same shape as Chapter 19's, for the same reasons. Book 5 says the same of the fleet's pollers: the cron line starts with `flock`, so if a deploy runs long, the next ticks skip. We did not install this on the lab box, and we ran each tick by hand.

```text title="The crontab line, on your own server, not run here"
*/3 * * * * flock -n /home/qa/loop/state/deploy.lock /home/qa/loop/bin/deploy-poll >> /home/qa/loop/logs/deploy.log 2>&1
```

The chapter gives you the machine, and it does not yet give you the permission. `deploy-poll` here ships anything that reaches `main` to a staging copy. Which things may go further without you is a decision and not a script, and that is the next chapter.

::: note AQ Builder
I use this to prove a deploy: I ask the live health address which commit it serves, and the commit is not recorded as live until it names this one.
:::

::: try
1. Add a `/health` to your own project that reports a commit written at build time.
2. Write a deploy step that exits 0 and changes nothing. Does your poller catch it?
3. Make a commit fail twice and see it park. Then decide how a person lifts the park, and write that down.
:::

::: key
A deploy is proved by asking the running copy which commit it serves, and by nothing else. The exit code and the link both said yes while the old code ran. `deploy-poll` records a commit as live only after `/health` names it, and parks a commit after two failures.
:::

::: ahmed
The frightening deploy is the rare one. Deploy once a month and each one carries a hundred changes, and you do not know which of them broke what. Deploy ten times a day and each one carries one small change. Make it boring.
:::
