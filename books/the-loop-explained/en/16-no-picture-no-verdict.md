%% track: dev
%% kicker: Bring back the empty plate
# No picture, no verdict

Adam pushed a small change on a Friday and asked the agent how it looked.

"All good," it said.

Ronza had stopped accepting that sentence around Chapter 2. She wrote back the question she now asks about everything: "Show me."

There was nothing to show. The agent had a feeling about the code and a green line from a check. Chapter 15 showed how much that is worth: a check can be green against the wrong server, and green again on a change that did nothing.

This chapter ends the agent's part in the decision. It builds a verdict that no agent gives. A small script reads files from a folder, and those files either exist or they do not.

## The contract

Book 5 describes a QA harness with an unusually clear contract (Chapter 13). Its design document was read on the day Book 5 was researched. The box it runs on could not be observed, so its live behaviour is "as documented". What matters for us is the design, because it is good and you can copy it.

There are exactly four verdicts, and each is defined by what was observed.

```cards cols=2 caption="The four verdicts, as Book 5 documents them"
[SKIP] Nothing to look at | The change touched no user interface.
[PASS] Seen and green | At least one route was selected, every expected picture was captured, and the specs passed.
[FAIL] Something is wrong | Pictures are missing, or a spec failed.
[ERROR] The test itself broke | Checkout, build, the app or the runner crashed. This says nothing about the change.
```

One sentence from that document is the whole idea:

> There is no path to a green PASS backed by zero or short screenshots, or by a crashed run.

Two rules close the gaps. "A blank shot is worse than none": a picture of an empty white page would count as captured if nobody checked, so each route must be shown to have rendered before its picture counts. And FAIL is kept apart from ERROR. A steer file quoted in Book 5 says why: "If a job fails for a box reason rather than a code reason, fix the box or the tool, say so on the PR, and do not call it red." Blaming the code for a broken test machine sends the author hunting for a bug that is not there.

::: analogy
Book 5's royal food taster cannot just say "I tasted it, it is fine". He has to bring back the empty plate. If he dropped the plate on the stairs, the honest report is not "the food is bad" and not "the food is good". It is "I dropped the plate". That is ERROR.
:::

## Test where the change is

The harness has a file named `routing.json` that maps changed files to the routes they affect, so a one-line change in a corner does not photograph the whole product. Ours is small. A route is a page plus the one thing that must be on it.

```json title="qa/routing.json"
{
  "routes": {
    "home":    { "path": "/", "must": ".product-card" },
    "contact": { "path": "/", "must": "#contactForm", "shot": "#contactForm" }
  },
  "rules": [
    { "match": "^(index\\.html|styles\\.css|main\\.js|serve\\.js)$",
      "routes": ["home", "contact"] },
    { "match": "^(api|img)/", "routes": ["home"] }
  ]
}
```

A small script runs `git diff --name-only` between two commits and prints the routes those files match.

```bash title="bin/qa-routes"
#!/bin/bash
# qa-routes <base> <head>: which routes did this change touch?
LOOP=${LOOP:-$HOME/loop}
FILES=$(git -C "$LOOP/shop" diff --name-only "$1" "$2") || exit 2
jq -r --arg files "$FILES" '
  ($files | split("\n")) as $changed | .rules[] | .match as $m
  | select(any($changed[]; test($m))) | .routes[]
' "$LOOP/qa/routing.json" | sort -u
```

Ronza's shop has one page, so both routes use `/`, and `contact` photographs only the form. The shape is what you are keeping. When the shop grows a second page, it gets a line here.

## The photographer

`shoot.js` is the only part that opens a browser. It writes one picture and one small JSON file per route and width, and it asserts the route rendered before it trusts the picture.

```javascript title="bin/shoot.js"
// shoot.js <url> <out-dir> <route...>: one picture and one JSON
// per route and width. Exits 2 if the run itself crashes.
const fs = require('fs');
const { chromium } = require('playwright');
const [url, out, ...names] = process.argv.slice(2);
const routing = JSON.parse(fs.readFileSync(
  process.env.LOOP + '/qa/routing.json'));
const WIDTHS = { laptop: [1280, 800], phone: [390, 780] };

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  for (const name of names) {
    const route = routing.routes[name];
    for (const [label, [width, height]] of Object.entries(WIDTHS)) {
      const page = await browser.newPage({ viewport: { width, height } });
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      page.on('response', r => {
        if (r.status() >= 400) errors.push(r.status() + ' ' + r.url());
      });
      await page.goto(url + route.path, { waitUntil: 'networkidle' });

      // The route must have really drawn before its picture counts.
      const must = page.locator(route.must).first();
      const rendered = await must.isVisible();
      const base = `${out}/${name}-${label}`;
      if (rendered && route.shot) {
        await page.locator(route.shot).screenshot({ path: base + '.png' });
      } else {
        await page.screenshot({ path: base + '.png', fullPage: true });
      }
      fs.writeFileSync(base + '.json', JSON.stringify({ rendered, errors }));
      await page.close();
    }
  }
  await browser.close();
})().catch(e => { console.error(e.message); process.exit(2); });
```

The picture is taken even when the route did not render. A person will want to see what the failure looked like. It just does not count.

## The verdict

Now the script this chapter exists for. It starts no browser and calls no agent. It reads a folder.

```bash title="bin/qa-verdict"
#!/bin/bash
# qa-verdict <sha>: one word, computed from the files in qa/<sha>/.
# exit 0 PASS or SKIP, 1 FAIL, 2 ERROR
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
SHA=${1:?usage: qa-verdict <sha>}
Q=$LOOP/qa/$SHA
mkdir -p "$Q"
: > "$Q/why"

say() { echo "$1" | tee "$Q/verdict"; exit "$2"; }
fail() { echo "$1" >> "$Q/why"; }

# No finished marker: the run crashed. That says nothing about the code.
[ -f "$Q/finished" ] || say ERROR 2

# A finished run that selected no routes touched no page.
[ -s "$Q/routes" ] || say SKIP 0

while read -r route; do
  for width in laptop phone; do
    shot=$Q/after/$route-$width
    if [ ! -s "$shot.png" ] || [ ! -f "$shot.json" ]; then
      fail "$route-$width: no picture"; continue
    fi
    [ "$(jq -r .rendered "$shot.json")" = true ] \
      || fail "$route-$width: did not render"
    [ "$(jq '.errors | length' "$shot.json")" = 0 ] \
      || fail "$route-$width: $(jq -r '.errors[0]' "$shot.json")"
  done
done < "$Q/routes"

[ "$(cat "$Q/specs" 2>/dev/null)" = 0 ] || fail "specs did not pass"

[ -s "$Q/why" ] && say FAIL 1
say PASS 0
```

Look at the order. Everything starts from "not proven". ERROR comes first, and it comes from something missing: `finished` is the last file a run writes, so a run that died never wrote it. You do not have to detect a crash. You have to prove the run reached the end. PASS is the last line, reached only when nothing above objected.

## All four, on purpose

A small wrapper does the work around the verdict for one branch. It picks the routes, photographs the branch, runs `check.sh` through `qa-specs` (Chapter 17 prints that one), writes `finished`, and calls `qa-verdict`. The next chapter replaces it.

```bash title="bin/qa-one"
#!/bin/bash
# qa-one <branch>: photograph one branch, then ask for the verdict.
set -uo pipefail
LOOP=${LOOP:-$HOME/loop}
case $LOOP in /*) ;; *) echo "LOOP must be absolute"; exit 2 ;; esac
SHOP=$LOOP/shop
SHA=$(git -C "$SHOP" rev-parse "origin/$1") || exit 2
BASE=$(git -C "$SHOP" merge-base origin/main "$SHA") || exit 2
Q=$LOOP/qa/$SHA
set -e; rm -rf "$Q/after" "$Q/routes" "$Q/specs" "$Q/finished"; set +e
mkdir -p "$Q"
"$LOOP/bin/qa-routes" "$BASE" "$SHA" > "$Q/routes" || exit 2

if [ -s "$Q/routes" ]; then
  mapfile -t ROUTES < "$Q/routes"
  "$LOOP/bin/qa-photo" "$SHA" "$Q/after" "${ROUTES[@]}" \
    || exec "$LOOP/bin/qa-verdict" "$SHA"   # no marker, so ERROR
  "$LOOP/bin/qa-specs" "$SHA" "$Q/specs"
fi

touch "$Q/finished"
exec "$LOOP/bin/qa-verdict" "$SHA"
```

We forced each verdict with a real branch.

A README change touches no route:

```term title="SKIP"
$ qa-one readme-note
SKIP
$ echo $?
0
```

Chapter 15's phone fix, committed on its own branch, touches `styles.css`, so both routes are photographed at both widths:

```term title="PASS"
$ qa-one phone-price
PASS
$ ls qa/3058c251*/after/*.png | wc -l
4
```

Now a blank page. Adam parks some old markup in a comment and forgets to close it, so the browser swallows the rest of the page. This is the case the "blank shot" rule was written for.

```term title="FAIL, on a blank page"
$ qa-one blank-page
FAIL
$ echo $?
1
$ cat qa/ae821a01*/why
contact-laptop: did not render
contact-phone: did not render
home-laptop: did not render
home-phone: did not render
specs did not pass
$ cat qa/ae821a01*/after/home-laptop.json
{"rendered":false,"errors":[]}
```

Look at that JSON. There are no errors. The page returned 200 and threw nothing. All four pictures exist, about 2 to 5 KB each, of a whole lot of white. A check that counted files would have seen four files.

Delete one picture from a good run and ask again, with nothing else changed:

```term title="FAIL, on a missing picture"
$ rm qa/3058c251*/after/home-phone.png
$ qa-verdict 3058c25116a5af3aa37b8c255c9c631802640a22
FAIL
$ cat qa/3058c251*/why
home-phone: no picture
```

That was the same commit that had just passed. The verdict follows the files.

Last, the dropped plate. We pointed Playwright at a folder with no browser in it, so the runner itself broke, on the same good commit:

```term title="ERROR, on a crash"
$ PLAYWRIGHT_BROWSERS_PATH=/nonexistent qa-one phone-price
!! browserType.launch: Executable doesn't exist at /nonexistent/...
ERROR
$ echo $?
2
```

Same code, third answer, and every one of them was true at the time. PASS said the plate came back. FAIL said a picture was gone. ERROR said the box broke, and nobody went looking for a bug in the shop.

::: note AQ Reviewer
I use this to keep a green result honest: no selected route, no pictures of it, no PASS, and a crashed run is called a crash.
:::

::: try
1. Write a `routing.json` for your own project, with one route and the one element that proves it drew.
2. Force all four verdicts yourself. If you cannot make one of them happen, you do not yet know that it works.
3. Find the file your own pipeline writes last. If there is none, a crash and a success may look alike.
:::

::: stop You can stop here: you have a loop that keeps itself honest
Your agent works in its own copy, reads the rules, gets a second reader, fixes within a bound and is judged by evidence. For a developer working alone on a laptop, **this is a complete skill.**

**Stop here if** you run these checks by hand and that suits you.

**Continue to Part 3 if** you want this to happen on a server, on its own, when a pull request appears, with the pictures delivered where the decision is made.
:::

::: key
A verdict is computed from files and never from an agent's opinion of its work. SKIP, PASS, FAIL and ERROR each mean one observed thing. A route must render before its picture counts, and a run that never reached the end is ERROR, which says nothing about the code.
:::

::: ahmed
I do not want an agent to tell me it works. I want the picture. If there is no picture, the answer is "I do not know yet", and that is a perfectly good answer.
:::
