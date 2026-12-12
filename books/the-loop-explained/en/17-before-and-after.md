%% part: Part Three: For Professionals | The loop on a server. Pictures that reach the person who decides, checks that start on their own, and a deploy that proves itself.
%% partkicker: TRACK THREE
%% track: devops
%% kicker: Judge the change, not the code
# Before and after

Adam rented a small Linux server that week. Ronza did not ask what kind. She has never read a diff and has no plans to start, and until now that meant one thing: when Adam said a change was ready, she took his word for it.

"I don't want to read it," she said. "I want to see it. What did the shop look like before, and what does it look like now? On my phone."

That is a fair thing to ask of a machine. Two pictures, side by side. Ronza knows her shop better than anyone. She can look at a pair and say yes or no without knowing what a stylesheet is, and she will catch things no test was written for.

This part of the book is about moving the loop onto that server. It starts with the pictures, because they change who can take part.

Book 5 has the same habit. In the voice note of Chapter 2, screenshots reached Ahmed on Telegram before any build was uploaded, and that evening he made it a standing rule for that app. As documented in the earlier book, QA on one lane posts a before-and-after grid on the pull request in three languages (Book 5, Chapter 13). That grid is a claim we are carrying from the earlier book. We did not see it run, and ours has one language.

## How this differs from Book 3's baseline

Book 3 Chapter 20 taught you a baseline: a stored picture, kept in the repository, that every later run is compared against. It answers "did anything change since the picture was taken?" A machine does the comparing, and a person has to refresh the picture on purpose.

Before and after asks another question: "what did this change do?" Nothing is stored. We build the commit the branch started from, photograph it, build the branch, and photograph that. The base is always fresh, so yesterday's unrelated change is not in the picture. No machine compares them. A person does.

| | Baseline, Book 3 | Before and after |
|---|---|---|
| Kept between runs | Yes, in the repository | Nothing |
| Compared by | Pixels, in Playwright | Ronza's eyes |
| Good at | Catching what nobody meant to change | Showing what somebody did mean to change |

You want both. `check.sh` keeps running the baseline test, and that is why T7's branch carries a refreshed `shop-linux.png`.

## One commit, one set of pictures

`qa-photo` serves one exact commit from a throwaway copy and hands it to `shoot.js` from Chapter 16.

```bash title="bin/qa-photo"
#!/bin/bash
# qa-photo <commit> <out-dir> <route...>: serve that commit, photograph it.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHA=$1; OUT=$2; shift 2
PORT=${PORT:-8190}

# A server already on this port would be photographed by mistake.
if (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; then
  echo "port $PORT is busy" >&2; exit 2
fi

TREE=$(mktemp -d "$LOOP/work/qa-XXXXXX")
git -C "$LOOP/shop" worktree add -q --detach "$TREE" "$SHA" || exit 2
SERVER=
cleanup() {
  # kill only asks. wait lasts until the port is really free.
  [ -n "$SERVER" ] && { kill "$SERVER"; wait "$SERVER"; } 2>/dev/null
  git -C "$LOOP/shop" worktree remove --force "$TREE"
}
trap cleanup EXIT

(cd "$TREE" && exec node serve.js > server.log 2>&1) &
SERVER=$!
for _ in 1 2 3 4 5 6 7 8 9 10; do
  (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null && break
  sleep 0.5
done

NODE_PATH="$LOOP/shop/node_modules" LOOP="$LOOP" \
  node "$LOOP/bin/shoot.js" "http://127.0.0.1:$PORT" "$OUT" "$@"
```

The busy-port test is the lesson of Chapter 15 again. `exec` inside the brackets means `$!` is the server's own number, so the stop in `cleanup` hits that process and no other. The `wait` line has a story, and it is coming.

## The pair

`qa-shots` replaces `qa-one` from Chapter 16. It finds where the branch left `main`, asks `qa-routes` what the change touched, photographs both commits, runs the specs, and hands the folder to `qa-verdict`. The specs go through one small helper.

```bash title="bin/qa-specs"
#!/bin/bash
# qa-specs <sha> <out-file>: run check.sh on that commit, keep its exit code.
LOOP=${LOOP:-$HOME/loop}
SHOP=$LOOP/shop
TREE=$(mktemp -d "$LOOP/work/qa-XXXXXX")
git -C "$SHOP" worktree add -q --detach "$TREE" "$1" || exit 2
ln -s "$SHOP/node_modules" "$TREE/node_modules"
(cd "$TREE" && ./check.sh > "$2.log" 2>&1)
echo $? > "$2"
git -C "$SHOP" worktree remove --force "$TREE"
```

```bash title="bin/qa-shots"
#!/bin/bash
# qa-shots <branch>: before and after, at laptop and phone widths.
# Writes qa/<sha>/ and exits with qa-verdict's code.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
case $LOOP in /*) ;; *) echo "LOOP must be absolute"; exit 2 ;; esac
BRANCH=${1:?usage: qa-shots <branch>}
SHOP=$LOOP/shop

git -C "$SHOP" fetch -q origin || exit 2
HEAD=$(git -C "$SHOP" rev-parse "origin/$BRANCH") || exit 2
BASE=$(git -C "$SHOP" merge-base origin/main "$HEAD") || exit 2
Q=$LOOP/qa/$HEAD

# Nothing is kept between runs: each one starts from an empty folder.
set -e; rm -rf "$Q/before" "$Q/after" "$Q/routes" "$Q/specs" "$Q/finished"; set +e
mkdir -p "$Q"
echo "$BASE" > "$Q/base"
"$LOOP/bin/qa-routes" "$BASE" "$HEAD" > "$Q/routes" || exit 2

if [ -s "$Q/routes" ]; then
  mapfile -t ROUTES < "$Q/routes"
  if ! "$LOOP/bin/qa-photo" "$BASE" "$Q/before" "${ROUTES[@]}" \
    || ! "$LOOP/bin/qa-photo" "$HEAD" "$Q/after" "${ROUTES[@]}"; then
    exec "$LOOP/bin/qa-verdict" "$HEAD"     # no marker, so ERROR
  fi

  "$LOOP/bin/qa-specs" "$HEAD" "$Q/specs"
fi

touch "$Q/finished"
exec "$LOOP/bin/qa-verdict" "$HEAD"
```

`merge-base` is the honest "before". Using `main` as it stands today would drag in everything merged since the branch was cut, and Ronza would be asked to judge changes that are not this one.

## T7: the banner

Ronza wants a line across the top of the shop that says the chair is on sale. Adam wrote it, refreshed the baseline, pushed the branch and ran the pair. We planted one mistake for this chapter: `white-space: nowrap` in the banner's style, the kind of line that looks fine on a laptop.

```term title="T7, first version"
$ qa-shots sale-banner
PASS
$ ls qa/b8a6918f*/
after  base  before  finished  routes  specs  specs.log  verdict  why
$ ls qa/b8a6918f*/after/*.png
contact-laptop.png  contact-phone.png  home-laptop.png  home-phone.png
```

PASS, in 90 seconds on a busy machine. Every route rendered, every picture exists, and every spec passed. Then Ronza opened the pair on her phone.

```shot src="loop-t7-phone-first" caption="T7, first version, at phone width, real output of `qa-shots`, cropped. Left is before, right is after. The banner stops at `1,606.50 I` and the end of the sentence is cut off."

```

"It says now one thousand six hundred and six, and then the letter I," she said. "Where's the rest?"

Nobody had written a test for that sentence. The verdict could not have known. PASS means the page drew, the pictures exist and the specs passed. It does not mean the page is right, and it never claimed to. That judgement is the reason for the picture.

Adam removed the two offending rules and pushed.

```shot src="loop-t7-phone-fixed" caption="T7, second version, at the same width. Left is before, right is after. The banner wraps and the whole sentence is there."

```

Ronza looked for about as long as it takes to read this sentence. "Yes."

That is the shift this chapter promised. She did not read one line of the change, she found the fault, and she signed off the fix. She judged it on her phone, the screen where people will see it.

## The ERROR that was ours

The second run did not go that smoothly, and we kept it.

```term title="T7, second version, the first attempt"
$ qa-shots sale-banner
!! port 8190 is busy
ERROR
$ echo $?
2
```

Nothing else was on that port. A run a minute later passed. Then the same thing happened on several branches at once in the next chapter's work, always on the second photograph.

Here is what was going on. `qa-photo` finished the "before" pictures and sent `kill` to its server. The very next line of `qa-shots` started `qa-photo` for the "after", and its first act is to knock on the port. `kill` only asks. For a few milliseconds the old server was still answering, so the careful busy-port test did its job and refused.

Our first version of `cleanup` had no `wait`. With it, the script stays until the process has really gone, and that error has not come back in any run since. The verdict had this right from the start: it said ERROR, which told Adam to look at the machine and not at the banner. Book 1 Chapter 16 taught you to stop a process by its number. Here is the small print: stopping takes time, and a script should wait for it.

::: try
1. Run `qa-shots` on any branch and open the two phone pictures side by side.
2. Show the pair to someone who does not read code, and ask only "is this what you wanted?"
3. Plant a sentence that gets cut off at phone width. See it PASS. Keep that in mind next time a verdict makes you feel safe.
:::

::: key
Before and after shows what one change did: photograph the commit the branch left from, photograph the branch, keep nothing between runs. PASS says the page drew and the pictures exist. It does not say the page is right. That is why the pair goes to a person, and why that person does not need to read code.
:::

::: ahmed
Open the phone view before you show anyone the page.

Your laptop is the most flattering screen your page will ever appear on. It has room for every mistake you made. Then you send the link to someone, and they open it on a phone, because that is where people open links.
:::
